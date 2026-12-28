from pathlib import Path
from urllib.parse import unquote

import aiosqlite


class MemoryStore:
    """SQLite-backed per-chat consent and bounded conversation memory."""

    def __init__(self, database_url: str, *, max_turns: int = 100) -> None:
        prefix = "sqlite+aiosqlite:///"
        if not database_url.startswith(prefix):
            raise ValueError("Only sqlite+aiosqlite database URLs are supported.")
        raw_path = unquote(database_url[len(prefix):])
        self._database = raw_path or "./data/aiiiii.db"
        self._max_turns = max(1, min(int(max_turns), 1000))
        if self._database != ":memory:":
            Path(self._database).expanduser().parent.mkdir(parents=True, exist_ok=True)

    async def initialize(self) -> None:
        async with aiosqlite.connect(self._database) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS memory_consent (
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    enabled INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (chat_id, user_id)
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS voice_consent (
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    enabled INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (chat_id, user_id)
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS tts_consent (
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    enabled INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (chat_id, user_id)
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_turns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    user_text TEXT NOT NULL,
                    assistant_text TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            await db.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_turns_scope
                ON conversation_turns(chat_id, user_id, id DESC)
                """
            )
            await db.commit()

    async def set_consent(self, *, chat_id: int, user_id: int, enabled: bool) -> None:
        async with aiosqlite.connect(self._database) as db:
            await db.execute(
                """
                INSERT INTO memory_consent(chat_id, user_id, enabled, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(chat_id, user_id) DO UPDATE SET
                    enabled = excluded.enabled,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (chat_id, user_id, int(enabled)),
            )
            if not enabled:
                await db.execute(
                    "DELETE FROM conversation_turns WHERE chat_id = ? AND user_id = ?",
                    (chat_id, user_id),
                )
            await db.commit()

    async def has_consent(self, *, chat_id: int, user_id: int) -> bool:
        async with aiosqlite.connect(self._database) as db:
            async with db.execute(
                "SELECT enabled FROM memory_consent WHERE chat_id = ? AND user_id = ?",
                (chat_id, user_id),
            ) as cursor:
                row = await cursor.fetchone()
        return bool(row and row[0])

    async def set_voice_consent(
        self, *, chat_id: int, user_id: int, enabled: bool
    ) -> None:
        await self._set_feature_consent(
            "voice_consent", chat_id=chat_id, user_id=user_id, enabled=enabled
        )

    async def has_voice_consent(self, *, chat_id: int, user_id: int) -> bool:
        return await self._has_feature_consent(
            "voice_consent", chat_id=chat_id, user_id=user_id
        )

    async def set_tts_consent(
        self, *, chat_id: int, user_id: int, enabled: bool
    ) -> None:
        await self._set_feature_consent(
            "tts_consent", chat_id=chat_id, user_id=user_id, enabled=enabled
        )

    async def has_tts_consent(self, *, chat_id: int, user_id: int) -> bool:
        return await self._has_feature_consent(
            "tts_consent", chat_id=chat_id, user_id=user_id
        )

    async def _set_feature_consent(
        self, table: str, *, chat_id: int, user_id: int, enabled: bool
    ) -> None:
        if table not in {"voice_consent", "tts_consent"}:
            raise ValueError("Unsupported consent table.")
        async with aiosqlite.connect(self._database) as db:
            await db.execute(
                f"""
                INSERT INTO {table}(chat_id, user_id, enabled, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(chat_id, user_id) DO UPDATE SET
                    enabled = excluded.enabled,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (chat_id, user_id, int(enabled)),
            )
            await db.commit()

    async def _has_feature_consent(
        self, table: str, *, chat_id: int, user_id: int
    ) -> bool:
        if table not in {"voice_consent", "tts_consent"}:
            raise ValueError("Unsupported consent table.")
        async with aiosqlite.connect(self._database) as db:
            async with db.execute(
                f"SELECT enabled FROM {table} WHERE chat_id = ? AND user_id = ?",
                (chat_id, user_id),
            ) as cursor:
                row = await cursor.fetchone()
        return bool(row and row[0])

    async def save_turn(
        self,
        *,
        chat_id: int,
        user_id: int,
        user_text: str,
        assistant_text: str,
    ) -> bool:
        async with aiosqlite.connect(self._database) as db:
            async with db.execute(
                "SELECT enabled FROM memory_consent WHERE chat_id = ? AND user_id = ?",
                (chat_id, user_id),
            ) as cursor:
                consent = await cursor.fetchone()
            if not consent or not consent[0]:
                return False
            await db.execute(
                """
                INSERT INTO conversation_turns
                    (chat_id, user_id, user_text, assistant_text)
                VALUES (?, ?, ?, ?)
                """,
                (chat_id, user_id, user_text[:5000], assistant_text[:6000]),
            )
            await db.execute(
                """
                DELETE FROM conversation_turns
                WHERE chat_id = ? AND user_id = ?
                  AND id NOT IN (
                      SELECT id FROM conversation_turns
                      WHERE chat_id = ? AND user_id = ?
                      ORDER BY id DESC
                      LIMIT ?
                  )
                """,
                (chat_id, user_id, chat_id, user_id, self._max_turns),
            )
            await db.commit()
        return True

    async def get_context(
        self, *, chat_id: int, user_id: int, limit: int = 6
    ) -> str:
        if not await self.has_consent(chat_id=chat_id, user_id=user_id):
            return ""
        safe_limit = max(1, min(limit, 12))
        async with aiosqlite.connect(self._database) as db:
            async with db.execute(
                """
                SELECT user_text, assistant_text FROM conversation_turns
                WHERE chat_id = ? AND user_id = ?
                ORDER BY id DESC LIMIT ?
                """,
                (chat_id, user_id, safe_limit),
            ) as cursor:
                rows = await cursor.fetchall()
        rows.reverse()
        return "\n".join(
            f"User: {user_text}\nAssistant: {assistant_text}"
            for user_text, assistant_text in rows
        )

    async def forget(self, *, chat_id: int, user_id: int) -> None:
        await self.set_consent(chat_id=chat_id, user_id=user_id, enabled=False)
