import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_liveness(api_client: AsyncClient) -> None:
    response = await api_client.get("/api/v1/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
