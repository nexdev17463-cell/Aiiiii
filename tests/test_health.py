from aiohttp.test_utils import TestClient, TestServer

from app.core.health import create_health_app


async def test_health_endpoint_reports_starting_until_ready() -> None:
    state = {"ready": False}
    client = TestClient(TestServer(create_health_app(lambda: state["ready"])))
    await client.start_server()
    try:
        response = await client.get("/healthz")
        assert response.status == 503
        assert await response.json() == {"status": "starting"}

        state["ready"] = True
        response = await client.get("/healthz")
        assert response.status == 200
        assert await response.json() == {"status": "ok"}
    finally:
        await client.close()
