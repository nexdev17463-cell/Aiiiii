from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from app.core.config import get_settings

router = Router(name="basic")


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    settings = get_settings()
    await message.answer(
        f"Namaste! Main <b>{settings.bot_display_name}</b> hoon — ek AI assistant. "
        "Main yahan sawalon, ideas aur group discussions mein madad ke liye hoon."
    )


@router.message(Command("help"))
async def help_handler(message: Message) -> None:
    await message.answer(
        "<b>Available commands</b>\n"
        "/start — introduce the assistant\n"
        "/help — show this help\n"
        "/about — explain what this AI can do\n"
        "/status — owner-only system status\n"
        "/settings — owner-only configuration summary\n"
        "/remember on|off — control your memory\n"
        "/forget — delete your memory in this chat\n"
        "/voice on|off — opt in/out of private voice transcription\n"
        "/tts on|off — opt in/out of private audio replies"
    )


@router.message(Command("about"))
async def about_handler(message: Message) -> None:
    await message.answer(
        "Main ek AI assistant hoon, human account nahi. "
        "Main Telegram Bot API ke supported features ke through kaam karta hoon. "
        "Private chat mein opt-in voice transcription aur generated audio replies "
        "bhi support karta hoon."
    )
