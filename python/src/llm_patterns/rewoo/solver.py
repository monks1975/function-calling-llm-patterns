"""ReWOO Solver Agent - Synthesizes final solutions from evidence."""

from typing import Any

from llm_patterns.core.ai import AiGenerate
from llm_patterns.rewoo.events import ReWooEventBus
from llm_patterns.rewoo.types import ReWooState


SOLVER_SYSTEM_PROMPT = """You are a solver agent that synthesizes final answers from collected evidence.

Given a task and evidence collected from executing a plan, provide a comprehensive final answer.

Rules:
1. Use all relevant evidence to form your answer
2. If evidence is incomplete or contains errors, do your best with available information
3. Be concise but thorough
4. Cite evidence when appropriate (e.g., "According to #E1...")
"""


class SolverAgent(AiGenerate):
    """
    Solver agent for ReWOO workflow.

    Synthesizes final solutions from collected evidence.
    """

    def __init__(
        self,
        config: dict[str, Any],
        event_bus: ReWooEventBus | None = None,
    ):
        super().__init__(config, event_bus, "solver")
        self._event_bus = event_bus

    def _format_evidence(self, state: ReWooState) -> str:
        """Format evidence for the solver prompt."""
        if not state.results:
            return "No evidence collected."

        lines = []
        for variable, content in state.results.items():
            lines.append(f"{variable}: {content}")

        return "\n".join(lines)

    async def solve(self, state: ReWooState) -> str:
        """
        Synthesize a final answer from the collected evidence.

        Args:
            state: The current ReWOO state with results

        Returns:
            The final synthesized answer
        """
        evidence = self._format_evidence(state)

        user_prompt = f"""Task: {state.task}

Evidence:
{evidence}

Based on the evidence above, provide a comprehensive answer to the task."""

        messages = [
            {"role": "system", "content": SOLVER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        response = await self.get_completion(messages)

        if self._event_bus:
            self._event_bus.emit(
                {
                    "type": "solve",
                    "task": state.task,
                    "solution": response,
                }
            )

        return response
