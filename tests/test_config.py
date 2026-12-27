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
