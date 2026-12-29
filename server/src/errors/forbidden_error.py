"""HTTP 403 Forbidden operational error."""

from .app_error import AppError
from server.src.constants import HTTP_STATUS


class ForbiddenError(AppError):
    """Raised when an authenticated caller lacks permission for an action."""

    def __init__(
        self,
        message: str = "Forbidden Error",
        code: str = "FORBIDDEN_ERROR",
        details: dict | None = None,
    ):
        """Initialize a 403 Forbidden error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional authorization details.
        """
        super().__init__(
            message=message,
            code=code,
            details=details,
            status_code=HTTP_STATUS.FORBIDDEN,
        )
