"""HTTP 404 Not Found operational error."""

from .app_error import AppError
from server.src.constants import HTTP_STATUS


class NotFoundError(AppError):
    """Raised when a requested resource or endpoint cannot be found."""

    def __init__(
        self,
        message: str = "Not Found Error",
        code: str = "NOT_FOUND_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 404 Not Found error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional lookup context.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.NOT_FOUND,
        )
