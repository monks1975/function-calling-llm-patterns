"""ReWOO Worker - Executes individual steps using tools."""

import re
from typing import Any

from llm_patterns.core.ai import AiGenerate
from llm_patterns.rewoo.events import ReWooEventBus
from llm_patterns.rewoo.types import ReWooStep, ReWooTool


class Worker(AiGenerate):
    """
    Worker for ReWOO workflow.

    Executes individual steps using available tools.
    """

    def __init__(
        self,
        config: dict[str, Any],
        tools: list[ReWooTool],
        event_bus: ReWooEventBus | None = None,
    ):
        super().__init__(config, event_bus, "llm")
        self._tools = {tool.name.lower(): tool for tool in tools}
        self._event_bus = event_bus

    def _substitute_evidence(self, input_text: str, evidence: dict[str, str]) -> str:
        """Substitute evidence variables in the input text."""
        result = input_text
        for variable, value in evidence.items():
            result = result.replace(variable, value)
        return result

    async def execute_step(
        self,
        step: ReWooStep,
        evidence: dict[str, str],
    ) -> str:
        """
        Execute a single step of the plan.

        Args:
            step: The step to execute
            evidence: Previously collected evidence

        Returns:
            The result of the step execution
        """
        # Substitute evidence variables in input
        resolved_input = self._substitute_evidence(step.input, evidence)

        # Find the tool
        tool_name = step.tool.lower()
        tool = self._tools.get(tool_name)

        if not tool:
            return f"Error: Unknown tool '{step.tool}'"

        try:
            # Execute the tool
            result = await tool.execute(resolved_input, evidence)

            if self._event_bus:
                self._event_bus.emit(
                    {
                        "type": "step",
                        "variable": step.variable,
                        "tool": step.tool,
                        "input": resolved_input,
                        "result": result[:500],  # Truncate for event
                    }
                )

            return result

        except Exception as e:
            error_msg = f"Error executing {step.tool}: {e}"

            if self._event_bus:
                self._event_bus.emit(
                    {
                        "type": "error",
                        "error": str(e),
                        "context": f"step_{step.variable}",
                    }
                )

            return error_msg
