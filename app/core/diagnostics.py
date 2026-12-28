from app.core.config import Settings


def chat_provider_status(settings: Settings) -> str:
    provider = settings.llm_provider.strip().lower()
    if provider == "local":
        return "placeholder only"
    if provider == "openai-compatible":
        if settings.llm_api_key and settings.llm_model.strip() and settings.llm_base_url.strip():
            return "configured"
        return "incomplete"
    return "unsupported"


def transcription_status(settings: Settings) -> str:
    if not settings.voice_enabled:
        return "disabled"
    if settings.stt_api_key or settings.llm_api_key:
        return "enabled · key present"
    return "enabled · missing API key"


def speech_status(settings: Settings) -> str:
    if not settings.tts_enabled:
        return "disabled"
    has_key = bool(settings.tts_api_key or settings.llm_api_key)
    has_url = bool(settings.tts_base_url.strip() or settings.llm_base_url.strip())
    has_model = bool(settings.tts_model.strip() and settings.tts_voice.strip())
    if has_key and has_url and has_model and settings.tts_format.strip().lower() == "mp3":
        return "enabled · configuration present"
    return "enabled · configuration incomplete"


def settings_summary(settings: Settings) -> str:
    return "\n".join(
        (
            f"Chat provider: {chat_provider_status(settings)}",
            f"Conversation memory: {'enabled' if settings.memory_enabled else 'disabled'}",
            f"Memory retention limit: {settings.memory_max_turns} turns per user/chat",
            f"Voice transcription: {transcription_status(settings)}",
            f"Generated audio replies: {speech_status(settings)}",
            f"Max AI response tokens: {settings.llm_max_tokens}",
            f"AI request timeout: {settings.llm_timeout_seconds:g}s",
        )
    )
