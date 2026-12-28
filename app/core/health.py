from collections.abc import Callable

from aiohttp import web


def create_health_app(is_ready: Callable[[], bool]) -> web.Application:
    async def healthz(_request: web.Request) -> web.Response:
        if not is_ready():
            return web.json_response({"status": "starting"}, status=503)
        return web.json_response({"status": "ok"})

    app = web.Application()
    app.router.add_get("/healthz", healthz)
    return app
