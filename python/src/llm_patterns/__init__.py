"""
LLM Function Calling Patterns

Production-ready implementations of ReAct and ReWOO patterns for AI agents.
"""

from llm_patterns.config import (
    AiConfig,
    AppConfig,
    ReActConfig,
    ReWooConfig,
    load_ai_config,
    load_config,
    load_react_config,
    load_rewoo_config,
)
from llm_patterns.config.providers import (
    PROVIDERS,
    ProviderName,
    get_model,
    get_provider,
    list_models,
    list_providers,
)
from llm_patterns.core.ai import AiGenerate
from llm_patterns.core.ai.errors import AiError, ContentModerationError
from llm_patterns.react import ReActAgent
from llm_patterns.rewoo import ReWOO

__version__ = "2.0.0"

__all__ = [
    # Config
    "AiConfig",
    "AppConfig",
    "ReActConfig",
    "ReWooConfig",
    "load_config",
    "load_ai_config",
    "load_react_config",
    "load_rewoo_config",
    # Providers
    "PROVIDERS",
    "ProviderName",
    "get_provider",
    "get_model",
    "list_providers",
    "list_models",
    # Core AI
    "AiGenerate",
    "AiError",
    "ContentModerationError",
    # Patterns
    "ReActAgent",
    "ReWOO",
]
