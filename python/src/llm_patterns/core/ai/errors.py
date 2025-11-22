"""AI-related error classes."""

from typing import Any


class AiError(Exception):
    """Base error for AI-related operations."""

    def __init__(
        self,
        message: str,
        attempt: int | None = None,
        status: int | None = None,
        headers: dict[str, str] | None = None,
        details: dict[str, Any] | None = None,
    ):
        super().__init__(message)
        self.attempt = attempt
        self.status = status
        self.headers = headers or {}
        self.details = details or {}

    def __str__(self) -> str:
        parts = [self.args[0]]
        if self.status:
            parts.append(f"(status={self.status})")
        if self.attempt:
            parts.append(f"(attempt={self.attempt})")
        return " ".join(parts)


class ContentModerationError(AiError):
    """Error raised when content violates moderation policies."""

    def __init__(
        self,
        message: str,
        attempt: int | None = None,
        status: int | None = None,
        headers: dict[str, str] | None = None,
        details: dict[str, Any] | None = None,
    ):
        super().__init__(message, attempt, status, headers, details)
        self.is_moderation_error = True
