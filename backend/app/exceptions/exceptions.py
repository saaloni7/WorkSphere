"""Domain exceptions used across the application."""
from typing import Any, Dict, Optional


class AppException(Exception):
    status_code: int = 500
    default_message: str = "Internal server error"

    def __init__(
        self,
        message: Optional[str] = None,
        status_code: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.message = message or self.default_message
        self.status_code = status_code or self.status_code
        self.details = details or {}
        super().__init__(self.message)


class ResourceNotFoundError(AppException):
    status_code = 404
    default_message = "Resource not found"


class DuplicateResourceError(AppException):
    status_code = 409
    default_message = "Resource already exists"


class ValidationError(AppException):
    status_code = 400
    default_message = "Invalid request"


class AuthenticationError(AppException):
    status_code = 401
    default_message = "Authentication failed"


class UnauthorizedError(AppException):
    status_code = 403
    default_message = "Not authorized"


class InvalidGradeError(AppException):
    status_code = 400
    default_message = "Invalid grade value"


class GitHubIntegrationError(AppException):
    status_code = 502
    default_message = "GitHub integration error"


class RateLimitExceededError(AppException):
    status_code = 429
    default_message = "Rate limit exceeded"
