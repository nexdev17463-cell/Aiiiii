from aiogram import Router

from app.telegram.handlers.basic import router as basic_router
from app.telegram.handlers.conversation import router as conversation_router
from app.telegram.handlers.tts import router as tts_router
from app.telegram.handlers.voice import router as voice_router


def build_router() -> Router:
    router = Router(name="root")
    router.include_router(basic_router)
    router.include_router(tts_router)
    router.include_router(voice_router)
    router.include_router(conversation_router)
    return router
