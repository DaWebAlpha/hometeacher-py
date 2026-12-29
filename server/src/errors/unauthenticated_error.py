"""HTTP 401 Unauthenticated operational error."""

from .app_error import AppError
from server.src.constants import HTTP_STATUS


class UnauthenticatedError(AppError):
    """Raised when a request lacks valid authentication credentials."""

    def __init__(
        self,
        message: str = "Unauthenticated Error",
        code: str = "UNAUTHENTICATED_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 401 Unauthenticated error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional authentication context.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.UNAUTHENTICATED,
        )

