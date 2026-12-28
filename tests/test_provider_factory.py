import pytest

from app.ai.factory import build_response_provider
from app.ai.local import LocalPlaceholderProvider
from app.ai.openai_compatible import OpenAICompatibleProvider
from app.core.config import Settings


def test_local_provider_is_default() -> None:
    provider = build_response_provider(Settings(_env_file=None))
    assert isinstance(provider, LocalPlaceholderProvider)


def test_openai_compatible_requires_credentials() -> None:
    settings = Settings(_env_file=None, llm_provider="openai-compatible")
    with pytest.raises(ValueError, match="LLM_API_KEY"):
        build_response_provider(settings)


def test_openai_compatible_provider_can_be_created() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="openai-compatible",
        llm_api_key="test-key",
        llm_model="test-model",
        llm_timeout_seconds=48,
    )
    provider = build_response_provider(settings)
    assert isinstance(provider, OpenAICompatibleProvider)
    assert provider._timeout_seconds == 48


def test_unknown_provider_is_rejected() -> None:
    settings = Settings(_env_file=None, llm_provider="typo-provider")
    with pytest.raises(ValueError, match="Unsupported LLM_PROVIDER"):
        build_response_provider(settings)
