"""ReWOO tools module."""

from llm_patterns.rewoo.tools.calculator import CalculatorTool
from llm_patterns.rewoo.tools.llm import LLMTool
from llm_patterns.rewoo.tools.tavily import TavilyTool
from llm_patterns.rewoo.types import ReWooTool


def get_default_tools() -> list[ReWooTool]:
    """Get the default set of tools for ReWOO."""
    return [
        CalculatorTool(),
        LLMTool(),
        # TavilyTool requires TAVILY_API_KEY, so only include if configured
    ]


__all__ = [
    "CalculatorTool",
    "LLMTool",
    "TavilyTool",
    "get_default_tools",
]
