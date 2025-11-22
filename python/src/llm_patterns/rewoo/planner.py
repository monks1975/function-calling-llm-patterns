"""ReWOO Planner Agent - Creates execution plans for tasks."""

import json
import re
from typing import Any

from llm_patterns.core.ai import AiGenerate
from llm_patterns.rewoo.events import ReWooEventBus
from llm_patterns.rewoo.types import ReWooStep, ReWooTool


PLANNER_SYSTEM_PROMPT = """You are a planning agent that creates step-by-step plans to solve tasks.

For each task, create a plan with numbered steps. Each step should:
1. Have a variable name like #E1, #E2, etc.
2. Specify a tool to use
3. Provide input for the tool (can reference previous evidence variables)

Available tools:
{tools}

Respond with a JSON object containing a "steps" array:
{{
    "steps": [
        {{
            "variable": "#E1",
            "tool": "tool_name",
            "input": "input for the tool"
        }},
        {{
            "variable": "#E2",
            "tool": "tool_name",
            "input": "input that may reference #E1"
        }}
    ]
}}

Rules:
- Each step can reference results from previous steps using their variable names (#E1, #E2, etc.)
- Use the most appropriate tool for each step
- Keep plans concise but complete
- Maximum {max_steps} steps per plan
"""


class PlannerAgent(AiGenerate):
    """
    Planner agent for ReWOO workflow.

    Creates execution plans that break down tasks into sequential steps.
    """

    def __init__(
        self,
        config: dict[str, Any],
        tools: list[ReWooTool],
        event_bus: ReWooEventBus | None = None,
        max_steps: int = 10,
    ):
        super().__init__(config, event_bus, "planner")
        self._tools = tools
        self._event_bus = event_bus
        self._max_steps = max_steps

    def _build_tools_description(self) -> str:
        """Build description of available tools."""
        lines = []
        for tool in self._tools:
            lines.append(f"- {tool.name}: {tool.description}")
        return "\n".join(lines)

    def _parse_plan(self, response: str) -> list[ReWooStep]:
        """Parse the planner response into steps."""
        try:
            data = json.loads(response)
            steps = []

            for step_data in data.get("steps", []):
                # Extract dependencies from input
                input_text = step_data.get("input", "")
                dependencies = re.findall(r"#E\d+", input_text)

                steps.append(
                    ReWooStep(
                        variable=step_data.get("variable", ""),
                        tool=step_data.get("tool", ""),
                        input=input_text,
                        dependencies=dependencies,
                    )
                )

            return steps

        except json.JSONDecodeError:
            # Try to extract steps from non-JSON format
            return self._parse_text_plan(response)

    def _parse_text_plan(self, response: str) -> list[ReWooStep]:
        """Fallback parser for text-based plans."""
        steps = []
        pattern = r"(#E\d+)[:\s]+(\w+)\[([^\]]+)\]"

        for match in re.finditer(pattern, response):
            variable, tool, input_text = match.groups()
            dependencies = re.findall(r"#E\d+", input_text)

            steps.append(
                ReWooStep(
                    variable=variable,
                    tool=tool,
                    input=input_text,
                    dependencies=dependencies,
                )
            )

        return steps

    async def create_plan(self, task: str) -> dict[str, Any]:
        """
        Create an execution plan for the given task.

        Args:
            task: The task description

        Returns:
            Dictionary with 'steps' key containing the plan
        """
        tools_description = self._build_tools_description()
        system_prompt = PLANNER_SYSTEM_PROMPT.format(
            tools=tools_description,
            max_steps=self._max_steps,
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Create a plan to: {task}"},
        ]

        response = await self.get_completion(
            messages,
            response_format={"type": "json_object"},
        )

        steps = self._parse_plan(response)

        if self._event_bus:
            self._event_bus.emit(
                {
                    "type": "plan",
                    "task": task,
                    "steps": [
                        {
                            "variable": s.variable,
                            "tool": s.tool,
                            "input": s.input,
                        }
                        for s in steps
                    ],
                }
            )

        return {"steps": steps}
