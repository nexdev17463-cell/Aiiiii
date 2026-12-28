import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_safe_defaults() -> None:
    settings = Settings(_env_file=None)
    assert settings.llm_provider == "local"
    assert settings.memory_enabled is False
    assert settings.memory_max_turns == 100
    assert settings.voice_enabled is False
    assert settings.tts_enabled is False
    assert settings.voice_chat_enabled is False
    assert settings.voice_chat_wake_word == "hey ai"
    assert settings.telegram_api_id is None
    assert settings.telegram_api_hash == ""
    assert settings.telegram_string_session == ""
    assert settings.tts_model == "tts-1"
    assert settings.tts_voice == "alloy"
    assert settings.stt_model == "whisper-large-v3-turbo"
    assert settings.telegram_bot_token == ""
    assert settings.healthcheck_enabled is True
    assert settings.port == 8080
    assert settings.llm_timeout_seconds == 35.0


def test_host_port_environment_value_is_supported(monkeypatch) -> None:
    monkeypatch.setenv("PORT", "9000")
    settings = Settings(_env_file=None)
    assert settings.port == 9000


@pytest.mark.parametrize("timeout", [4.9, 120.1])
def test_ai_timeout_rejects_out_of_range_values(timeout: float) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, llm_timeout_seconds=timeout)


@pytest.mark.parametrize("turns", [0, 1001])
def test_memory_retention_rejects_out_of_range_values(turns: int) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, memory_max_turns=turns)


@pytest.mark.parametrize("api_id", [0, -1])
def test_voice_chat_api_id_must_be_positive(api_id: int) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, telegram_api_id=api_id)


def test_voice_chat_credentials_are_hidden_from_repr() -> None:
    settings = Settings(
        _env_file=None,
        telegram_api_id=12345,
        telegram_api_hash="hash-secret",
        telegram_string_session="session-secret",
    )
    rendered = repr(settings)
    assert "hash-secret" not in rendered
    assert "session-secret" not in rendered
