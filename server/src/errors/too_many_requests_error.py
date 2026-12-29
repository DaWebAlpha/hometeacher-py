"""HTTP 429 Too Many Requests operational error."""

from .app_error import AppError
from server.src.constants import HTTP_STATUS


class TooManyRequestsError(AppError):
    """Raised when a client exceeds configured rate limits."""

    def __init__(
        self,
        message: str = "Too Many Requests Error",
        code: str = "TOO_MANY_REQUESTS_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 429 Too Many Requests error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional rate-limit details.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.TOO_MANY_REQUESTS,
        )
