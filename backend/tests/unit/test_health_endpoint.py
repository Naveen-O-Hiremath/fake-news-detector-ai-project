import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_readiness_reports_ok_when_dependencies_up(
    api_client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def _ok() -> bool:
        return True

    monkeypatch.setattr("app.api.v1.endpoints.health.check_db_connection", _ok)
    monkeypatch.setattr("app.api.v1.endpoints.health.check_redis_connection", _ok)

    response = await api_client.get("/api/v1/health/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["dependencies"] == {"database": "ok", "redis": "ok"}


@pytest.mark.asyncio
async def test_readiness_reports_degraded_when_db_down(
    api_client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def _ok() -> bool:
        return True

    async def _down() -> bool:
        return False

    monkeypatch.setattr("app.api.v1.endpoints.health.check_db_connection", _down)
    monkeypatch.setattr("app.api.v1.endpoints.health.check_redis_connection", _ok)

    response = await api_client.get("/api/v1/health/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    assert body["dependencies"]["database"] == "down"
