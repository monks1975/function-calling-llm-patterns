"""ReAct pattern error classes."""

from typing import Any


class ReActError(Exception):
    """Base error for ReAct operations."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(message)
        self.details = details or {}


class ReActToolError(ReActError):
    """Error raised during tool execution."""

    def __init__(
        self,
        message: str,
        tool_name: str | None = None,
        input_value: Any = None,
        details: dict[str, Any] | None = None,
    ):
        details = details or {}
        details["tool_name"] = tool_name
        details["input"] = input_value
        super().__init__(message, details)


class ReActResponseError(ReActError):
    """Error raised when parsing model response."""

    def __init__(
        self,
        message: str,
        response: str | None = None,
        validation_errors: list[str] | None = None,
        details: dict[str, Any] | None = None,
    ):
        details = details or {}
        details["response"] = response
        details["validation_errors"] = validation_errors or []
        super().__init__(message, details)


class ReActIterationError(ReActError):
    """Error raised when iteration limit is exceeded."""

    def __init__(
        self,
        message: str,
        iteration: int | None = None,
        max_iterations: int | None = None,
        details: dict[str, Any] | None = None,
    ):
        details = details or {}
        details["iteration"] = iteration
        details["max_iterations"] = max_iterations
        super().__init__(message, details)
