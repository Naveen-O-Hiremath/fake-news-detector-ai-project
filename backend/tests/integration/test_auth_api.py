import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_then_login(api_client: AsyncClient) -> None:
    register_response = await api_client.post(
        "/api/v1/auth/register",
        json={"email": "new@example.com", "password": "s3cure-pass", "full_name": "New User"},
    )
    assert register_response.status_code == 201
    body = register_response.json()
    assert body["email"] == "new@example.com"
    assert "hashed_password" not in body

    login_response = await api_client.post(
        "/api/v1/auth/login", json={"email": "new@example.com", "password": "s3cure-pass"}
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert "access_token" in tokens and "refresh_token" in tokens


@pytest.mark.asyncio
async def test_register_duplicate_email_returns_409(api_client: AsyncClient) -> None:
    payload = {"email": "dup@example.com", "password": "s3cure-pass", "full_name": "Dup"}
    await api_client.post("/api/v1/auth/register", json=payload)
    response = await api_client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409
    assert response.json()["error_code"] == "already_exists"


@pytest.mark.asyncio
async def test_login_wrong_password_returns_401(api_client: AsyncClient) -> None:
    payload = {"email": "user2@example.com", "password": "correct-pass", "full_name": "User Two"}
    await api_client.post("/api/v1/auth/register", json=payload)

    response = await api_client.post(
        "/api/v1/auth/login", json={"email": "user2@example.com", "password": "wrong-pass"}
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_requires_authentication(api_client: AsyncClient) -> None:
    response = await api_client.get("/api/v1/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_returns_current_user(api_client: AsyncClient) -> None:
    payload = {"email": "me@example.com", "password": "s3cure-pass", "full_name": "Me"}
    await api_client.post("/api/v1/auth/register", json=payload)
    login = await api_client.post(
        "/api/v1/auth/login", json={"email": "me@example.com", "password": "s3cure-pass"}
    )
    access_token = login.json()["access_token"]

    response = await api_client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"


@pytest.mark.asyncio
async def test_refresh_issues_new_token_pair(api_client: AsyncClient) -> None:
    payload = {"email": "refresh@example.com", "password": "s3cure-pass", "full_name": "Refresh"}
    await api_client.post("/api/v1/auth/register", json=payload)
    login = await api_client.post(
        "/api/v1/auth/login", json={"email": "refresh@example.com", "password": "s3cure-pass"}
    )
    refresh_token = login.json()["refresh_token"]

    response = await api_client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert response.status_code == 200
    assert "access_token" in response.json()
