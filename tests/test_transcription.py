import pytest

from app.ai.transcription_factory import build_transcriber
from app.core.config import Settings


def test_transcriber_uses_llm_key_as_fallback() -> None:
    settings = Settings(
        _env_file=None,
        llm_api_key="shared-key",
        llm_base_url="https://api.example.com/v1",
    )
    transcriber = build_transcriber(settings)
    assert transcriber._api_key == "shared-key"
    assert transcriber._model == "whisper-large-v3-turbo"


def test_transcriber_requires_api_key() -> None:
    settings = Settings(_env_file=None, llm_api_key="", stt_api_key="")
    with pytest.raises(ValueError, match="STT_API_KEY"):
        build_transcriber(settings)


def test_transcriber_accepts_separate_key() -> None:
    settings = Settings(
        _env_file=None,
        stt_api_key="stt-secret",
        llm_base_url="https://api.example.com/v1",
        stt_model="whisper-model",
    )
    transcriber = build_transcriber(settings)
    assert transcriber._api_key == "stt-secret"
