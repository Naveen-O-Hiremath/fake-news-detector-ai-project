"""API-level tests for GET /verifications — the completed-verdicts list
backing the "Verifications" dashboard view."""

from uuid import UUID, uuid4

import pytest
from httpx import AsyncClient

from app.domain.entities.article import Article
from app.domain.entities.verification_report import VerificationReport
from app.domain.enums import ArticleStatus, SourceType, Verdict
from tests.fakes import FakeArticleRepository, FakeVerificationReportRepository


async def _register_and_login(api_client: AsyncClient, email: str) -> str:
    payload = {"email": email, "password": "s3cure-pass", "full_name": "Test User"}
    await api_client.post("/api/v1/auth/register", json=payload)
    login = await api_client.post(
        "/api/v1/auth/login", json={"email": email, "password": "s3cure-pass"}
    )
    return str(login.json()["access_token"])


@pytest.mark.asyncio
async def test_list_verifications_returns_only_own_verified_records(
    api_client: AsyncClient,
    fake_article_repository: FakeArticleRepository,
    fake_verification_report_repository: FakeVerificationReportRepository,
) -> None:
    token = await _register_and_login(api_client, "verifications-owner@example.com")
    me = await api_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    owner_id = UUID(me.json()["id"])

    mine = await fake_article_repository.create(
        Article(
            submitted_by_id=owner_id,
            source_type=SourceType.TEXT,
            raw_text="mine",
            status=ArticleStatus.VERIFIED,
        )
    )
    await fake_verification_report_repository.create(
        VerificationReport(
            article_id=mine.id, verdict=Verdict.FALSE, confidence_score=0.9, explanation="nope"
        )
    )

    someone_elses = await fake_article_repository.create(
        Article(
            submitted_by_id=uuid4(),
            source_type=SourceType.TEXT,
            raw_text="not mine",
            status=ArticleStatus.VERIFIED,
        )
    )
    await fake_verification_report_repository.create(
        VerificationReport(
            article_id=someone_elses.id,
            verdict=Verdict.TRUE,
            confidence_score=0.9,
            explanation="also nope",
        )
    )

    response = await api_client.get(
        "/api/v1/verifications", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["article"]["id"] == str(mine.id)
    assert body["items"][0]["report"]["verdict"] == "false"


@pytest.mark.asyncio
async def test_list_verifications_excludes_pending_articles(
    api_client: AsyncClient, fake_article_repository: FakeArticleRepository
) -> None:
    token = await _register_and_login(api_client, "verifications-pending@example.com")
    me = await api_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    owner_id = UUID(me.json()["id"])

    await fake_article_repository.create(
        Article(submitted_by_id=owner_id, source_type=SourceType.TEXT, raw_text="still pending")
    )

    response = await api_client.get(
        "/api/v1/verifications", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["items"] == []


@pytest.mark.asyncio
async def test_list_verifications_requires_auth(api_client: AsyncClient) -> None:
    response = await api_client.get("/api/v1/verifications")
    assert response.status_code == 401
