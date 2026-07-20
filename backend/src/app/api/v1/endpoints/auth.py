"""Authentication endpoints: register, login, refresh, current-user profile."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import CurrentUser, get_user_repository
from app.api.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.application.dto.auth_dto import RegisterUserInput
from app.application.use_cases.auth.authenticate_user import AuthenticateUserUseCase
from app.application.use_cases.auth.refresh_token import RefreshTokenUseCase
from app.application.use_cases.auth.register_user import RegisterUserUseCase
from app.domain.repositories.user_repository import UserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserResponse:
    use_case = RegisterUserUseCase(user_repository)
    result = await use_case.execute(
        RegisterUserInput(
            email=payload.email, password=payload.password, full_name=payload.full_name
        )
    )
    return UserResponse.model_validate(result, from_attributes=True)


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> TokenResponse:
    use_case = AuthenticateUserUseCase(user_repository)
    tokens = await use_case.execute(payload.email, payload.password)
    return TokenResponse(**tokens.__dict__)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    payload: RefreshRequest,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> TokenResponse:
    use_case = RefreshTokenUseCase(user_repository)
    tokens = await use_case.execute(payload.refresh_token)
    return TokenResponse(**tokens.__dict__)


@router.get("/me", response_model=UserResponse)
async def me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user, from_attributes=True)
