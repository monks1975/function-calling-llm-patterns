"""
ReAct Agent Implementation

The ReAct (Reasoning and Acting) pattern interleaves reasoning and actions
in a loop: Thought -> Action -> Observation -> Thought -> ... -> Final Answer
"""

import json
import time
import uuid
from typing import Any

from jinja2 import Template
from openai.types.chat import ChatCompletionMessageParam
from pydantic import ValidationError

from llm_patterns.config.schema import ResolvedAiConfig
from llm_patterns.core.ai import AiGenerate
from llm_patterns.react.errors import (
    ReActIterationError,
    ReActResponseError,
    ReActToolError,
)
from llm_patterns.react.instructions import (
    MAX_ITERATIONS_TEMPLATE,
    REACT_INSTRUCTION_TEMPLATE,
)
from llm_patterns.react.types import (
    ActionRecord,
    HistoryState,
    ReActCallbacks,
    ReActResponse,
    ReActState,
    SessionState,
    TokenUsage,
    ToolObservation,
    ToolsState,
)


class ReActTool:
    """Base class for ReAct tools."""

    name: str
    description: str
    alternative_names: list[str] = []

    async def execute(self, input_value: str) -> str:
        """Execute the tool with the given input."""
        raise NotImplementedError


class ReActAgent(AiGenerate):
    """
    ReAct Agent implementation.

    Implements the ReAct pattern for reasoning and acting with tools.
    """

    def __init__(
        self,
        config: ResolvedAiConfig | dict[str, Any],
        tools: list[ReActTool] | None = None,
        max_iterations: int = 12,
    ):
        if isinstance(config, dict):
            ai_config = {
                "model": config.get("model", "gpt-4o"),
                "api_key": config.get("api_key", ""),
                "base_url": config.get("base_url", "https://api.openai.com/v1"),
                "max_tokens": config.get("max_tokens", 8192),
                "temperature": config.get("temperature", 0.5),
                "timeout_ms": config.get("timeout_ms", 30000),
                "max_retries": config.get("max_retries", 3),
            }
        else:
            ai_config = {
                "model": config.model,
                "api_key": config.api_key,
                "base_url": config.base_url,
                "max_tokens": config.max_tokens,
                "temperature": config.temperature,
                "timeout_ms": config.timeout_ms,
                "max_retries": config.max_retries,
            }

        super().__init__(ai_config)

        self._tools_list = tools or []
        self._max_iterations = max_iterations
        self._token_usage: list[TokenUsage] = []

        # Initialize state
        self._state = ReActState(
            tools=ToolsState(),
            history=HistoryState(),
            session=SessionState(
                session_id=str(uuid.uuid4()),
                user_input="",
                timestamp=int(time.time() * 1000),
                max_iterations=max_iterations,
            ),
        )

        # Register tools
        for tool in self._tools_list:
            primary_name = tool.name.lower()
            self._state.tools.tools[primary_name] = tool
            self._state.tools.tool_name_map[primary_name] = primary_name

            for alt_name in getattr(tool, "alternative_names", []):
                self._state.tools.tool_name_map[alt_name.lower()] = primary_name

        # Build system instructions
        self._system_instructions = self._build_system_instructions()

    def _build_system_instructions(self) -> str:
        """Build the system instructions with tools and examples."""
        tools_description = self._get_tools_description()

        template = Template(REACT_INSTRUCTION_TEMPLATE)
        return template.render(
            tools=tools_description,
            base_few_shot="",  # Add base examples if needed
            tools_few_shot="",  # Add tool-specific examples if needed
            max_iterations=self._max_iterations,
        )

    def _get_tools_description(self) -> str:
        """Get description of available tools."""
        lines = []
        for name, tool in self._state.tools.tools.items():
            lines.append(f"- **{tool.name}**: {tool.description}")
        return "\n".join(lines) if lines else "No tools available."

    @property
    def session_id(self) -> str:
        """Get the current session ID."""
        return self._state.session.session_id

    @property
    def current_state(self) -> ReActState:
        """Get a copy of the current state."""
        return ReActState(
            tools=self._state.tools,
            history=HistoryState(
                previous_actions=self._state.history.previous_actions.copy(),
                previous_thoughts=self._state.history.previous_thoughts.copy(),
                token_usage=self._token_usage.copy() if self._token_usage else None,
            ),
            session=self._state.session,
            errors=self._state.errors,
        )

    def _parse_response(self, response_text: str) -> ReActResponse:
        """Parse the model response into a ReActResponse."""
        if not response_text.strip():
            raise ReActResponseError("Empty response from model")

        try:
            parsed = json.loads(response_text)
            return ReActResponse(**parsed)
        except json.JSONDecodeError as e:
            raise ReActResponseError(
                "Invalid JSON response",
                response=response_text,
                validation_errors=[str(e)],
            )
        except ValidationError as e:
            raise ReActResponseError(
                "Invalid response structure",
                response=response_text,
                validation_errors=[str(err) for err in e.errors()],
            )

    async def _execute_tool(self, action: str, input_value: str) -> str:
        """Execute a tool with the given action and input."""
        # Resolve tool name
        action_lower = action.lower()
        primary_name = self._state.tools.tool_name_map.get(action_lower)

        if not primary_name:
            raise ReActToolError(
                f"Unknown tool: {action}",
                tool_name=action,
                input_value=input_value,
            )

        tool = self._state.tools.tools.get(primary_name)
        if not tool:
            raise ReActToolError(
                f"Tool not found: {action}",
                tool_name=action,
                input_value=input_value,
            )

        try:
            return await tool.execute(input_value)
        except Exception as e:
            raise ReActToolError(
                f"Tool execution failed: {e}",
                tool_name=action,
                input_value=input_value,
            )

    async def _process_iteration(
        self,
        messages: list[ChatCompletionMessageParam],
        iteration: int,
        callbacks: ReActCallbacks | None = None,
    ) -> tuple[bool, str | None]:
        """Process a single iteration of the ReAct loop."""
        try:
            # Get model response
            response_text = await self.get_completion(
                messages,
                response_format={"type": "json_object"},
            )

            if callbacks and hasattr(callbacks, "on_chunk"):
                callbacks.on_chunk(response_text)

            # Parse response
            parsed = self._parse_response(response_text)

            # Track thought
            if parsed.thought:
                self._state.history.previous_thoughts.append(parsed.thought)

            # Add assistant message
            messages.append({"role": "assistant", "content": response_text})

            # Check for final answer
            if parsed.final_answer:
                self._state.session.final_answer = parsed.final_answer
                if callbacks and hasattr(callbacks, "on_final_answer"):
                    callbacks.on_final_answer(parsed.final_answer)
                return True, parsed.final_answer

            # Execute tool
            if parsed.action and parsed.input is not None:
                observation = await self._execute_tool(parsed.action, parsed.input)

                # Track action
                self._state.history.previous_actions.append(
                    ActionRecord(
                        action=parsed.action,
                        input=parsed.input,
                        observation=observation,
                    )
                )

                if callbacks and hasattr(callbacks, "on_tool_observation"):
                    callbacks.on_tool_observation(ToolObservation(data=observation))

                # Add observation to messages
                messages.append(
                    {
                        "role": "user",
                        "content": f"[Tool Observation] {observation}",
                    }
                )

            return False, None

        except (ReActResponseError, ReActToolError) as e:
            error_msg = str(e)

            if isinstance(e, ReActToolError):
                self._state.history.previous_actions.append(
                    ActionRecord(
                        action=e.details.get("tool_name", "unknown"),
                        input=e.details.get("input"),
                        observation=f"Error: {error_msg}",
                    )
                )

            if callbacks and hasattr(callbacks, "on_tool_observation"):
                callbacks.on_tool_observation(ToolObservation(data=f"Error: {error_msg}", is_error=True))

            messages.append(
                {
                    "role": "user",
                    "content": f"[Tool Observation] Error: {error_msg}",
                }
            )

            return False, None

    async def _handle_max_iterations(
        self,
        messages: list[ChatCompletionMessageParam],
        callbacks: ReActCallbacks | None = None,
    ) -> None:
        """Handle reaching maximum iterations."""
        recent_thoughts = "\n".join(self._state.history.previous_thoughts[-3:])

        template = Template(MAX_ITERATIONS_TEMPLATE)
        max_iter_message = template.render(
            max_iterations=self._max_iterations,
            original_question=self._state.session.user_input,
            recent_thoughts=recent_thoughts,
        )

        if callbacks and hasattr(callbacks, "on_tool_observation"):
            callbacks.on_tool_observation(ToolObservation(data=max_iter_message, is_error=True))

        messages.append(
            {
                "role": "user",
                "content": f"[Tool Observation] {max_iter_message}",
            }
        )

    async def answer(
        self,
        user_input: str,
        callbacks: ReActCallbacks | None = None,
    ) -> str:
        """
        Process a user question through the ReAct loop.

        Args:
            user_input: The user's question
            callbacks: Optional callbacks for various events

        Returns:
            The final answer from the agent

        Raises:
            ReActIterationError: If max iterations reached without answer
        """
        if not user_input or not isinstance(user_input, str):
            raise ValueError("Question must be a non-empty string")

        # Reset state for new question
        self._state = ReActState(
            tools=self._state.tools,
            history=HistoryState(),
            session=SessionState(
                session_id=str(uuid.uuid4()),
                user_input=user_input,
                timestamp=int(time.time() * 1000),
                max_iterations=self._max_iterations,
            ),
        )
        self._token_usage.clear()

        # Build messages
        messages: list[ChatCompletionMessageParam] = [
            {"role": "system", "content": self._system_instructions},
            {"role": "user", "content": user_input},
        ]

        iteration = 0

        while iteration < self._max_iterations:
            iteration += 1

            if callbacks and hasattr(callbacks, "on_iteration"):
                callbacks.on_iteration(iteration)

            # Handle max iterations warning
            if iteration == self._max_iterations:
                await self._handle_max_iterations(messages, callbacks)

            # Process iteration
            is_final, answer = await self._process_iteration(messages, iteration, callbacks)

            if is_final and answer:
                return answer

            # Force answer on max iterations
            if iteration == self._max_iterations:
                forced_answer = (
                    "I apologize, but I must stop here as I've reached the maximum "
                    "allowed iterations and have not yet reached a final answer. "
                    "Please try again with a differently worded question."
                )
                if callbacks and hasattr(callbacks, "on_final_answer"):
                    callbacks.on_final_answer(forced_answer)
                return forced_answer

        raise ReActIterationError(
            "Maximum iterations reached unexpectedly",
            iteration=iteration,
            max_iterations=self._max_iterations,
        )

    def cleanup(self) -> None:
        """Clean up resources."""
        self._state.tools.tools.clear()
        self._state.tools.tool_name_map.clear()
        self._state.history.previous_actions.clear()
        self._state.history.previous_thoughts.clear()
        self._token_usage.clear()
        super().cleanup()
