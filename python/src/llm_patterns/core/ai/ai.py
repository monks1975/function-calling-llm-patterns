"""
Core AI generation functionality.

Provides the base AiGenerate class for interacting with LLM APIs
through the OpenAI-compatible interface.
"""

import asyncio
from collections.abc import Callable
from typing import Any, Literal, Protocol

from openai import AsyncOpenAI, APIError, APITimeoutError
from openai.types.chat import ChatCompletion, ChatCompletionMessageParam

from llm_patterns.core.ai.errors import AiError, ContentModerationError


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


class AiConfig:
    """Configuration for AI generation."""

    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        max_tokens: int = 8192,
        temperature: float = 0.5,
        timeout_ms: int = 10000,
        max_retries: int = 3,
    ):
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.timeout_ms = timeout_ms
        self.max_retries = max_retries


AiName = Literal["planner", "solver", "llm", "react"]


class AiGenerate:
    """
    Core AI generation class.

    Provides completion and embedding functionality with retry logic,
    timeout handling, and event emission.
    """

    def __init__(
        self,
        config: AiConfig | dict[str, Any],
        event_bus: EventBus | None = None,
        name: AiName | None = None,
    ):
        if isinstance(config, dict):
            self._config = AiConfig(**config)
        else:
            self._config = config

        self._client = AsyncOpenAI(
            base_url=self._config.base_url,
            api_key=self._config.api_key,
            timeout=self._config.timeout_ms / 1000,
        )
        self._event_bus = event_bus
        self._name = name
        self._messages: list[ChatCompletionMessageParam] = []

    @property
    def config(self) -> AiConfig:
        """Get the AI configuration."""
        return self._config

    async def get_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        response_format: dict[str, str] | None = None,
        callbacks: AiCallbacks | None = None,
    ) -> str:
        """
        Get a completion from the AI model.

        Args:
            messages: List of chat messages
            response_format: Optional response format specification
            callbacks: Optional callbacks for completion and retry events

        Returns:
            The completion text from the model

        Raises:
            AiError: If the request fails after all retries
            ContentModerationError: If content violates moderation policies
        """
        attempt = 0
        last_error: AiError | Exception | None = None

        while attempt < self._config.max_retries:
            try:
                return await self._execute_with_timeout(messages, response_format, callbacks)
            except APIError as error:
                status = error.status_code
                headers = dict(error.response.headers) if error.response else {}
                error_details = {
                    "type": getattr(error, "type", None),
                    "code": getattr(error, "code", None),
                    "message": str(error),
                }

                # Check for content moderation errors
                error_msg = str(error).lower()
                if any(
                    term in error_msg
                    for term in [
                        "content_filter",
                        "content management policy",
                        "violates openai",
                        "content policy",
                        "flagged",
                        "moderation",
                    ]
                ):
                    if self._event_bus:
                        self._event_bus.emit(
                            {
                                "type": "error",
                                "error": ContentModerationError(
                                    str(error), attempt + 1, status, headers, error_details
                                ),
                                "context": "content_moderation",
                            }
                        )
                    raise ContentModerationError(
                        str(error), attempt + 1, status, headers, error_details
                    )

                last_error = AiError(str(error), attempt + 1, status, headers, error_details)

            except asyncio.CancelledError:
                if self._event_bus:
                    self._event_bus.emit(
                        {
                            "type": "error",
                            "error": AiError("Request cancelled"),
                            "context": "request_aborted",
                        }
                    )
                raise

            except Exception as error:
                last_error = error if isinstance(error, Exception) else Exception(str(error))

            # Handle retry
            attempt += 1
            if not await self._handle_retry(attempt, last_error, callbacks):
                break

        # Max retries exceeded
        final_error = (
            last_error
            if isinstance(last_error, AiError)
            else AiError(
                f"Failed after {self._config.max_retries} attempts. "
                f"Last error: {last_error}",
                attempt,
            )
        )

        if self._event_bus:
            self._event_bus.emit(
                {
                    "type": "error",
                    "error": final_error,
                    "context": "max_retries_exceeded",
                }
            )

        raise final_error

    async def _execute_with_timeout(
        self,
        messages: list[ChatCompletionMessageParam],
        response_format: dict[str, str] | None = None,
        callbacks: AiCallbacks | None = None,
    ) -> str:
        """Execute a completion request with timeout."""
        try:
            return await asyncio.wait_for(
                self._execute(messages, response_format, callbacks),
                timeout=self._config.timeout_ms / 1000,
            )
        except asyncio.TimeoutError:
            raise AiError(f"Request timed out after {self._config.timeout_ms}ms")

    async def _execute(
        self,
        messages: list[ChatCompletionMessageParam],
        response_format: dict[str, str] | None = None,
        callbacks: AiCallbacks | None = None,
    ) -> str:
        """Execute a completion request."""
        kwargs: dict[str, Any] = {
            "model": self._config.model,
            "messages": messages,
            "max_tokens": self._config.max_tokens,
            "temperature": self._config.temperature,
        }

        if response_format:
            kwargs["response_format"] = response_format

        completion = await self._client.chat.completions.create(**kwargs)

        if self._event_bus:
            self._event_bus.emit(
                {
                    "type": "completion",
                    "completion": completion,
                    "source": self._name or "llm",
                }
            )

        if callbacks and hasattr(callbacks, "on_completion"):
            callbacks.on_completion(completion)

        return completion.choices[0].message.content or ""

    async def _handle_retry(
        self,
        attempt: int,
        error: Exception | None,
        callbacks: AiCallbacks | None = None,
    ) -> bool:
        """Handle retry logic with exponential backoff."""
        if attempt >= self._config.max_retries:
            return False

        if self._event_bus:
            self._event_bus.emit(
                {
                    "type": "retry",
                    "error": error,
                    "context": f"attempt_{attempt}",
                }
            )

        if callbacks and hasattr(callbacks, "on_retry") and error:
            callbacks.on_retry(attempt, error)

        # Exponential backoff
        await asyncio.sleep(2**attempt)
        return True

    async def get_embedding(self, text: str) -> list[float]:
        """
        Get an embedding vector for the given text.

        Args:
            text: The text to embed

        Returns:
            List of floats representing the embedding vector
        """
        try:
            response = await self._client.embeddings.create(
                model="text-embedding-ada-002",
                input=text,
            )
            return response.data[0].embedding
        except APIError as error:
            raise AiError(
                str(error),
                status=error.status_code,
                headers=dict(error.response.headers) if error.response else {},
                details={"type": getattr(error, "type", None), "code": getattr(error, "code", None)},
            )

    def add_message(self, message: ChatCompletionMessageParam) -> None:
        """Add a message to the conversation history."""
        self._messages.append(message)

    def get_messages(self) -> list[ChatCompletionMessageParam]:
        """Get all messages in the conversation history."""
        return self._messages.copy()

    def reset_messages(self) -> None:
        """Clear the conversation history."""
        self._messages.clear()

    def cleanup(self) -> None:
        """Clean up resources."""
        self.reset_messages()
