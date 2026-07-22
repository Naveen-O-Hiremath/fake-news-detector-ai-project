"""Verifies role-based access control on the admin-only /users endpoints."""

import pytest
from httpx import AsyncClient

from app.domain.entities.user import User
from tests.fakes import FakeUserRepository


async def _login(api_client: AsyncClient, email: str, password: str) -> str:
    response = await api_client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    return str(response.json()["access_token"])


@pytest.mark.asyncio
async def test_non_admin_forbidden_from_listing_users(api_client: AsyncClient) -> None:
    payload = {"email": "viewer@example.com", "password": "s3cure-pass", "full_name": "Viewer"}
    await api_client.post("/api/v1/auth/register", json=payload)
    token = await _login(api_client, "viewer@example.com", "s3cure-pass")

    response = await api_client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
    body = response.json()
    assert body["error_code"] == "permission_denied"
    assert "admin" in body["message"]


@pytest.mark.asyncio
async def test_admin_can_list_users(
    api_client: AsyncClient, fake_user_repository: FakeUserRepository, admin_user: User
) -> None:
    from app.infrastructure.security.jwt_handler import create_access_token

    token = create_access_token(admin_user.id)

    response = await api_client.get("/api/v1/users", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["total"] >= 1


@pytest.mark.asyncio
async def test_anonymous_forbidden_from_users_endpoint(api_client: AsyncClient) -> None:
    response = await api_client.get("/api/v1/users")
    assert response.status_code == 401
    body = response.json()
    assert body["message"]
