"""
Model Provider Definitions

Defines all supported LLM providers with their base URLs, available models,
and default configurations. Add new providers here to extend support.
"""

from enum import Enum
from typing import Literal

from pydantic import BaseModel


class ProviderName(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GROQ = "groq"
    TOGETHER = "together"
    DEEPSEEK = "deepseek"
    CEREBRAS = "cerebras"
    OLLAMA = "ollama"
    CUSTOM = "custom"


class ModelDefinition(BaseModel):
    """Model definition with capabilities and limits."""

    id: str
    name: str
    context_window: int
    max_output_tokens: int
    supports_function_calling: bool
    supports_vision: bool
    input_cost_per_1k: float | None = None
    output_cost_per_1k: float | None = None


class ProviderDefinition(BaseModel):
    """Provider configuration with base URLs and model information."""

    name: str
    base_url: str
    api_key_env_var: str
    requires_api_key: bool
    models: list[ModelDefinition]
    default_model: str
    default_max_tokens: int
    default_temperature: float


PROVIDERS: dict[ProviderName, ProviderDefinition] = {
    ProviderName.OPENAI: ProviderDefinition(
        name="OpenAI",
        base_url="https://api.openai.com/v1",
        api_key_env_var="OPENAI_API_KEY",
        requires_api_key=True,
        default_model="gpt-4o",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="gpt-4o",
                name="GPT-4o",
                context_window=128000,
                max_output_tokens=16384,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.0025,
                output_cost_per_1k=0.01,
            ),
            ModelDefinition(
                id="gpt-4o-mini",
                name="GPT-4o Mini",
                context_window=128000,
                max_output_tokens=16384,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.00015,
                output_cost_per_1k=0.0006,
            ),
            ModelDefinition(
                id="gpt-4-turbo",
                name="GPT-4 Turbo",
                context_window=128000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.01,
                output_cost_per_1k=0.03,
            ),
            ModelDefinition(
                id="gpt-3.5-turbo",
                name="GPT-3.5 Turbo",
                context_window=16385,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
                input_cost_per_1k=0.0005,
                output_cost_per_1k=0.0015,
            ),
        ],
    ),
    ProviderName.ANTHROPIC: ProviderDefinition(
        name="Anthropic",
        base_url="https://api.anthropic.com/v1",
        api_key_env_var="ANTHROPIC_API_KEY",
        requires_api_key=True,
        default_model="claude-sonnet-4-20250514",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="claude-sonnet-4-20250514",
                name="Claude Sonnet 4",
                context_window=200000,
                max_output_tokens=8192,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.003,
                output_cost_per_1k=0.015,
            ),
            ModelDefinition(
                id="claude-3-5-sonnet-20241022",
                name="Claude 3.5 Sonnet",
                context_window=200000,
                max_output_tokens=8192,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.003,
                output_cost_per_1k=0.015,
            ),
            ModelDefinition(
                id="claude-3-opus-20240229",
                name="Claude 3 Opus",
                context_window=200000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.015,
                output_cost_per_1k=0.075,
            ),
            ModelDefinition(
                id="claude-3-haiku-20240307",
                name="Claude 3 Haiku",
                context_window=200000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=True,
                input_cost_per_1k=0.00025,
                output_cost_per_1k=0.00125,
            ),
        ],
    ),
    ProviderName.GROQ: ProviderDefinition(
        name="Groq",
        base_url="https://api.groq.com/openai/v1",
        api_key_env_var="GROQ_API_KEY",
        requires_api_key=True,
        default_model="llama-3.3-70b-versatile",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="llama-3.3-70b-versatile",
                name="Llama 3.3 70B Versatile",
                context_window=128000,
                max_output_tokens=32768,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="llama-3.1-8b-instant",
                name="Llama 3.1 8B Instant",
                context_window=128000,
                max_output_tokens=8192,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="mixtral-8x7b-32768",
                name="Mixtral 8x7B",
                context_window=32768,
                max_output_tokens=32768,
                supports_function_calling=True,
                supports_vision=False,
            ),
        ],
    ),
    ProviderName.TOGETHER: ProviderDefinition(
        name="Together AI",
        base_url="https://api.together.xyz/v1",
        api_key_env_var="TOGETHER_API_KEY",
        requires_api_key=True,
        default_model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
                name="Llama 3.1 70B Instruct Turbo",
                context_window=128000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo",
                name="Llama 3.1 8B Instruct Turbo",
                context_window=128000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="Qwen/Qwen2.5-72B-Instruct-Turbo",
                name="Qwen 2.5 72B Instruct Turbo",
                context_window=32768,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
        ],
    ),
    ProviderName.DEEPSEEK: ProviderDefinition(
        name="DeepSeek",
        base_url="https://api.deepseek.com/v1",
        api_key_env_var="DEEPSEEK_API_KEY",
        requires_api_key=True,
        default_model="deepseek-chat",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="deepseek-chat",
                name="DeepSeek Chat",
                context_window=64000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
                input_cost_per_1k=0.00014,
                output_cost_per_1k=0.00028,
            ),
            ModelDefinition(
                id="deepseek-coder",
                name="DeepSeek Coder",
                context_window=64000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
                input_cost_per_1k=0.00014,
                output_cost_per_1k=0.00028,
            ),
        ],
    ),
    ProviderName.CEREBRAS: ProviderDefinition(
        name="Cerebras",
        base_url="https://api.cerebras.ai/v1",
        api_key_env_var="CEREBRAS_API_KEY",
        requires_api_key=True,
        default_model="llama3.1-70b",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="llama3.1-70b",
                name="Llama 3.1 70B",
                context_window=8192,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="llama3.1-8b",
                name="Llama 3.1 8B",
                context_window=8192,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
        ],
    ),
    ProviderName.OLLAMA: ProviderDefinition(
        name="Ollama",
        base_url="http://localhost:11434/v1",
        api_key_env_var="OLLAMA_API_KEY",
        requires_api_key=False,
        default_model="llama3.2",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[
            ModelDefinition(
                id="llama3.2",
                name="Llama 3.2",
                context_window=128000,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="qwen2.5:14b",
                name="Qwen 2.5 14B",
                context_window=32768,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
            ModelDefinition(
                id="mistral",
                name="Mistral 7B",
                context_window=32768,
                max_output_tokens=4096,
                supports_function_calling=True,
                supports_vision=False,
            ),
        ],
    ),
    ProviderName.CUSTOM: ProviderDefinition(
        name="Custom Provider",
        base_url="",
        api_key_env_var="CUSTOM_API_KEY",
        requires_api_key=False,
        default_model="",
        default_max_tokens=4096,
        default_temperature=0.7,
        models=[],
    ),
}


def get_provider(name: ProviderName) -> ProviderDefinition:
    """Get provider definition by name."""
    return PROVIDERS[name]


def get_model(provider_name: ProviderName, model_id: str) -> ModelDefinition | None:
    """Get model definition by provider and model ID."""
    provider = PROVIDERS[provider_name]
    for model in provider.models:
        if model.id == model_id:
            return model
    return None


def list_providers() -> list[ProviderName]:
    """List all available providers."""
    return list(PROVIDERS.keys())


def list_models(provider_name: ProviderName) -> list[ModelDefinition]:
    """List all models for a provider."""
    return PROVIDERS[provider_name].models
