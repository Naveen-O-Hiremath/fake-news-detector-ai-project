"""Shared FastAPI dependencies: DB session, repository wiring, current-user
resolution, and role-based access control guards."""

from collections.abc import Callable, Coroutine
from typing import Annotated, Any
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import TokenError
from app.domain.entities.user import User
from app.domain.enums import UserRole
from app.domain.repositories.article_repository import ArticleRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.verification_report_repository import VerificationReportRepository
from app.infrastructure.database.session import get_db_session
from app.infrastructure.repositories.sqlalchemy_article_repository import (
    SqlAlchemyArticleRepository,
)
from app.infrastructure.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository
from app.infrastructure.repositories.sqlalchemy_verification_report_repository import (
    SqlAlchemyVerificationReportRepository,
)
from app.infrastructure.security.jwt_handler import TokenType, decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_user_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> UserRepository:
    return SqlAlchemyUserRepository(session)


async def get_article_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ArticleRepository:
    return SqlAlchemyArticleRepository(session)


async def get_verification_report_repository(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> VerificationReportRepository:
    return SqlAlchemyVerificationReportRepository(session)


async def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    user_repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if token is None:
        raise credentials_exception

    try:
        user_id: UUID = decode_token(token, expected_type=TokenType.ACCESS)
    except TokenError as exc:
        raise credentials_exception from exc

    user = await user_repository.get_by_id(user_id)
    if user is None or not user.is_active:
        raise credentials_exception
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(
    *allowed_roles: UserRole,
) -> Callable[[User], Coroutine[Any, Any, User]]:
    """Dependency factory enforcing RBAC on an endpoint, e.g.
    `Depends(require_roles(UserRole.ADMIN))`."""

    async def _guard(current_user: CurrentUser) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {', '.join(r.value for r in allowed_roles)}",
            )
        return current_user

    return _guard
