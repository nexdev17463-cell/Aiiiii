from app.ai.base import ResponseProvider
from app.ai.local import LocalPlaceholderProvider
from app.ai.openai_compatible import OpenAICompatibleProvider
from app.core.config import Settings


def build_response_provider(settings: Settings) -> ResponseProvider:
    provider_name = settings.llm_provider.strip().lower()
    if provider_name == "local":
        return LocalPlaceholderProvider()
    if provider_name == "openai-compatible":
        if not settings.llm_api_key or not settings.llm_model or not settings.llm_base_url:
            raise ValueError(
                "LLM_PROVIDER is openai-compatible, but LLM_API_KEY, "
                "LLM_MODEL, or LLM_BASE_URL is missing."
            )
        return OpenAICompatibleProvider(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            max_tokens=settings.llm_max_tokens,
            timeout_seconds=settings.llm_timeout_seconds,
        )
    raise ValueError(
        f"Unsupported LLM_PROVIDER: {settings.llm_provider}. "
        "Use 'local' or 'openai-compatible'."
    )
