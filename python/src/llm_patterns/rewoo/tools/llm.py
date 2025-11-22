"""LLM tool for ReWOO - Direct language model calls."""

import os
from typing import Any

from openai import AsyncOpenAI


class LLMTool:
    """Tool for direct language model calls."""

    name = "llm"
    description = (
        "Make a direct call to the language model for reasoning, analysis, "
        "or text generation. Use this when you need the LLM to process or "
        "analyze information from previous steps."
    )

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ):
        self._model = model or os.getenv("LLM_MODEL", "gpt-4o")
        self._api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self._base_url = base_url or os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        self._client: AsyncOpenAI | None = None

    def _get_client(self) -> AsyncOpenAI:
        """Get or create the OpenAI client."""
        if self._client is None:
            self._client = AsyncOpenAI(
                api_key=self._api_key,
                base_url=self._base_url,
            )
        return self._client

    async def execute(self, input_value: str, evidence: dict[str, str]) -> str:
        """
        Execute a direct LLM call.

        Args:
            input_value: The prompt for the LLM
            evidence: Previous evidence that can be referenced

        Returns:
            The LLM response
        """
        try:
            # Build context from evidence
            context_parts = []
            if evidence:
                context_parts.append("Available evidence:")
                for var, content in evidence.items():
                    context_parts.append(f"{var}: {content}")
                context_parts.append("")

            context = "\n".join(context_parts) if context_parts else ""

            prompt = f"{context}{input_value}" if context else input_value

            client = self._get_client()
            response = await client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2048,
                temperature=0.7,
            )

            return response.choices[0].message.content or ""

        except Exception as e:
            return f"Error calling LLM: {e}"
