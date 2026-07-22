"""API-level tests for article submission/retrieval. The async verification
job (Celery) and OCR/URL-fetch side effects are mocked — this tier tests
routing, validation, ownership, and RBAC, not the AI pipeline itself (see
tests/unit/test_fact_check_service.py for that)."""

from unittest.mock import patch
from uuid import uuid4

import pytest
from httpx import AsyncClient

from app.domain.entities.article import Article
from app.domain.enums import SourceType
from app.infrastructure.security.jwt_handler import create_access_token
from tests.fakes import FakeArticleRepository


async def _register_and_login(api_client: AsyncClient, email: str) -> str:
    payload = {"email": email, "password": "s3cure-pass", "full_name": "Test User"}
    await api_client.post("/api/v1/auth/register", json=payload)
    login = await api_client.post(
        "/api/v1/auth/login", json={"email": email, "password": "s3cure-pass"}
    )
    return str(login.json()["access_token"])


@pytest.mark.asyncio
async def test_submit_text_article_enqueues_verification(api_client: AsyncClient) -> None:
    token = await _register_and_login(api_client, "text-submit@example.com")

    with patch("app.api.v1.endpoints.articles.verify_article_task") as mock_task:
        response = await api_client.post(
            "/api/v1/articles/text",
            json={"text": "The moon landing was faked."},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending"
    assert body["source_type"] == "text"
    mock_task.delay.assert_called_once_with(body["id"])


@pytest.mark.asyncio
async def test_submit_text_article_requires_auth(api_client: AsyncClient) -> None:
    response = await api_client.post("/api/v1/articles/text", json={"text": "some claim"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_submit_empty_text_is_rejected(api_client: AsyncClient) -> None:
    token = await _register_and_login(api_client, "empty-submit@example.com")

    response = await api_client.post(
        "/api/v1/articles/text",
        json={"text": ""},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_submit_url_article_extracts_text_and_enqueues(api_client: AsyncClient) -> None:
    token = await _register_and_login(api_client, "url-submit@example.com")

    with (
        patch(
            "app.api.v1.endpoints.articles.extract_text_from_url",
            return_value="extracted article body text",
        ),
        patch("app.api.v1.endpoints.articles.verify_article_task") as mock_task,
    ):
        response = await api_client.post(
            "/api/v1/articles/url",
            json={"url": "https://example.com/news/story"},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 201
    body = response.json()
    assert body["source_type"] == "url"
    assert body["source_url"] == "https://example.com/news/story"
    mock_task.delay.assert_called_once()


@pytest.mark.asyncio
async def test_submit_upload_extracts_text_via_ocr(api_client: AsyncClient) -> None:
    token = await _register_and_login(api_client, "upload-submit@example.com")

    with (
        patch(
            "app.api.v1.endpoints.articles.extract_text_from_upload",
            return_value="text extracted from the image",
        ),
        patch("app.api.v1.endpoints.articles.verify_article_task") as mock_task,
    ):
        response = await api_client.post(
            "/api/v1/articles/upload",
            files={"file": ("claim.png", b"fake-png-bytes", "image/png")},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert response.status_code == 201
    body = response.json()
    assert body["source_type"] == "image"
    mock_task.delay.assert_called_once()


@pytest.mark.asyncio
async def test_list_articles_returns_only_own_articles(
    api_client: AsyncClient, fake_article_repository: FakeArticleRepository
) -> None:
    token = await _register_and_login(api_client, "list-owner@example.com")
    me = await api_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    owner_id = me.json()["id"]

    await fake_article_repository.create(
        Article(submitted_by_id=uuid4(), source_type=SourceType.TEXT, raw_text="someone else's")
    )
    with patch("app.api.v1.endpoints.articles.verify_article_task"):
        await api_client.post(
            "/api/v1/articles/text",
            json={"text": "my own claim"},
            headers={"Authorization": f"Bearer {token}"},
        )

    response = await api_client.get(
        "/api/v1/articles", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert all(item["id"] for item in body["items"])
    __import__("uuid").UUID(owner_id)  # sanity: owner_id is a real UUID


@pytest.mark.asyncio
async def test_get_own_article_returns_pending_report_none(api_client: AsyncClient) -> None:
    token = await _register_and_login(api_client, "get-own@example.com")

    with patch("app.api.v1.endpoints.articles.verify_article_task"):
        submit = await api_client.post(
            "/api/v1/articles/text",
            json={"text": "claim to check"},
            headers={"Authorization": f"Bearer {token}"},
        )
    article_id = submit.json()["id"]

    response = await api_client.get(
        f"/api/v1/articles/{article_id}", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["article"]["id"] == article_id
    assert body["report"] is None


@pytest.mark.asyncio
async def test_get_other_users_article_is_forbidden(
    api_client: AsyncClient, fake_article_repository: FakeArticleRepository
) -> None:
    token = await _register_and_login(api_client, "not-the-owner@example.com")
    other_article = await fake_article_repository.create(
        Article(submitted_by_id=uuid4(), source_type=SourceType.TEXT, raw_text="not yours")
    )

    response = await api_client.get(
        f"/api/v1/articles/{other_article.id}", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_admin_can_view_any_article(
    api_client: AsyncClient, fake_article_repository: FakeArticleRepository, admin_user
) -> None:
    other_article = await fake_article_repository.create(
        Article(submitted_by_id=uuid4(), source_type=SourceType.TEXT, raw_text="someone else's")
    )
    token = create_access_token(admin_user.id)

    response = await api_client.get(
        f"/api/v1/articles/{other_article.id}", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_stats_reflects_own_submissions_only(
    api_client: AsyncClient, fake_article_repository: FakeArticleRepository
) -> None:
    token = await _register_and_login(api_client, "stats-owner@example.com")

    await fake_article_repository.create(
        Article(submitted_by_id=uuid4(), source_type=SourceType.TEXT, raw_text="someone else's")
    )
    with patch("app.api.v1.endpoints.articles.verify_article_task"):
        await api_client.post(
            "/api/v1/articles/text",
            json={"text": "my own claim"},
            headers={"Authorization": f"Bearer {token}"},
        )

    response = await api_client.get(
        "/api/v1/articles/stats", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total_articles"] == 1
    assert body["pending_count"] == 1
    assert len(body["daily_volume"]) == 14
    assert len(body["verdict_distribution"]) == 6


@pytest.mark.asyncio
async def test_stats_requires_auth(api_client: AsyncClient) -> None:
    response = await api_client.get("/api/v1/articles/stats")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_nonexistent_article_returns_404(api_client: AsyncClient) -> None:
    token = await _register_and_login(api_client, "not-found@example.com")

    response = await api_client.get(
        f"/api/v1/articles/{uuid4()}", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
