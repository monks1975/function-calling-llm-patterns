"""ReWOO pattern type definitions."""

from dataclasses import dataclass, field
from typing import Any, Protocol


class ReWooTool(Protocol):
    """Protocol for ReWOO tools."""

    name: str
    description: str

    async def execute(self, input_value: str, evidence: dict[str, str]) -> str:
        """Execute the tool with given input and evidence context."""
        ...


@dataclass
class ReWooStep:
    """A single step in a ReWOO plan."""

    variable: str  # e.g., "#E1"
    tool: str
    input: str
    dependencies: list[str] = field(default_factory=list)


@dataclass
class TokenUsage:
    """Token usage tracking."""

    source: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class ReWooState:
    """State for the ReWOO workflow."""

    session_id: str
    task: str
    timestamp: int | None = None
    steps: list[ReWooStep] | None = None
    results: dict[str, str] | None = None
    result: str | None = None
    token_usage: list[TokenUsage] | None = None
    errors: list[Exception] | None = None


@dataclass
class ReWooEvidenceRecord:
    """Evidence record for storage/export."""

    session_id: str
    evidence_id: str
    content: str
    created_at: int
    step_variable: str
