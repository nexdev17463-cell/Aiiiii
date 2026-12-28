from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: str = "development"
    log_level: str = "INFO"
    telegram_bot_token: str = Field(default="", repr=False)
    owner_telegram_id: int | None = None
    bot_display_name: str = "Aiiiii AI"
    healthcheck_enabled: bool = True
    port: int = Field(default=8080, ge=1, le=65535)
    llm_provider: str = "local"
    llm_api_key: str = Field(default="", repr=False)
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_model: str = ""
    llm_max_tokens: int = Field(default=700, ge=100, le=2000)
    llm_timeout_seconds: float = Field(default=35.0, ge=5.0, le=120.0)
    stt_api_key: str = Field(default="", repr=False)
    stt_model: str = "whisper-large-v3-turbo"
    voice_enabled: bool = False
    tts_enabled: bool = False
    tts_api_key: str = Field(default="", repr=False)
    tts_base_url: str = ""
    tts_model: str = "tts-1"
    tts_voice: str = "alloy"
    tts_format: str = "mp3"
    voice_chat_enabled: bool = False
    telegram_api_id: int | None = Field(default=None, gt=0)
    telegram_api_hash: str = Field(default="", repr=False)
    telegram_string_session: str = Field(default="", repr=False)
    voice_chat_wake_word: str = "hey ai"
    database_url: str = "sqlite+aiosqlite:///./data/aiiiii.db"
    memory_enabled: bool = False
    memory_max_turns: int = Field(default=100, ge=1, le=1000)


@lru_cache
def get_settings() -> Settings:
    return Settings()
