"""Standard HTTP status codes used across API responses and error classes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Http_Status:
    """Immutable namespace mapping symbolic HTTP status names to numeric codes."""

    OK: int = 200
    CREATED: int = 201
    BAD_REQUEST: int = 400
    UNAUTHENTICATED: int = 401
    FORBIDDEN: int = 403
    NOT_FOUND: int = 404
    CONFLICT: int = 409
    TOO_MANY_REQUESTS: int = 429
    INTERNAL_SERVER_ERROR: int = 500


HTTP_STATUS = Http_Status()