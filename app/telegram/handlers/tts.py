import logging

from aiogram import Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, Message

from app.ai.speech_factory import build_speech_generator
from app.core.config import Settings, get_settings
from app.memory.runtime import get_memory_store

logger = logging.getLogger(__name__)
router = Router(name="tts")
MAX_TTS_CHARS = 1200


@router.message(Command("tts"))
async def tts_consent_handler(message: Message) -> None:
    if message.chat.type != ChatType.PRIVATE or message.from_user is None:
        await message.answer("TTS consent sirf private chat mein set kar sakte ho.")
        return

    parts = (message.text or "").split(maxsplit=1)
    choice = parts[1].strip().lower() if len(parts) > 1 else ""
    store = get_memory_store()

    # Always allow revoking consent, even if the owner has globally disabled TTS.
    if choice == "off":
        await store.set_tts_consent(
            chat_id=message.chat.id, user_id=message.from_user.id, enabled=False
        )
        await message.answer("Audio replies OFF. Ab sirf text replies milenge.")
        return

    settings = get_settings()
    if not settings.tts_enabled:
        await message.answer(
            "Audio replies owner ne abhi OFF rakhe hain. Owner ko TTS_ENABLED=true "
            "set karke supported speech provider configure karna hoga."
        )
        return

    if choice == "on":
        await store.set_tts_consent(
            chat_id=message.chat.id, user_id=message.from_user.id, enabled=True
        )
        await message.answer(
            "Audio replies ON. Private chat mein mere text answers ke baad MP3 audio "
            "bhi bheja jayega. Band karne ke liye /tts off bhejo."
        )
    else:
        await message.answer("Usage: /tts on ya /tts off")


async def maybe_send_audio_reply(
    message: Message, answer: str, settings: Settings
) -> None:
    if (
        not settings.tts_enabled
        or message.chat.type != ChatType.PRIVATE
        or message.from_user is None
    ):
        return

    store = get_memory_store()
    if not await store.has_tts_consent(
        chat_id=message.chat.id, user_id=message.from_user.id
    ):
        return

    text_to_speak = answer.strip()
    if not text_to_speak:
        return
    if len(text_to_speak) > MAX_TTS_CHARS:
        text_to_speak = text_to_speak[:MAX_TTS_CHARS]

    try:
        audio = await build_speech_generator(settings).generate(text=text_to_speak)
        await message.answer_audio(
            BufferedInputFile(audio, filename="ai-reply.mp3"),
            title="AI voice reply",
        )
    except Exception:
        # Text has already been delivered; speech failure must not break the chat.
        logger.exception("TTS generation or Telegram audio delivery failed")
