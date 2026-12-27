import asyncio
import logging
import re

from aiogram import Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import Message

from app.ai.factory import build_response_provider
from app.core.config import get_settings
from app.memory.runtime import get_memory_store
from app.telegram.handlers.tts import maybe_send_audio_reply

logger = logging.getLogger(__name__)
router = Router(name="conversation")
_ai_semaphore = asyncio.Semaphore(5)


@router.message(Command("status"))
async def status_handler(message: Message) -> None:
    settings = get_settings()
    if message.from_user is None or settings.owner_telegram_id is None:
        return
    if message.from_user.id != settings.owner_telegram_id:
        return

    me = await message.bot.get_me()
    provider_name = settings.llm_provider.strip().lower()
    if provider_name == "openai-compatible":
        provider_ready = bool(
            settings.llm_api_key and settings.llm_model and settings.llm_base_url
        )
        provider_state = "configured" if provider_ready else "incomplete"
    elif provider_name == "local":
        provider_state = "placeholder only"
    else:
        provider_state = "unsupported"

    stt_key_ready = bool(settings.stt_api_key or settings.llm_api_key)
    tts_key_ready = bool(settings.tts_api_key or settings.llm_api_key)
    tts_url_ready = bool(settings.tts_base_url or settings.llm_base_url)
    await message.answer(
        "<b>AI COMPANION · STATUS</b>\n"
        f"Bot: @{me.username or 'not-set'}\n"
        f"Provider: {provider_name}\n"
        f"Provider config: {provider_state}\n"
        f"Voice transcription: {'enabled' if settings.voice_enabled else 'disabled'}\n"
        f"STT config: {'configured' if stt_key_ready else 'missing API key'}\n"
        f"TTS: {'enabled' if settings.tts_enabled else 'disabled'}\n"
        f"TTS config: {'configured' if tts_key_ready and tts_url_ready else 'incomplete'}\n"
        f"Memory: {'enabled' if settings.memory_enabled else 'disabled'}\n"
        f"Owner ID: {settings.owner_telegram_id}"
    )


@router.message(Command("remember"))
async def remember_handler(message: Message) -> None:
    settings = get_settings()
    if message.from_user is None:
        return
    if not settings.memory_enabled:
        await message.answer(
            "Memory abhi owner configuration mein disabled hai. "
            "Owner ko MEMORY_ENABLED=true set karna hoga."
        )
        return

    parts = (message.text or "").split(maxsplit=1)
    choice = parts[1].strip().lower() if len(parts) > 1 else ""
    store = get_memory_store()

    if choice == "on":
        await store.set_consent(
            chat_id=message.chat.id, user_id=message.from_user.id, enabled=True
        )
        await message.answer(
            "Is chat mein tumhari conversation memory ON hai. "
            "Ye sirf tumhare Telegram ID aur is chat ke liye save hogi. "
            "Band karne aur saved entries delete karne ke liye /remember off use karo."
        )
    elif choice == "off":
        await store.forget(chat_id=message.chat.id, user_id=message.from_user.id)
        await message.answer(
            "Memory OFF. Is chat ki tumhari saved conversation memory delete kar di."
        )
    else:
        await message.answer("Usage: /remember on ya /remember off")


@router.message(Command("forget"))
async def forget_handler(message: Message) -> None:
    if message.from_user is None:
        return
    if not get_settings().memory_enabled:
        await message.answer("Memory disabled hai, isliye is chat mein saved memory nahi hai.")
        return
    await get_memory_store().forget(
        chat_id=message.chat.id, user_id=message.from_user.id
    )
    await message.answer(
        "Is chat ke liye tumhari saved memory delete kar di aur memory OFF kar di."
    )


@router.message(lambda message: bool(message.text) and not message.text.startswith("/"))
async def conversation_handler(message: Message) -> None:
    if message.from_user is None or message.from_user.is_bot or not message.text:
        return

    is_private = message.chat.type == ChatType.PRIVATE
    prompt = message.text.strip()

    if not is_private:
        me = await message.bot.get_me()
        username = me.username
        mentioned = bool(username and f"@{username}".casefold() in prompt.casefold())
        replied_to_bot = bool(
            message.reply_to_message
            and message.reply_to_message.from_user
            and message.reply_to_message.from_user.id == me.id
        )
        if not (mentioned or replied_to_bot):
            return
        if username:
            prompt = re.sub(re.escape(f"@{username}"), "", prompt, flags=re.IGNORECASE).strip()

    if not prompt:
        await message.reply("Haan, bolo — kya baat hai?")
        return

    settings = get_settings()
    context = ""
    store = get_memory_store() if settings.memory_enabled else None
    if store:
        context = await store.get_context(
            chat_id=message.chat.id, user_id=message.from_user.id
        )

    try:
        await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
        async with _ai_semaphore:
            provider = build_response_provider(settings)
            answer = await provider.generate(prompt=prompt, context=context)
    except (ValueError, RuntimeError):
        logger.exception("AI provider configuration error")
        answer = (
            "Mera AI provider abhi configure nahi hai. "
            "Owner ko LLM provider settings check karni hongi."
        )
    except Exception:
        logger.exception("AI response generation failed")
        answer = "Abhi response generate nahi ho paaya. Thodi der baad phir try karo."
    else:
        if store:
            await store.save_turn(
                chat_id=message.chat.id,
                user_id=message.from_user.id,
                user_text=prompt,
                assistant_text=answer,
            )

    await message.reply(answer[:4000], parse_mode=None)
    await maybe_send_audio_reply(message, answer, settings)
