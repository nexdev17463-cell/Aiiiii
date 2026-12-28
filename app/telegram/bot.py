import logging

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.core.config import get_settings
from app.core.health import create_health_app
from app.memory.runtime import get_memory_store
from app.telegram.handlers import build_router

logger = logging.getLogger(__name__)


async def run_bot() -> None:
    settings = get_settings()
    if not settings.telegram_bot_token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is missing. Copy .env.example to .env and configure it."
        )

    # Consent preferences must persist even when conversation memory is disabled.
    await get_memory_store().initialize()

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dispatcher = Dispatcher()
    dispatcher.include_router(build_router())
    readiness = {"ready": False}
    health_runner: web.AppRunner | None = None

    try:
        if settings.healthcheck_enabled:
            health_runner = web.AppRunner(
                create_health_app(lambda: readiness["ready"]),
                access_log=None,
            )
            await health_runner.setup()
            site = web.TCPSite(health_runner, host="0.0.0.0", port=settings.port)
            await site.start()
            logger.info("Health endpoint listening on 0.0.0.0:%s/healthz", settings.port)

        me = await bot.get_me()
        logger.info("Starting %s (@%s)", me.full_name, me.username)
        readiness["ready"] = True
        await dispatcher.start_polling(bot, allowed_updates=dispatcher.resolve_used_update_types())
    finally:
        readiness["ready"] = False
        if health_runner is not None:
            await health_runner.cleanup()
        await bot.session.close()
