from functools import lru_cache

from app.core.config import get_settings
from app.memory.store import MemoryStore


@lru_cache
def get_memory_store() -> MemoryStore:
    return MemoryStore(get_settings().database_url)
