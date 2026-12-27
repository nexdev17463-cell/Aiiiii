import logging

from aiogram import Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import Message

from app.ai.factory import build_response_provider
from app.core.config import get_settings

logger = logging.getLogger(__name__)
router = Router(name="conversation")


@router.message(Command("status"))
async def status_handler(message: Message) -> None:
    settings = get_settings()
    if message.from_user is None or settings.owner_telegram_id is None:
        return
    if message.from_user.id != settings.owner_telegram_id:
        return

    me = await message.bot.get_me()
    provider_name = settings.llm_provider
    provider_ready = (
        provider_name == "local"
        or bool(settings.llm_api_key and settings.llm_model)
    )
    await message.answer(
        "<b>AI COMPANION · STATUS</b>\n"
        f"Bot: @{me.username or 'not-set'}\n"
        f"Provider: {provider_name}\n"
        f"Provider config: {'ready' if provider_ready else 'incomplete'}\n"
        f"Memory: {'enabled by config' if settings.memory_enabled else 'disabled'}\n"
        f"Owner ID: {settings.owner_telegram_id}"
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
            prompt = prompt.replace(f"@{username}", "").strip()

    if not prompt:
        await message.reply("Haan Boss, bolo — kya baat hai?")
        return

    settings = get_settings()
    try:
        provider = build_response_provider(settings)
        answer = await provider.generate(prompt=prompt)
    except (ValueError, RuntimeError):
        logger.exception("AI provider configuration error")
        answer = (
            "Mera AI provider abhi configure nahi hai. "
            "Owner ko LLM provider settings check karni hongi."
        )
    except Exception:
        logger.exception("AI response generation failed")
        answer = "Abhi response generate nahi ho paaya. Thodi der baad phir try karo."

    await message.reply(answer, parse_mode=None)
