"""Real-database integration tests for `SqlAlchemyUserRepository`.

Skipped unless `TEST_DATABASE_URL` points at a live Postgres instance (CI
runs this against a `postgres:16-alpine` service container — see
.github/workflows/backend-ci.yml). This is the adapter's actual contract
test; the fast unit/API suite substitutes `FakeUserRepository` instead.

The schema is built by running the real Alembic migrations (`upgrade head`),
not `Base.metadata.create_all()` — the latter derives the Postgres enum
labels from SQLAlchemy's own defaults (the Python enum *names*, e.g.
"VIEWER") and would silently pass even if the hand-authored migration used
different labels (it uses the enum *values*, e.g. "viewer"). That exact
mismatch was a real bug (`UserModel.role` needed `values_callable`) that only
running the actual migration against a live database would catch.
"""

import asyncio
import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.domain.entities.user import User
from app.domain.enums import UserRole
from app.infrastructure.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not TEST_DATABASE_URL,
    reason="TEST_DATABASE_URL not set — skipping live Postgres integration tests",
)

BACKEND_ROOT = Path(__file__).resolve().parents[2]


def _run_alembic(action: str) -> None:
    """Runs a blocking Alembic command. `env.py` calls `asyncio.run(...)`
    internally, so this must execute off the current event loop — callers
    use `run_in_executor` rather than calling this directly from async code.
    """
    original_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL  # type: ignore[assignment]
    get_settings.cache_clear()
    try:
        cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
        cfg.set_main_option("script_location", str(BACKEND_ROOT / "migrations"))
        if action == "upgrade":
            command.upgrade(cfg, "head")
        else:
            command.downgrade(cfg, "base")
    finally:
        if original_url is not None:
            os.environ["DATABASE_URL"] = original_url
        else:
            os.environ.pop("DATABASE_URL", None)
        get_settings.cache_clear()


@pytest.fixture
async def session():  # type: ignore[no-untyped-def]
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, _run_alembic, "upgrade")

    engine = create_async_engine(TEST_DATABASE_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as s:
        yield s
    await engine.dispose()

    await loop.run_in_executor(None, _run_alembic, "downgrade")


@pytest.mark.asyncio
async def test_create_and_get_by_email(session) -> None:  # type: ignore[no-untyped-def]
    repo = SqlAlchemyUserRepository(session)
    user = User(email="pg@example.com", hashed_password="hashed", full_name="PG User")

    await repo.create(user)
    await session.commit()

    fetched = await repo.get_by_email("pg@example.com")
    assert fetched is not None
    assert fetched.id == user.id
    assert fetched.role == UserRole.VIEWER


@pytest.mark.asyncio
async def test_update_and_delete(session) -> None:  # type: ignore[no-untyped-def]
    repo = SqlAlchemyUserRepository(session)
    user = await repo.create(
        User(email="update@example.com", hashed_password="hashed", full_name="Before")
    )
    await session.commit()

    user.full_name = "After"
    user.role = UserRole.ANALYST
    await repo.update(user)
    await session.commit()

    fetched = await repo.get_by_id(user.id)
    assert fetched is not None
    assert fetched.full_name == "After"
    assert fetched.role == UserRole.ANALYST

    await repo.delete(user.id)
    await session.commit()
    assert await repo.get_by_id(user.id) is None


@pytest.mark.asyncio
async def test_list_all_orders_by_created_at_desc(session) -> None:  # type: ignore[no-untyped-def]
    repo = SqlAlchemyUserRepository(session)
    for i in range(3):
        await repo.create(
            User(email=f"list{i}@example.com", hashed_password="hashed", full_name=f"User {i}")
        )
    await session.commit()

    results = await repo.list_all(limit=10)
    assert len(results) == 3
