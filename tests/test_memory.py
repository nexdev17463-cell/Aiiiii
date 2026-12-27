from app.memory.keys import memory_scope
from app.memory.policy import MemoryPolicy


def test_memory_scope_isolated_by_chat_and_user() -> None:
    assert memory_scope(chat_id=-1001, user_id=42) == "chat:-1001:user:42"
    assert memory_scope(chat_id=-1002, user_id=42) != memory_scope(chat_id=-1001, user_id=42)
    assert memory_scope(chat_id=-1001, user_id=43) != memory_scope(chat_id=-1001, user_id=42)


def test_memory_is_opt_in_and_disabled_by_default() -> None:
    policy = MemoryPolicy()
    assert not policy.may_persist(opted_in=True)


def test_enabled_memory_requires_opt_in() -> None:
    policy = MemoryPolicy(enabled=True)
    assert not policy.may_persist(opted_in=False)
    assert policy.may_persist(opted_in=True)
