"""Use case: authenticate a user with email/password and issue a token pair."""

from app.application.dto.auth_dto import TokenPairOutput
from app.core.exceptions import InvalidCredentialsError
from app.core.security import verify_password
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.security.jwt_handler import create_access_token, create_refresh_token


class AuthenticateUserUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    async def execute(self, email: str, password: str) -> TokenPairOutput:
        user = await self._users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Incorrect email or password")
        if not user.is_active:
            raise InvalidCredentialsError("This account has been deactivated")

        return TokenPairOutput(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )
