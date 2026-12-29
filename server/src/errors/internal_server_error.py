"""HTTP 500 Internal Server Error operational error."""

from server.src.constants import HTTP_STATUS
from .app_error import AppError


class InternalServerError(AppError):
    """Raised for explicit server-side failures handled by the error handler."""

    def __init__(
        self,
        message: str = "Internal Server Error",
        code: str = "INTERNAL_SERVER_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 500 Internal Server Error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional diagnostic context.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.INTERNAL_SERVER_ERROR,
        )
