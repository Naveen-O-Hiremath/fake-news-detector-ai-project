import pytest

from app.application.use_cases.auth.authenticate_user import AuthenticateUserUseCase
from app.core.exceptions import InvalidCredentialsError
from app.core.security import hash_password
from app.domain.entities.user import User
from app.infrastructure.security.jwt_handler import TokenType, decode_token
from tests.fakes import FakeUserRepository


@pytest.mark.asyncio
async def test_authenticate_user_success() -> None:
    repo = FakeUserRepository()
    user = await repo.create(
        User(
            email="jane@example.com",
            hashed_password=hash_password("correct-pass"),
            full_name="Jane",
        )
    )
    use_case = AuthenticateUserUseCase(repo)

    tokens = await use_case.execute("jane@example.com", "correct-pass")

    assert tokens.token_type == "bearer"
    assert decode_token(tokens.access_token, expected_type=TokenType.ACCESS) == user.id
    assert decode_token(tokens.refresh_token, expected_type=TokenType.REFRESH) == user.id


@pytest.mark.asyncio
async def test_authenticate_user_wrong_password_raises() -> None:
    repo = FakeUserRepository()
    await repo.create(
        User(
            email="jane@example.com",
            hashed_password=hash_password("correct-pass"),
            full_name="Jane",
        )
    )
    use_case = AuthenticateUserUseCase(repo)

    with pytest.raises(InvalidCredentialsError):
        await use_case.execute("jane@example.com", "wrong-pass")


@pytest.mark.asyncio
async def test_authenticate_unknown_email_raises() -> None:
    use_case = AuthenticateUserUseCase(FakeUserRepository())

    with pytest.raises(InvalidCredentialsError):
        await use_case.execute("nobody@example.com", "whatever")


@pytest.mark.asyncio
async def test_authenticate_inactive_user_raises() -> None:
    repo = FakeUserRepository()
    await repo.create(
        User(
            email="inactive@example.com",
            hashed_password=hash_password("correct-pass"),
            full_name="Inactive",
            is_active=False,
        )
    )
    use_case = AuthenticateUserUseCase(repo)

    with pytest.raises(InvalidCredentialsError):
        await use_case.execute("inactive@example.com", "correct-pass")
