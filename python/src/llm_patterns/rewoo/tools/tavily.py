"""Tavily search tool for ReWOO."""

import os
from typing import Any


class TavilyTool:
    """Tool for web search using Tavily API."""

    name = "tavily"
    description = (
        "Search the web for current information. Input should be a search query. "
        "Returns relevant results from the web."
    )

    def __init__(
        self,
        api_key: str | None = None,
        search_depth: str = "basic",
        max_results: int = 5,
    ):
        self._api_key = api_key or os.getenv("TAVILY_API_KEY")
        self._search_depth = search_depth
        self._max_results = max_results
        self._client: Any = None

    def _get_client(self) -> Any:
        """Get or create the Tavily client."""
        if self._client is None:
            if not self._api_key:
                raise ValueError("TAVILY_API_KEY is required")

            try:
                from tavily import TavilyClient

                self._client = TavilyClient(api_key=self._api_key)
            except ImportError:
                raise ImportError(
                    "tavily-python is required. Install with: pip install tavily-python"
                )

        return self._client

    async def execute(self, input_value: str, evidence: dict[str, str]) -> str:
        """
        Execute a web search.

        Args:
            input_value: The search query
            evidence: Previous evidence (not used by this tool)

        Returns:
            Search results as formatted text
        """
        try:
            client = self._get_client()

            response = client.search(
                query=input_value,
                search_depth=self._search_depth,
                max_results=self._max_results,
            )

            results = []
            for result in response.get("results", []):
                title = result.get("title", "No title")
                url = result.get("url", "")
                content = result.get("content", "")[:300]
                results.append(f"**{title}**\n{url}\n{content}")

            if not results:
                return "No search results found."

            return "\n---\n".join(results)

        except ValueError as e:
            return f"Error: {e}"
        except ImportError as e:
            return f"Error: {e}"
        except Exception as e:
            return f"Error performing search: {e}"
