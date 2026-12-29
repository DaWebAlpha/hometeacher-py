from .app_error import AppError
from server.src.constants import HTTP_STATUS

class ForbiddenError(AppError):
    def __init__(
        self, 
        message:str = "Forbidden Error",
        code: str = "FORBIDDEN_ERROR",
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.FORBIDDEN)