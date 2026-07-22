"""Shared pytest fixtures.

`api_client` wires the real FastAPI app but overrides the repository
dependency with an in-memory fake, so integration tests exercise real
routing/validation/RBAC/error-handling without requiring Postgres/Redis.
"""

import os
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test")
os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production-use-only")
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("LOG_JSON", "false")

from httpx import ASGITransport, AsyncClient  # noqa: E402

from app.api.deps import (  # noqa: E402
    get_article_repository,
    get_user_repository,
    get_verification_report_repository,
)
from app.domain.entities.user import User  # noqa: E402
from app.domain.enums import UserRole  # noqa: E402
from app.main import app  # noqa: E402
from tests.fakes import (  # noqa: E402
    FakeArticleRepository,
    FakeUserRepository,
    FakeVerificationReportRepository,
)


@pytest.fixture
def fake_user_repository() -> FakeUserRepository:
    return FakeUserRepository()


@pytest.fixture
def fake_article_repository() -> FakeArticleRepository:
    return FakeArticleRepository()


@pytest.fixture
def fake_verification_report_repository() -> FakeVerificationReportRepository:
    return FakeVerificationReportRepository()


@pytest_asyncio.fixture
async def api_client(
    fake_user_repository: FakeUserRepository,
    fake_article_repository: FakeArticleRepository,
    fake_verification_report_repository: FakeVerificationReportRepository,
) -> AsyncGenerator[AsyncClient]:
    app.dependency_overrides[get_user_repository] = lambda: fake_user_repository
    app.dependency_overrides[get_article_repository] = lambda: fake_article_repository
    app.dependency_overrides[get_verification_report_repository] = (
        lambda: fake_verification_report_repository
    )
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def admin_user(fake_user_repository: FakeUserRepository) -> User:
    from app.core.security import hash_password

    user = User(
        email="admin@example.com",
        hashed_password=hash_password("admin-password-123"),
        full_name="Admin User",
        role=UserRole.ADMIN,
        is_verified=True,
    )
    return await fake_user_repository.create(user)
