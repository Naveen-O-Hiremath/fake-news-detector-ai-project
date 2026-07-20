"""Covers `api.deps` branches not reached by the happy-path integration
tests: malformed tokens and users deactivated after token issuance."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_me_with_malformed_token_returns_401(api_client: AsyncClient) -> None:
    response = await api_client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-jwt"}
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_for_deactivated_user_returns_401(
    api_client: AsyncClient,
    fake_user_repository,  # type: ignore[no-untyped-def]
) -> None:
    from app.infrastructure.security.jwt_handler import create_access_token

    payload = {"email": "gone@example.com", "password": "s3cure-pass", "full_name": "Gone"}
    register = await api_client.post("/api/v1/auth/register", json=payload)
    user_id = register.json()["id"]

    user = await fake_user_repository.get_by_id(__import__("uuid").UUID(user_id))
    user.is_active = False
    await fake_user_repository.update(user)

    token = create_access_token(user.id)
    response = await api_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_for_unknown_user_returns_401(api_client: AsyncClient) -> None:
    from uuid import uuid4

    from app.infrastructure.security.jwt_handler import create_refresh_token

    token = create_refresh_token(uuid4())
    response = await api_client.post("/api/v1/auth/refresh", json={"refresh_token": token})
    assert response.status_code == 401
