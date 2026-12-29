from .app_error import AppError
from server.src.constants import HTTP_STATUS

class NotFoundError(AppError):
    def __init__(
        self, 
        message:str = "Not Found Error",
        code: str = "NOT_FOUND_ERROR",
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.NOT_FOUND)