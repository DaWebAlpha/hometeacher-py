"""HTTP 400 Bad Request operational error."""

from .app_error import AppError
from server.src.constants import HTTP_STATUS


class BadRequestError(AppError):
    """Raised when a client sends malformed or invalid request data."""

    def __init__(
        self,
        message: str = "Bad Request Error",
        code: str = "BAD_REQUEST_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 400 Bad Request error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional validation or request details.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.BAD_REQUEST,
        )
