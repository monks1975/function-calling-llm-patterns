"""ReAct CLI interface."""

import asyncio
import sys
from typing import Any

from llm_patterns.config import load_react_config
from llm_patterns.react.agent import ReActAgent
from llm_patterns.react.tools import get_default_tools
from llm_patterns.react.types import ToolObservation


class CLICallbacks:
    """Callbacks for CLI output."""

    def on_iteration(self, iteration: int) -> None:
        print(f"\n--- Iteration {iteration} ---")

    def on_chunk(self, chunk: str) -> None:
        pass  # Silent by default

    def on_tool_observation(self, observation: ToolObservation) -> None:
        prefix = "[ERROR]" if observation.is_error else "[OBSERVATION]"
        print(f"{prefix} {observation.data[:200]}...")

    def on_final_answer(self, answer: str) -> None:
        print(f"\n=== FINAL ANSWER ===\n{answer}")

    def on_completion(self, completion: Any) -> None:
        if hasattr(completion, "usage") and completion.usage:
            print(f"[TOKENS] {completion.usage.total_tokens} total")

    def on_retry(self, attempt: int, error: Exception) -> None:
        print(f"[RETRY] Attempt {attempt}: {error}")

    def on_error(self, error: Exception) -> None:
        print(f"[ERROR] {error}")


async def run_react_cli() -> None:
    """Run the ReAct CLI."""
    config = load_react_config()
    resolved_config = config.ai.resolve()

    tools = get_default_tools()
    agent = ReActAgent(
        config=resolved_config,
        tools=tools,
        max_iterations=config.max_iterations,
    )

    callbacks = CLICallbacks()

    print("ReAct Agent CLI")
    print("Type 'quit' or 'exit' to quit.\n")

    while True:
        try:
            question = input("\nYou: ").strip()

            if not question:
                continue

            if question.lower() in ("quit", "exit"):
                print("Goodbye!")
                break

            answer = await agent.answer(question, callbacks)
            print(f"\nAgent: {answer}")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")

    agent.cleanup()


def main() -> None:
    """Entry point for the CLI."""
    asyncio.run(run_react_cli())


if __name__ == "__main__":
    main()
