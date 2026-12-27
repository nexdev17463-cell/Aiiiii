from app.ai.speech import OpenAICompatibleSpeechGenerator
from app.core.config import Settings


def build_speech_generator(settings: Settings) -> OpenAICompatibleSpeechGenerator:
    audio_format = settings.tts_format.strip().lower()
    if audio_format != "mp3":
        raise ValueError("TTS_FORMAT must be mp3 because Telegram audio replies use MP3.")

    api_key = settings.tts_api_key or settings.llm_api_key
    base_url = settings.tts_base_url.strip() or settings.llm_base_url.strip()
    if not api_key:
        raise ValueError("TTS_API_KEY or LLM_API_KEY is required for speech generation.")
    if not base_url:
        raise ValueError("TTS_BASE_URL or LLM_BASE_URL is required for speech generation.")
    if not settings.tts_model.strip() or not settings.tts_voice.strip():
        raise ValueError("TTS_MODEL and TTS_VOICE must be configured.")
    return OpenAICompatibleSpeechGenerator(
        api_key=api_key,
        base_url=base_url,
        model=settings.tts_model,
        voice=settings.tts_voice,
        audio_format=audio_format,
    )
