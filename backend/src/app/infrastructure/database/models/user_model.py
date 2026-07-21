"""SQLAlchemy ORM mapping for users. Kept separate from the domain `User`
dataclass — repositories translate between the two (see
`infrastructure.repositories.sqlalchemy_user_repository`)."""

from sqlalchemy import Boolean, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.enums import UserRole
from app.infrastructure.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class UserModel(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(
            UserRole,
            name="user_role",
            native_enum=True,
            # Without this, SQLAlchemy sends the Python enum *name*
            # ("VIEWER") to Postgres instead of its *value* ("viewer"),
            # which the migration-created enum type doesn't accept.
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        default=UserRole.VIEWER,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
