"""Covers the remaining admin `/users` CRUD branches: get-by-id (found and
404) and delete."""

import pytest
from httpx import AsyncClient

from app.domain.entities.user import User
from app.infrastructure.security.jwt_handler import create_access_token
from tests.fakes import FakeUserRepository


@pytest.mark.asyncio
async def test_admin_can_get_user_by_id(
    api_client: AsyncClient, fake_user_repository: FakeUserRepository, admin_user: User
) -> None:
    token = create_access_token(admin_user.id)
    response = await api_client.get(
        f"/api/v1/users/{admin_user.id}", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["id"] == str(admin_user.id)


@pytest.mark.asyncio
async def test_admin_get_unknown_user_returns_404(
    api_client: AsyncClient, admin_user: User
) -> None:
    from uuid import uuid4

    token = create_access_token(admin_user.id)
    response = await api_client.get(
        f"/api/v1/users/{uuid4()}", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_admin_can_delete_user(
    api_client: AsyncClient, fake_user_repository: FakeUserRepository, admin_user: User
) -> None:
    token = create_access_token(admin_user.id)
    payload = {"email": "todelete@example.com", "password": "s3cure-pass", "full_name": "Delete Me"}
    register = await api_client.post("/api/v1/auth/register", json=payload)
    user_id = register.json()["id"]

    response = await api_client.delete(
        f"/api/v1/users/{user_id}", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 204
    assert await fake_user_repository.get_by_id(__import__("uuid").UUID(user_id)) is None
