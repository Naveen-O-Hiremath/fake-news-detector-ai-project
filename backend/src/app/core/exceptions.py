"""Domain-level exceptions, translated to HTTP responses at the API boundary.

Keeping these framework-agnostic (no FastAPI/HTTPException here) is what lets
the domain and application layers stay independent of the delivery mechanism.
"""


class AppError(Exception):
    """Base class for all application-raised errors."""

    status_code: int = 500
    error_code: str = "internal_error"

    def __init__(self, message: str, *, error_code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if error_code:
            self.error_code = error_code


class NotFoundError(AppError):
    status_code = 404
    error_code = "not_found"


class AlreadyExistsError(AppError):
    status_code = 409
    error_code = "already_exists"


class InvalidCredentialsError(AppError):
    status_code = 401
    error_code = "invalid_credentials"


class TokenError(AppError):
    status_code = 401
    error_code = "invalid_token"


class PermissionDeniedError(AppError):
    status_code = 403
    error_code = "permission_denied"


class ValidationAppError(AppError):
    status_code = 422
    error_code = "validation_error"
