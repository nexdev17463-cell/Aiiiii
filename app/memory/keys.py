def memory_scope(*, chat_id: int, user_id: int) -> str:
    """Stable, isolated key for one person inside one Telegram chat."""
    return f"chat:{chat_id}:user:{user_id}"
