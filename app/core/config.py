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
    telegram_bot_token: str = ""
    owner_telegram_id: int | None = None
    bot_display_name: str = "Aiiiii AI"
    llm_provider: str = "local"
    llm_api_key: str = Field(default="", repr=False)
    llm_model: str = ""
    database_url: str = "sqlite+aiosqlite:///./data/aiiiii.db"
    memory_enabled: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
