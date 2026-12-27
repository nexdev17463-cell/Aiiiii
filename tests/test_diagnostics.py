from app.core.config import Settings
from app.core.diagnostics import (
    chat_provider_status,
    settings_summary,
    speech_status,
    transcription_status,
)


def test_local_provider_is_reported_as_placeholder() -> None:
    assert chat_provider_status(Settings(_env_file=None)) == "placeholder only"


def test_chat_provider_configuration_is_checked() -> None:
    incomplete = Settings(_env_file=None, llm_provider="openai-compatible")
    assert chat_provider_status(incomplete) == "incomplete"

    configured = Settings(
        _env_file=None,
        llm_provider="openai-compatible",
        llm_api_key="secret",
        llm_model="model",
    )
    assert chat_provider_status(configured) == "configured"


def test_voice_and_tts_status_respect_global_switches() -> None:
    settings = Settings(_env_file=None)
    assert transcription_status(settings) == "disabled"
    assert speech_status(settings) == "disabled"


def test_settings_summary_never_contains_api_key() -> None:
    settings = Settings(
        _env_file=None,
        llm_provider="openai-compatible",
        llm_api_key="do-not-print-this",
        llm_model="model",
    )
    summary = settings_summary(settings)
    assert "configured" in summary
    assert "do-not-print-this" not in summary
