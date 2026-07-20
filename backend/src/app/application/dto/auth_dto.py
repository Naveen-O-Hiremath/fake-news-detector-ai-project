"""Application-layer DTOs for auth use cases — decoupled from the API's
Pydantic request/response schemas (`api.v1.endpoints.auth` maps between them)."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.domain.enums import UserRole


@dataclass(frozen=True)
class RegisterUserInput:
    email: str
    password: str
    full_name: str


@dataclass(frozen=True)
class AuthenticatedUserOutput:
    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime


@dataclass(frozen=True)
class TokenPairOutput:
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
