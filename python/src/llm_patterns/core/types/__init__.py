"""Core type definitions."""

from typing import Any, Literal, Protocol, TypedDict

from openai.types.chat import ChatCompletion, ChatCompletionMessageParam


class TokenUsage(TypedDict):
    """Token usage tracking."""

    source: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class EventBus(Protocol):
    """Protocol for event bus implementations."""

    def emit(self, event: dict[str, Any]) -> None:
        """Emit an event."""
        ...


class AiCallbacks(Protocol):
    """Protocol for AI callbacks."""

    def on_completion(self, completion: ChatCompletion) -> None:
        """Called when a completion is received."""
        ...

    def on_retry(self, attempt: int, error: Exception) -> None:
        """Called when a retry is attempted."""
        ...


AiName = Literal["planner", "solver", "llm", "react"]

__all__ = [
    "TokenUsage",
    "EventBus",
    "AiCallbacks",
    "AiName",
    "ChatCompletionMessageParam",
]
