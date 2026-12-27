from app.ai.transcription import OpenAICompatibleTranscriber
from app.core.config import Settings


def build_transcriber(settings: Settings) -> OpenAICompatibleTranscriber:
    api_key = settings.stt_api_key or settings.llm_api_key
    if not api_key:
        raise ValueError("STT_API_KEY or LLM_API_KEY is required for voice transcription.")
    if not settings.llm_base_url.strip():
        raise ValueError("LLM_BASE_URL is required for voice transcription.")
    if not settings.stt_model.strip():
        raise ValueError("STT_MODEL is required for voice transcription.")
    return OpenAICompatibleTranscriber(
        api_key=api_key,
        base_url=settings.llm_base_url,
        model=settings.stt_model,
    )
