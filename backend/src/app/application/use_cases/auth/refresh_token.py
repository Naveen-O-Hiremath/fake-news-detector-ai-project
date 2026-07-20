"""Use case: exchange a valid refresh token for a new access token."""

from app.application.dto.auth_dto import TokenPairOutput
from app.core.exceptions import InvalidCredentialsError
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.security.jwt_handler import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class RefreshTokenUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    async def execute(self, refresh_token: str) -> TokenPairOutput:
        user_id = decode_token(refresh_token, expected_type=TokenType.REFRESH)
        user = await self._users.get_by_id(user_id)
        if user is None or not user.is_active:
            raise InvalidCredentialsError("User not found or inactive")

        return TokenPairOutput(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )
