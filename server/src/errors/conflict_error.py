"""HTTP 409 Conflict operational error."""

from .app_error import AppError
from server.src.constants import HTTP_STATUS


class ConflictError(AppError):
    """Raised when a request conflicts with the current state of a resource."""

    def __init__(
        self,
        message: str = "Conflict Error",
        code: str = "CONFLICT_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 409 Conflict error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional conflict details.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.CONFLICT,
        )
