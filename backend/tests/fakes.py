"""In-memory fakes for domain repository ports — used by unit tests and by
API integration tests via dependency override, so the suite runs without a
live Postgres instance."""

from uuid import UUID

from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository


class FakeUserRepository(UserRepository):
    def __init__(self) -> None:
        self._users: dict[UUID, User] = {}

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._users.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email.lower()), None)

    async def create(self, user: User) -> User:
        self._users[user.id] = user
        return user

    async def update(self, user: User) -> User:
        self._users[user.id] = user
        return user

    async def list_all(self, *, offset: int = 0, limit: int = 50) -> list[User]:
        items = sorted(self._users.values(), key=lambda u: u.created_at, reverse=True)
        return items[offset : offset + limit]

    async def delete(self, user_id: UUID) -> None:
        self._users.pop(user_id, None)
