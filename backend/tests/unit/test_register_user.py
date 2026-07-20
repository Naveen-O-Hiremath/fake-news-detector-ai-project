import pytest

from app.application.dto.auth_dto import RegisterUserInput
from app.application.use_cases.auth.register_user import RegisterUserUseCase
from app.core.exceptions import AlreadyExistsError
from app.domain.enums import UserRole
from tests.fakes import FakeUserRepository


@pytest.mark.asyncio
async def test_register_user_success() -> None:
    repo = FakeUserRepository()
    use_case = RegisterUserUseCase(repo)

    result = await use_case.execute(
        RegisterUserInput(email="Jane@Example.com", password="s3cure-pass", full_name="Jane Doe")
    )

    assert result.email == "jane@example.com"
    assert result.role == UserRole.VIEWER
    assert result.is_verified is False
    stored = await repo.get_by_email("jane@example.com")
    assert stored is not None
    assert stored.hashed_password != "s3cure-pass"  # must be hashed, never stored raw


@pytest.mark.asyncio
async def test_register_user_duplicate_email_raises() -> None:
    repo = FakeUserRepository()
    use_case = RegisterUserUseCase(repo)
    await use_case.execute(
        RegisterUserInput(email="dup@example.com", password="s3cure-pass", full_name="First")
    )

    with pytest.raises(AlreadyExistsError):
        await use_case.execute(
            RegisterUserInput(email="dup@example.com", password="other-pass", full_name="Second")
        )
