import asyncio
import io
import logging

from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import Message

from app.ai.factory import build_response_provider
from app.ai.transcription_factory import build_transcriber
from app.core.config import get_settings
from app.memory.runtime import get_memory_store
from app.telegram.handlers.tts import maybe_send_audio_reply

logger = logging.getLogger(__name__)
router = Router(name="voice")
_voice_semaphore = asyncio.Semaphore(2)
MAX_VOICE_BYTES = 10 * 1024 * 1024
MAX_VOICE_SECONDS = 90


@router.message(Command("voice"))
async def voice_consent_handler(message: Message) -> None:
    if message.chat.type != ChatType.PRIVATE or message.from_user is None:
        await message.answer(
            "Voice transcription consent sirf private chat mein set kar sakte ho."
        )
        return

    settings = get_settings()
    if not settings.voice_enabled:
        await message.answer(
            "Voice transcription owner ne abhi OFF rakha hai. "
            "Owner ko VOICE_ENABLED=true set karna hoga."
        )
        return

    parts = (message.text or "").split(maxsplit=1)
    choice = parts[1].strip().lower() if len(parts) > 1 else ""
    store = get_memory_store()

    if choice == "on":
        await store.set_voice_consent(
            chat_id=message.chat.id, user_id=message.from_user.id, enabled=True
        )
        await message.answer(
            "Voice transcription ON. Tumhare voice messages external AI transcription "
            "provider ko text mein badalne ke liye bheje jayenge. Audio file bot disk par "
            "save nahi karega. Band karne ke liye /voice off bhejo."
        )
    elif choice == "off":
        await store.set_voice_consent(
            chat_id=message.chat.id, user_id=message.from_user.id, enabled=False
        )
        await message.answer(
            "Voice transcription OFF. Ab tumhare voice messages process nahi honge."
        )
    else:
        await message.answer("Usage: /voice on ya /voice off")


@router.message(F.voice)
async def voice_message_handler(message: Message) -> None:
    if message.chat.type != ChatType.PRIVATE or message.from_user is None:
        return

    settings = get_settings()
    if not settings.voice_enabled:
        return

    store = get_memory_store()
    if not await store.has_voice_consent(
        chat_id=message.chat.id, user_id=message.from_user.id
    ):
        await message.reply("Voice use karne se pehle /voice on bhejo.")
        return

    voice = message.voice
    if voice.duration > MAX_VOICE_SECONDS:
        await message.reply("Voice message 90 seconds se chhota bhejo.")
        return
    if voice.file_size is not None and voice.file_size > MAX_VOICE_BYTES:
        await message.reply("Voice message 10 MB se chhota bhejo.")
        return

    try:
        async with _voice_semaphore:
            await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
            telegram_file = await message.bot.get_file(voice.file_id)
            if not telegram_file.file_path:
                raise RuntimeError("Telegram did not return a downloadable voice file.")

            audio_buffer = io.BytesIO()
            await message.bot.download_file(
                telegram_file.file_path, destination=audio_buffer
            )
            audio = audio_buffer.getvalue()
            if len(audio) > MAX_VOICE_BYTES:
                await message.reply("Downloaded voice message 10 MB limit se bada hai.")
                return

            transcript = await build_transcriber(settings).transcribe(audio=audio)
            context = ""
            if settings.memory_enabled:
                context = await store.get_context(
                    chat_id=message.chat.id, user_id=message.from_user.id
                )
            answer = await build_response_provider(settings).generate(
                prompt=transcript, context=context
            )

        if settings.memory_enabled:
            await store.save_turn(
                chat_id=message.chat.id,
                user_id=message.from_user.id,
                user_text=transcript,
                assistant_text=answer,
            )
        response = f"Transcript: {transcript}\n\n{answer}"
        await message.reply(response[:4000], parse_mode=None)
        await maybe_send_audio_reply(message, answer, settings)
    except (ValueError, RuntimeError):
        logger.exception("Voice transcription or AI configuration failed")
        await message.reply(
            "Voice service configure nahi hai. Owner STT aur AI provider settings check kare."
        )
    except Exception:
        logger.exception("Voice message processing failed")
        await message.reply("Voice process nahi ho paya. Thodi der baad dobara try karo.")
