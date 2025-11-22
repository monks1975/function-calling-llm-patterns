"""
Configuration Schema

Pydantic models for validating configuration with full type inference.
All configuration is validated at runtime to catch errors early.
"""

import os
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from llm_patterns.config.providers import PROVIDERS, ProviderName


class AiConfig(BaseModel):
    """AI Model configuration schema."""

    provider: ProviderName = Field(default=ProviderName.OPENAI, description="Provider name")
    model: str | None = Field(default=None, description="Model identifier")
    api_key: str | None = Field(default=None, description="API key (can be overridden from env)")
    base_url: str | None = Field(default=None, description="Base URL for the API")
    max_tokens: int | None = Field(default=None, gt=0, description="Maximum tokens for completion")
    temperature: float | None = Field(
        default=None, ge=0, le=2, description="Temperature for sampling (0-2)"
    )
    timeout_ms: int = Field(default=30000, gt=0, description="Request timeout in milliseconds")
    max_retries: int = Field(default=3, ge=0, le=10, description="Maximum retry attempts")
    top_p: float | None = Field(default=None, ge=0, le=1, description="Top P sampling parameter")
    frequency_penalty: float | None = Field(
        default=None, ge=-2, le=2, description="Frequency penalty (-2 to 2)"
    )
    presence_penalty: float | None = Field(
        default=None, ge=-2, le=2, description="Presence penalty (-2 to 2)"
    )

    def resolve(self) -> "ResolvedAiConfig":
        """Get resolved AI configuration with provider defaults applied."""
        provider = PROVIDERS[self.provider]

        return ResolvedAiConfig(
            provider=self.provider,
            model=self.model or provider.default_model,
            api_key=self.api_key or os.getenv(provider.api_key_env_var, ""),
            base_url=self.base_url or provider.base_url,
            max_tokens=self.max_tokens or provider.default_max_tokens,
            temperature=self.temperature if self.temperature is not None else provider.default_temperature,
            timeout_ms=self.timeout_ms,
            max_retries=self.max_retries,
            top_p=self.top_p,
            frequency_penalty=self.frequency_penalty,
            presence_penalty=self.presence_penalty,
        )


class ResolvedAiConfig(BaseModel):
    """Resolved AI configuration with all defaults applied."""

    provider: ProviderName
    model: str
    api_key: str
    base_url: str
    max_tokens: int
    temperature: float
    timeout_ms: int
    max_retries: int
    top_p: float | None = None
    frequency_penalty: float | None = None
    presence_penalty: float | None = None


class ToolConfig(BaseModel):
    """Tool configuration schema."""

    enabled: bool = Field(default=True, description="Whether the tool is enabled")
    options: dict[str, Any] | None = Field(default=None, description="Tool-specific configuration")


class ReActToolsConfig(BaseModel):
    """ReAct tools configuration."""

    calculator: ToolConfig | None = None
    search: ToolConfig | None = None
    thought: ToolConfig | None = None
    rag: ToolConfig | None = None


class ReActConfig(BaseModel):
    """ReAct pattern configuration schema."""

    ai: AiConfig = Field(default_factory=AiConfig, description="AI configuration")
    max_iterations: int = Field(
        default=10, gt=0, description="Maximum iterations before giving up"
    )
    streaming: bool = Field(default=True, description="Whether to enable streaming output")
    typing_speed: int = Field(
        default=50, ge=0, description="Typing speed for streaming (chars per second, 0 for instant)"
    )
    logging: bool = Field(default=True, description="Whether to log sessions")
    log_dir: str = Field(default="./logs/react", description="Directory for session logs")
    tools: ReActToolsConfig | None = Field(default=None, description="Tools configuration")


class ReWooToolsConfig(BaseModel):
    """ReWOO tools configuration."""

    calculator: ToolConfig | None = None
    llm: ToolConfig | None = None
    tavily: ToolConfig | None = None
    library: ToolConfig | None = None
    memory: ToolConfig | None = None


class ReWooConfig(BaseModel):
    """ReWOO pattern configuration schema."""

    planner_ai: AiConfig = Field(default_factory=AiConfig, description="AI config for the planner")
    solver_ai: AiConfig | None = Field(
        default=None, description="AI config for the solver (can differ from planner)"
    )
    max_steps: int = Field(default=10, gt=0, description="Maximum steps in a plan")
    logging: bool = Field(default=True, description="Whether to log sessions")
    log_dir: str = Field(default="./logs/rewoo", description="Directory for session logs")
    tools: ReWooToolsConfig | None = Field(default=None, description="Tools configuration")


class TavilyConfig(BaseModel):
    """Tavily search API configuration."""

    api_key: str | None = None
    search_depth: Literal["basic", "advanced"] = "basic"
    max_results: int = Field(default=5, gt=0)


class DojoConfig(BaseModel):
    """Dojo document library configuration."""

    api_key: str | None = None
    base_url: str | None = None
    library_uuid: str | None = None


class PostgresConfig(BaseModel):
    """PostgreSQL database configuration."""

    connection_string: str | None = None
    host: str = "localhost"
    port: int = Field(default=5432, gt=0)
    database: str | None = None
    user: str | None = None
    password: str | None = None
    ssl: bool = False


class ServicesConfig(BaseModel):
    """External service configuration."""

    tavily: TavilyConfig | None = None
    dojo: DojoConfig | None = None
    postgres: PostgresConfig | None = None


class AppConfig(BaseModel):
    """Root application configuration schema."""

    env: Literal["development", "production", "test"] = Field(
        default="development", description="Environment"
    )
    debug: bool = Field(default=False, description="Debug mode")
    default_ai: AiConfig | None = Field(
        default=None, description="Default AI configuration (used when pattern-specific not provided)"
    )
    react: ReActConfig | None = Field(default=None, description="ReAct pattern configuration")
    rewoo: ReWooConfig | None = Field(default=None, description="ReWOO pattern configuration")
    services: ServicesConfig | None = Field(default=None, description="External services configuration")
