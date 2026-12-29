"""Base operational exception class for predictable HTTP error handling."""

from server.src.constants import HTTP_STATUS


class AppError(Exception):
    """Base class for all operational application errors.

    Errors marked with ``is_operational = True`` are safe to expose to API
    clients through the centralized error handler.
    """

    def __init__(
        self,
        message: str = "Internal Server Error",
        code: str = "INTERNAL_SERVER_ERROR",
        details: dict | None = None,
        status_code: int = HTTP_STATUS.INTERNAL_SERVER_ERROR,
    ):
        """Initialize an operational application error.

        Args:
            message: Human-readable error message.
            code: Machine-readable error identifier.
            details: Optional structured metadata about the error.
            status_code: HTTP status code associated with the error.
        """
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details
        self.status_code = status_code
        # Distinguishes expected domain/HTTP errors from unexpected crashes.
        self.is_operational = True
        
