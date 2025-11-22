"""
ReWOO (Reasoning Without Observation) - A reactive AI workflow engine.

Core Components:
- PlannerAgent: Breaks down tasks into executable steps
- Worker: Executes individual steps using provided tools
- SolverAgent: Synthesizes results into final solutions
- EventBus: Manages reactive event flow between components
"""

import time
import uuid
from typing import Any

from llm_patterns.rewoo.events import ReWooEventBus, event_bus
from llm_patterns.rewoo.planner import PlannerAgent
from llm_patterns.rewoo.solver import SolverAgent
from llm_patterns.rewoo.types import ReWooEvidenceRecord, ReWooState, ReWooTool, TokenUsage
from llm_patterns.rewoo.worker import Worker


class ReWOO:
    """
    ReWOO workflow orchestrator.

    Manages the execution of AI-powered workflows through a three-stage process:
    1. Planning: Breaks down tasks into executable steps
    2. Execution: Runs each step using provided tools
    3. Solving: Synthesizes results into final solutions
    """

    def __init__(
        self,
        config: dict[str, Any],
        tools: list[ReWooTool],
        event_bus: ReWooEventBus | None = None,
    ):
        """
        Create a new ReWOO instance.

        Args:
            config: AI configuration dictionary
            tools: List of available tools for task execution
            event_bus: Optional event bus for reactive event handling
        """
        self._event_bus = event_bus or globals()["event_bus"]
        self._tools = tools

        self._planner = PlannerAgent(config, tools, self._event_bus)
        self._worker = Worker(config, tools, self._event_bus)
        self._solver = SolverAgent(config, self._event_bus)

        self._state = ReWooState(
            session_id=str(uuid.uuid4()),
            task="",
        )

        self._subscriptions: list[Any] = []

        # Subscribe to completion events for token tracking
        self._subscriptions.append(
            self._event_bus.on_completion().subscribe(
                on_next=self._track_token_usage
            )
        )

    def _track_token_usage(self, event: dict[str, Any]) -> None:
        """Track token usage from completion events."""
        completion = event.get("completion")
        if completion and hasattr(completion, "usage") and completion.usage:
            if self._state.token_usage is None:
                self._state.token_usage = []

            self._state.token_usage.append(
                TokenUsage(
                    source=event.get("source", "unknown"),
                    prompt_tokens=completion.usage.prompt_tokens,
                    completion_tokens=completion.usage.completion_tokens,
                    total_tokens=completion.usage.total_tokens,
                )
            )

    @property
    def session_id(self) -> str:
        """Get the current session ID."""
        return self._state.session_id

    @property
    def current_state(self) -> ReWooState:
        """Get a copy of the current state."""
        return ReWooState(
            session_id=self._state.session_id,
            task=self._state.task,
            timestamp=self._state.timestamp,
            steps=self._state.steps,
            results=self._state.results.copy() if self._state.results else None,
            result=self._state.result,
            token_usage=self._state.token_usage,
            errors=self._state.errors,
        )

    @property
    def evidence_records(self) -> list[ReWooEvidenceRecord]:
        """Get evidence records for the current session."""
        if not self._state.results:
            return []

        return [
            ReWooEvidenceRecord(
                session_id=self._state.session_id,
                evidence_id=f"E{idx + 1}",
                content=content,
                created_at=self._state.timestamp or int(time.time() * 1000),
                step_variable=variable,
            )
            for idx, (variable, content) in enumerate(self._state.results.items())
        ]

    async def process(self, task: str) -> ReWooState:
        """
        Process a task through the ReWOO workflow.

        Flow:
        1. Creates execution plan
        2. Executes each step
        3. Synthesizes final solution

        Args:
            task: The task to process

        Returns:
            Final state with results
        """
        self._state = ReWooState(
            session_id=self._state.session_id,
            task=task,
            timestamp=int(time.time() * 1000),
            errors=[],
        )

        try:
            # Create plan
            plan_result = await self._planner.create_plan(task)
            self._state.steps = plan_result.get("steps", [])

            # Execute steps
            if self._state.steps:
                self._state.results = {}

                for step in self._state.steps:
                    try:
                        result = await self._worker.execute_step(
                            step,
                            self._state.results,
                        )
                        self._state.results[step.variable] = result
                    except Exception as e:
                        self._state.results[step.variable] = f"Error: {e}"

            # Solve
            solution = await self._solver.solve(self._state)
            self._state.result = solution

            return self._state

        except Exception as e:
            if self._state.errors is None:
                self._state.errors = []
            self._state.errors.append(e)

            # Attempt fallback solve
            if not self._state.result:
                try:
                    fallback = await self._solver.solve(self._state)
                    self._state.result = fallback
                except Exception:
                    self._state.result = "Unable to complete the task due to errors."

            return self._state

    async def cleanup(self) -> None:
        """Clean up resources and subscriptions."""
        for subscription in self._subscriptions:
            if hasattr(subscription, "dispose"):
                subscription.dispose()

        self._subscriptions.clear()
        self._tools = []
