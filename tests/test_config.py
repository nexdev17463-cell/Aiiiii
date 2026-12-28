from app.core.config import Settings


def test_safe_defaults() -> None:
    settings = Settings(_env_file=None)
    assert settings.llm_provider == "local"
    assert settings.memory_enabled is False
    assert settings.voice_enabled is False
    assert settings.tts_enabled is False
    assert settings.tts_model == "tts-1"
    assert settings.tts_voice == "alloy"
    assert settings.stt_model == "whisper-large-v3-turbo"
    assert settings.telegram_bot_token == ""
    assert settings.healthcheck_enabled is True
    assert settings.port == 8080


def test_host_port_environment_value_is_supported(monkeypatch) -> None:
    monkeypatch.setenv("PORT", "9000")
    settings = Settings(_env_file=None)
    assert settings.port == 9000
