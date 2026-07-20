"""User management endpoints — admin-only (RBAC via `require_roles`)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_user_repository, require_roles
from app.api.schemas import UserListResponse, UserResponse
from app.core.exceptions import NotFoundError
from app.domain.enums import UserRole
from app.domain.repositories.user_repository import UserRepository

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)


@router.get("", response_model=UserListResponse)
async def list_users(
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
) -> UserListResponse:
    users = await user_repository.list_all(offset=offset, limit=limit)
    return UserListResponse(
        items=[UserResponse.model_validate(u, from_attributes=True) for u in users],
        total=len(users),
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserResponse:
    user = await user_repository.get_by_id(user_id)
    if user is None:
        raise NotFoundError(f"User {user_id} not found")
    return UserResponse.model_validate(user, from_attributes=True)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> None:
    await user_repository.delete(user_id)
