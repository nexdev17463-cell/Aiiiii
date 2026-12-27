from app.ai.base import ResponseProvider
from app.ai.local import LocalPlaceholderProvider
from app.ai.openai_compatible import OpenAICompatibleProvider
from app.core.config import Settings


def build_response_provider(settings: Settings) -> ResponseProvider:
    if settings.llm_provider.strip().lower() == "openai-compatible":
        if not settings.llm_api_key or not settings.llm_model:
            raise ValueError(
                "LLM_PROVIDER is openai-compatible, but LLM_API_KEY or LLM_MODEL is missing."
            )
        return OpenAICompatibleProvider(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            max_tokens=settings.llm_max_tokens,
        )
    return LocalPlaceholderProvider()
