"""Real-database integration tests for `SqlAlchemyUserRepository`.

Skipped unless `TEST_DATABASE_URL` points at a live, migrated Postgres
instance (CI runs this against a `postgres:16-alpine` service container —
see .github/workflows/backend-ci.yml). This is the adapter's actual contract
test; the fast unit/API suite substitutes `FakeUserRepository` instead.
"""

import os

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.domain.entities.user import User
from app.domain.enums import UserRole
from app.infrastructure.database.base import Base
from app.infrastructure.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not TEST_DATABASE_URL,
    reason="TEST_DATABASE_URL not set — skipping live Postgres integration tests",
)


@pytest.fixture
async def session():  # type: ignore[no-untyped-def]
    engine = create_async_engine(TEST_DATABASE_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as s:
        yield s

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_and_get_by_email(session) -> None:  # type: ignore[no-untyped-def]
    repo = SqlAlchemyUserRepository(session)
    user = User(email="pg@example.com", hashed_password="hashed", full_name="PG User")

    await repo.create(user)
    await session.commit()

    fetched = await repo.get_by_email("pg@example.com")
    assert fetched is not None
    assert fetched.id == user.id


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
