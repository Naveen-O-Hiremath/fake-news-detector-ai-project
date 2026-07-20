"""User domain entity — plain dataclass, independent of the ORM/persistence model.

`infrastructure.database.models.user_model.UserModel` is the SQLAlchemy
mapping; repositories translate between the two so the domain never imports
SQLAlchemy.
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.domain.enums import UserRole


@dataclass
class User:
    email: str
    hashed_password: str
    full_name: str
    id: UUID = field(default_factory=uuid4)
    role: UserRole = UserRole.VIEWER
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def has_role(self, *roles: UserRole) -> bool:
        return self.role in roles

    def can_manage_users(self) -> bool:
        return self.role == UserRole.ADMIN
