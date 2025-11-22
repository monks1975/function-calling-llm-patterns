"""ReWOO CLI interface."""

import asyncio
from typing import Any

from llm_patterns.config import load_rewoo_config
from llm_patterns.rewoo.events import event_bus
from llm_patterns.rewoo.rewoo import ReWOO
from llm_patterns.rewoo.tools import get_default_tools


async def run_rewoo_cli() -> None:
    """Run the ReWOO CLI."""
    config = load_rewoo_config()
    resolved_config = config.planner_ai.resolve()

    ai_config = {
        "model": resolved_config.model,
        "api_key": resolved_config.api_key,
        "base_url": resolved_config.base_url,
        "max_tokens": resolved_config.max_tokens,
        "temperature": resolved_config.temperature,
        "timeout_ms": resolved_config.timeout_ms,
        "max_retries": resolved_config.max_retries,
    }

    tools = get_default_tools()
    rewoo = ReWOO(config=ai_config, tools=tools, event_bus=event_bus)

    # Subscribe to events for CLI output
    event_bus.on_plan().subscribe(
        on_next=lambda e: print(f"\n[PLAN] Created plan with {len(e.get('steps', []))} steps")
    )

    event_bus.on_step().subscribe(
        on_next=lambda e: print(f"[STEP] {e.get('variable')}: {e.get('tool')} -> {e.get('result', '')[:100]}...")
    )

    event_bus.on_solve().subscribe(
        on_next=lambda e: print(f"\n[SOLUTION] {e.get('solution', '')[:200]}...")
    )

    print("ReWOO Agent CLI")
    print("Type 'quit' or 'exit' to quit.\n")

    while True:
        try:
            task = input("\nTask: ").strip()

            if not task:
                continue

            if task.lower() in ("quit", "exit"):
                print("Goodbye!")
                break

            print("\nProcessing task...")
            state = await rewoo.process(task)

            print(f"\n=== FINAL RESULT ===\n{state.result}")

            if state.token_usage:
                total = sum(t.total_tokens for t in state.token_usage)
                print(f"\n[TOKENS] Total: {total}")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")

    await rewoo.cleanup()


def main() -> None:
    """Entry point for the CLI."""
    asyncio.run(run_rewoo_cli())


if __name__ == "__main__":
    main()
