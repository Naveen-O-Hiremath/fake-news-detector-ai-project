"""Use case: register a new user.

Orchestrates the domain entity, password hashing, and the repository port —
has no knowledge of FastAPI, SQLAlchemy, or HTTP status codes.
"""

from app.application.dto.auth_dto import AuthenticatedUserOutput, RegisterUserInput
from app.core.exceptions import AlreadyExistsError
from app.core.security import hash_password
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository


class RegisterUserUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    async def execute(self, data: RegisterUserInput) -> AuthenticatedUserOutput:
        existing = await self._users.get_by_email(data.email)
        if existing is not None:
            raise AlreadyExistsError(f"A user with email '{data.email}' already exists")

        user = User(
            email=data.email.lower(),
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )
        created = await self._users.create(user)

        return AuthenticatedUserOutput(
            id=created.id,
            email=created.email,
            full_name=created.full_name,
            role=created.role,
            is_active=created.is_active,
            is_verified=created.is_verified,
            created_at=created.created_at,
        )
