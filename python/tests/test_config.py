"""Tests for configuration module."""

import pytest
from llm_patterns.config import AiConfig, load_ai_config
from llm_patterns.config.providers import ProviderName, PROVIDERS, get_provider


def test_provider_name_enum():
    """Test ProviderName enum values."""
    assert ProviderName.OPENAI.value == "openai"
    assert ProviderName.ANTHROPIC.value == "anthropic"
    assert ProviderName.GROQ.value == "groq"


def test_providers_dict():
    """Test PROVIDERS dictionary contains all providers."""
    assert ProviderName.OPENAI in PROVIDERS
    assert ProviderName.ANTHROPIC in PROVIDERS
    assert ProviderName.GROQ in PROVIDERS


def test_get_provider():
    """Test get_provider function."""
    openai = get_provider(ProviderName.OPENAI)
    assert openai.name == "OpenAI"
    assert openai.base_url == "https://api.openai.com/v1"
    assert openai.default_model == "gpt-4o"


def test_ai_config_defaults():
    """Test AiConfig default values."""
    config = AiConfig()
    assert config.provider == ProviderName.OPENAI
    assert config.timeout_ms == 30000
    assert config.max_retries == 3


def test_ai_config_resolve():
    """Test AiConfig.resolve() applies provider defaults."""
    config = AiConfig(provider=ProviderName.OPENAI)
    resolved = config.resolve()

    assert resolved.model == "gpt-4o"
    assert resolved.base_url == "https://api.openai.com/v1"
    assert resolved.max_tokens == 4096
    assert resolved.temperature == 0.7


def test_ai_config_with_overrides():
    """Test AiConfig with custom values."""
    config = AiConfig(
        provider=ProviderName.ANTHROPIC,
        model="claude-3-opus-20240229",
        temperature=0.5,
        max_tokens=8192,
    )

    assert config.provider == ProviderName.ANTHROPIC
    assert config.model == "claude-3-opus-20240229"
    assert config.temperature == 0.5
    assert config.max_tokens == 8192
