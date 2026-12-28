from functools import lru_cache

from app.core.config import get_settings
from app.memory.store import MemoryStore


@lru_cache
def get_memory_store() -> MemoryStore:
    settings = get_settings()
    return MemoryStore(
        settings.database_url,
        max_turns=settings.memory_max_turns,
    )
