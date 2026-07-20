"""Shared domain enumerations.

Article/claim/verdict enums are defined here now (ahead of Phase 3/4/5
implementation) so the auth and RBAC layer built in Phase 2 can already
reference the full role set the platform will need.
"""

from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    ANALYST = "analyst"
    EDITOR = "editor"
    VIEWER = "viewer"


class ArticleStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    VERIFIED = "verified"
    FAILED = "failed"


class Verdict(StrEnum):
    TRUE = "true"
    MOSTLY_TRUE = "mostly_true"
    MIXED = "mixed"
    MOSTLY_FALSE = "mostly_false"
    FALSE = "false"
    UNVERIFIABLE = "unverifiable"


class SourceType(StrEnum):
    URL = "url"
    IMAGE = "image"
    PDF = "pdf"
    TEXT = "text"
