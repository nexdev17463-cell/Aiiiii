from aiogram import Router

from app.telegram.handlers.basic import router as basic_router


def build_router() -> Router:
    router = Router(name="root")
    router.include_router(basic_router)
    return router
