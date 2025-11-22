"""ReAct tools module."""

from llm_patterns.react.tools.calculator import CalculatorTool
from llm_patterns.react.tools.search import SearchTool
from llm_patterns.react.tools.thought import ThoughtTool
from llm_patterns.react.agent import ReActTool


def get_default_tools() -> list[ReActTool]:
    """Get the default set of tools for ReAct."""
    return [
        CalculatorTool(),
        ThoughtTool(),
        # SearchTool requires TAVILY_API_KEY, so only include if configured
    ]


__all__ = [
    "CalculatorTool",
    "SearchTool",
    "ThoughtTool",
    "get_default_tools",
]
