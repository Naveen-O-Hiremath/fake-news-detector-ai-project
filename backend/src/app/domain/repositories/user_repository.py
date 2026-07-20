"""Repository port (interface) for `User` — implemented in the infrastructure
layer (`infrastructure.repositories.sqlalchemy_user_repository`).

Application-layer use cases depend on this abstract interface, never on the
concrete SQLAlchemy implementation, so persistence can be swapped or mocked
without touching business logic.
"""

from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def create(self, user: User) -> User: ...

    @abstractmethod
    async def update(self, user: User) -> User: ...

    @abstractmethod
    async def list_all(self, *, offset: int = 0, limit: int = 50) -> list[User]: ...

    @abstractmethod
    async def delete(self, user_id: UUID) -> None: ...
