"""ReAct pattern type definitions."""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol

from openai.types.chat import ChatCompletion
from pydantic import BaseModel


class ReActResponse(BaseModel):
    """Parsed response from the ReAct agent."""

    thought: str | None = None
    action: str | None = None
    input: str | None = None
    final_answer: str | None = None


@dataclass
class ActionRecord:
    """Record of a tool action."""

    action: str
    input: Any
    observation: str


@dataclass
class ToolObservation:
    """Tool observation data."""

    data: str
    is_error: bool = False


class ReActCallbacks(Protocol):
    """Protocol for ReAct callbacks."""

    def on_iteration(self, iteration: int) -> None:
        """Called at the start of each iteration."""
        ...

    def on_chunk(self, chunk: str) -> None:
        """Called when a response chunk is received."""
        ...

    def on_tool_observation(self, observation: ToolObservation) -> None:
        """Called when a tool observation is received."""
        ...

    def on_final_answer(self, answer: str) -> None:
        """Called when a final answer is reached."""
        ...

    def on_completion(self, completion: ChatCompletion) -> None:
        """Called when a completion is received."""
        ...

    def on_retry(self, attempt: int, error: Exception) -> None:
        """Called when a retry is attempted."""
        ...

    def on_error(self, error: Exception) -> None:
        """Called when an error occurs."""
        ...


@dataclass
class TokenUsage:
    """Token usage tracking."""

    source: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class HistoryState:
    """History state for the ReAct agent."""

    previous_actions: list[ActionRecord] = field(default_factory=list)
    previous_thoughts: list[str] = field(default_factory=list)
    token_usage: list[TokenUsage] | None = None


@dataclass
class SessionState:
    """Session state for the ReAct agent."""

    session_id: str
    user_input: str
    timestamp: int
    max_iterations: int
    final_answer: str | None = None


@dataclass
class ToolsState:
    """Tools state for the ReAct agent."""

    tools: dict[str, Any] = field(default_factory=dict)
    tool_name_map: dict[str, str] = field(default_factory=dict)


@dataclass
class ReActState:
    """Full state for the ReAct agent."""

    tools: ToolsState
    history: HistoryState
    session: SessionState
    errors: list[Exception] | None = None
