"""Explicit group-chat phrases that request the AI voice account to join a call."""

import re
import unicodedata

_SPACE = re.compile(r"\\s+")
_PUNCTUATION = re.compile(r"[^\\w\\s]", flags=re.UNICODE)
_JOIN_PHRASES = (
    "vc ai",
    "hey ai vc",
    "hey ai voice chat",
    "hey ai vc mein aao",
    "hey ai vc me aao",
    "ai vc mein aao",
    "ai vc me aao",
    "ai voice chat mein aao",
    "ai voice chat me aao",
    "ai join vc",
    "ai join voice chat",
    "ai voice chat join karo",
)


def is_voice_chat_join_request(text: str | None) -> bool:
    """Return True only for an explicit, supported VC-join phrase."""
    if not text:
        return False
    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = _PUNCTUATION.sub(" ", normalized)
    normalized = _SPACE.sub(" ", normalized).strip()
    return any(
        re.search(rf"(?<![\\w]){re.escape(phrase)}(?![\\w])", normalized)
        for phrase in _JOIN_PHRASES
    )
