import pytest

from app.memory.store import MemoryStore


@pytest.mark.asyncio
async def test_memory_is_scoped_and_requires_opt_in(tmp_path) -> None:
    store = MemoryStore(f"sqlite+aiosqlite:///{tmp_path / 'memory.db'}")
    await store.initialize()

    saved = await store.save_turn(
        chat_id=-1001,
        user_id=77,
        user_text="hello",
        assistant_text="hi",
    )
    assert saved is False

    await store.set_consent(chat_id=-1001, user_id=77, enabled=True)
    assert await store.save_turn(
        chat_id=-1001,
        user_id=77,
        user_text="I like cricket",
        assistant_text="I'll keep that in this chat's memory.",
    )
    assert "I like cricket" in await store.get_context(chat_id=-1001, user_id=77)
    assert await store.get_context(chat_id=-1002, user_id=77) == ""
    assert await store.get_context(chat_id=-1001, user_id=78) == ""


@pytest.mark.asyncio
async def test_forget_disables_and_deletes_scope(tmp_path) -> None:
    store = MemoryStore(f"sqlite+aiosqlite:///{tmp_path / 'memory.db'}")
    await store.initialize()
    await store.set_consent(chat_id=10, user_id=20, enabled=True)
    await store.save_turn(
        chat_id=10,
        user_id=20,
        user_text="private detail",
        assistant_text="acknowledged",
    )

    await store.forget(chat_id=10, user_id=20)

    assert not await store.has_consent(chat_id=10, user_id=20)
    assert await store.get_context(chat_id=10, user_id=20) == ""


@pytest.mark.asyncio
async def test_memory_retains_only_newest_configured_turns(tmp_path) -> None:
    store = MemoryStore(
        f"sqlite+aiosqlite:///{tmp_path / 'bounded.db'}",
        max_turns=2,
    )
    await store.initialize()
    await store.set_consent(chat_id=1, user_id=2, enabled=True)

    for index in range(4):
        assert await store.save_turn(
            chat_id=1,
            user_id=2,
            user_text=f"message-{index}",
            assistant_text=f"reply-{index}",
        )

    context = await store.get_context(chat_id=1, user_id=2, limit=12)
    assert "message-0" not in context
    assert "message-1" not in context
    assert "message-2" in context
    assert "message-3" in context


@pytest.mark.asyncio
async def test_retention_is_independent_between_users_and_chats(tmp_path) -> None:
    store = MemoryStore(
        f"sqlite+aiosqlite:///{tmp_path / 'scopes.db'}",
        max_turns=1,
    )
    await store.initialize()
    await store.set_consent(chat_id=1, user_id=2, enabled=True)
    await store.set_consent(chat_id=1, user_id=3, enabled=True)
    await store.save_turn(chat_id=1, user_id=2, user_text="u2-old", assistant_text="old")
    await store.save_turn(chat_id=1, user_id=2, user_text="u2-new", assistant_text="new")
    await store.save_turn(chat_id=1, user_id=3, user_text="u3-own", assistant_text="own")

    assert "u2-new" in await store.get_context(chat_id=1, user_id=2)
    assert "u2-old" not in await store.get_context(chat_id=1, user_id=2)
    assert "u3-own" in await store.get_context(chat_id=1, user_id=3)


@pytest.mark.asyncio
async def test_voice_consent_is_scoped_and_defaults_off(tmp_path) -> None:
    store = MemoryStore(f"sqlite+aiosqlite:///{tmp_path / 'voice.db'}")
    await store.initialize()

    assert not await store.has_voice_consent(chat_id=10, user_id=20)
    await store.set_voice_consent(chat_id=10, user_id=20, enabled=True)

    assert await store.has_voice_consent(chat_id=10, user_id=20)
    assert not await store.has_voice_consent(chat_id=11, user_id=20)
    assert not await store.has_voice_consent(chat_id=10, user_id=21)

    await store.set_voice_consent(chat_id=10, user_id=20, enabled=False)
    assert not await store.has_voice_consent(chat_id=10, user_id=20)


@pytest.mark.asyncio
async def test_tts_consent_is_scoped_and_defaults_off(tmp_path) -> None:
    store = MemoryStore(f"sqlite+aiosqlite:///{tmp_path / 'tts.db'}")
    await store.initialize()

    assert not await store.has_tts_consent(chat_id=10, user_id=20)
    await store.set_tts_consent(chat_id=10, user_id=20, enabled=True)

    assert await store.has_tts_consent(chat_id=10, user_id=20)
    assert not await store.has_tts_consent(chat_id=11, user_id=20)
    assert not await store.has_tts_consent(chat_id=10, user_id=21)

    await store.set_tts_consent(chat_id=10, user_id=20, enabled=False)
    assert not await store.has_tts_consent(chat_id=10, user_id=20)
