import pytest

from app.ai.speech_factory import build_speech_generator
from app.core.config import Settings


def test_speech_generator_uses_separate_tts_settings() -> None:
    settings = Settings(
        _env_file=None,
        tts_api_key="speech-secret",
        tts_base_url="https://speech.example/v1/",
        tts_model="speech-model",
        tts_voice="nova",
    )
    generator = build_speech_generator(settings)
    assert generator._api_key == "speech-secret"
    assert generator._base_url == "https://speech.example/v1"
    assert generator._model == "speech-model"
    assert generator._voice == "nova"


def test_speech_generator_can_reuse_chat_key_and_base_url() -> None:
    settings = Settings(
        _env_file=None,
        llm_api_key="shared-secret",
        llm_base_url="https://api.example/v1",
    )
    generator = build_speech_generator(settings)
    assert generator._api_key == "shared-secret"
    assert generator._base_url == "https://api.example/v1"


def test_speech_generator_requires_api_key() -> None:
    settings = Settings(_env_file=None, llm_api_key="", tts_api_key="")
    with pytest.raises(ValueError, match="TTS_API_KEY"):
        build_speech_generator(settings)


def test_speech_generator_restricts_format_to_mp3() -> None:
    settings = Settings(_env_file=None, tts_format="wav")
    with pytest.raises(ValueError, match="TTS_FORMAT"):
        build_speech_generator(settings)
