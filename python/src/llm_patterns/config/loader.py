"""
Configuration Loader

Loads configuration from environment variables and optional config files.
"""

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from llm_patterns.config.providers import PROVIDERS, ProviderName
from llm_patterns.config.schema import (
    AiConfig,
    AppConfig,
    ReActConfig,
    ReWooConfig,
    ServicesConfig,
    TavilyConfig,
    DojoConfig,
    PostgresConfig,
)

# Load .env file from parent directory (shared between node and python)
_env_paths = [
    Path.cwd() / ".env",
    Path.cwd().parent / ".env",
    Path(__file__).parent.parent.parent.parent.parent / ".env",
]

for env_path in _env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        break


def _get_provider_name() -> ProviderName:
    """Get provider name from environment."""
    provider_str = os.getenv("LLM_PROVIDER", "openai").lower()
    try:
        return ProviderName(provider_str)
    except ValueError:
        return ProviderName.OPENAI


def load_ai_config(overrides: dict[str, Any] | None = None) -> AiConfig:
    """
    Load AI configuration from environment variables with optional overrides.

    Environment variables:
        LLM_PROVIDER: Provider name (openai, anthropic, groq, etc.)
        LLM_MODEL: Model identifier
        LLM_BASE_URL: Custom API endpoint
        LLM_TIMEOUT_MS: Request timeout
        LLM_MAX_RETRIES: Retry attempts
        TEMPERATURE: Sampling temperature
        MAX_TOKENS: Completion token limit
        [PROVIDER]_API_KEY: API key for the provider
    """
    overrides = overrides or {}
    provider = overrides.get("provider") or _get_provider_name()

    # Get API key from environment based on provider
    provider_def = PROVIDERS[provider]
    api_key = overrides.get("api_key") or os.getenv(provider_def.api_key_env_var)

    config_dict = {
        "provider": provider,
        "model": overrides.get("model") or os.getenv("LLM_MODEL"),
        "api_key": api_key,
        "base_url": overrides.get("base_url") or os.getenv("LLM_BASE_URL"),
        "timeout_ms": int(os.getenv("LLM_TIMEOUT_MS", "30000")),
        "max_retries": int(os.getenv("LLM_MAX_RETRIES", "3")),
    }

    # Optional parameters
    if temp := os.getenv("TEMPERATURE"):
        config_dict["temperature"] = float(temp)
    if max_tokens := os.getenv("MAX_TOKENS"):
        config_dict["max_tokens"] = int(max_tokens)

    # Apply any additional overrides
    for key, value in overrides.items():
        if value is not None:
            config_dict[key] = value

    # Remove None values
    config_dict = {k: v for k, v in config_dict.items() if v is not None}

    return AiConfig(**config_dict)


def load_react_config(overrides: dict[str, Any] | None = None) -> ReActConfig:
    """
    Load ReAct configuration from environment variables with optional overrides.
    """
    overrides = overrides or {}

    ai_overrides = overrides.pop("ai", None) or {}
    ai_config = load_ai_config(ai_overrides)

    return ReActConfig(
        ai=ai_config,
        max_iterations=overrides.get("max_iterations", 10),
        streaming=overrides.get("streaming", True),
        typing_speed=overrides.get("typing_speed", 50),
        logging=overrides.get("logging", True),
        log_dir=overrides.get("log_dir", "./logs/react"),
        tools=overrides.get("tools"),
    )


def load_rewoo_config(overrides: dict[str, Any] | None = None) -> ReWooConfig:
    """
    Load ReWOO configuration from environment variables with optional overrides.
    """
    overrides = overrides or {}

    planner_ai_overrides = overrides.pop("planner_ai", None) or {}
    solver_ai_overrides = overrides.pop("solver_ai", None)

    planner_ai = load_ai_config(planner_ai_overrides)
    solver_ai = load_ai_config(solver_ai_overrides) if solver_ai_overrides else None

    return ReWooConfig(
        planner_ai=planner_ai,
        solver_ai=solver_ai,
        max_steps=overrides.get("max_steps", 10),
        logging=overrides.get("logging", True),
        log_dir=overrides.get("log_dir", "./logs/rewoo"),
        tools=overrides.get("tools"),
    )


def load_services_config() -> ServicesConfig:
    """Load external services configuration from environment variables."""
    tavily = None
    if tavily_key := os.getenv("TAVILY_API_KEY"):
        tavily = TavilyConfig(
            api_key=tavily_key,
            search_depth=os.getenv("TAVILY_SEARCH_DEPTH", "basic"),  # type: ignore
            max_results=int(os.getenv("TAVILY_MAX_RESULTS", "5")),
        )

    dojo = None
    if dojo_key := os.getenv("DOJO_API_KEY"):
        dojo = DojoConfig(
            api_key=dojo_key,
            base_url=os.getenv("DOJO_API_BASE_URL"),
            library_uuid=os.getenv("DOJO_API_LIBRARY_UUID"),
        )

    postgres = None
    if db_url := os.getenv("DATABASE_URL"):
        postgres = PostgresConfig(connection_string=db_url)
    elif os.getenv("POSTGRES_HOST"):
        postgres = PostgresConfig(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=int(os.getenv("POSTGRES_PORT", "5432")),
            database=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            ssl=os.getenv("POSTGRES_SSL", "").lower() == "true",
        )

    return ServicesConfig(tavily=tavily, dojo=dojo, postgres=postgres)


def load_config(overrides: dict[str, Any] | None = None) -> AppConfig:
    """
    Load full application configuration from environment variables.
    """
    overrides = overrides or {}

    return AppConfig(
        env=os.getenv("NODE_ENV", "development"),  # type: ignore
        debug=os.getenv("DEBUG", "").lower() == "true",
        default_ai=load_ai_config(overrides.get("default_ai")),
        react=load_react_config(overrides.get("react")),
        rewoo=load_rewoo_config(overrides.get("rewoo")),
        services=load_services_config(),
    )
