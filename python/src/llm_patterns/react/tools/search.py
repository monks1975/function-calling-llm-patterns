"""Search tool using Tavily API."""

import os
from typing import Any

from llm_patterns.react.agent import ReActTool


class SearchTool(ReActTool):
    """Tool for web search using Tavily API."""

    name = "search"
    description = (
        "Search the web for current information. Input should be a search query. "
        "Returns relevant results from the web. Use this when you need up-to-date "
        "information or facts you're not certain about."
    )
    alternative_names = ["search_web", "web_search", "tavily"]

    def __init__(
        self,
        api_key: str | None = None,
        search_depth: str = "basic",
        max_results: int = 5,
    ):
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        self.search_depth = search_depth
        self.max_results = max_results
        self._client: Any = None

    def _get_client(self) -> Any:
        """Get or create the Tavily client."""
        if self._client is None:
            if not self.api_key:
                raise ValueError("TAVILY_API_KEY is required for search functionality")

            try:
                from tavily import TavilyClient

                self._client = TavilyClient(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "tavily-python is required for search functionality. "
                    "Install it with: pip install tavily-python"
                )

        return self._client

    async def execute(self, input_value: str) -> str:
        """
        Execute a web search.

        Args:
            input_value: The search query

        Returns:
            Search results as formatted text
        """
        try:
            client = self._get_client()

            # Execute search (Tavily client is synchronous)
            response = client.search(
                query=input_value,
                search_depth=self.search_depth,
                max_results=self.max_results,
            )

            # Format results
            results = []
            for result in response.get("results", []):
                title = result.get("title", "No title")
                url = result.get("url", "")
                content = result.get("content", "")[:300]
                results.append(f"**{title}**\n{url}\n{content}\n")

            if not results:
                return "No search results found."

            return "\n---\n".join(results)

        except ValueError as e:
            return f"Error: {e}"
        except ImportError as e:
            return f"Error: {e}"
        except Exception as e:
            return f"Error performing search: {e}"
