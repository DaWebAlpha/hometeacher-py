from .app_error import AppError
from server.src.constants import HTTP_STATUS

class TooManyRequestsError(AppError):
    def __init__(
        self,
        message: str = "Too Many Requests Error",
        code: str = "TOO_MANY_REQUESTS_ERROR",
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.TOO_MANY_REQUESTS)
