from .app_error import AppError
from server.src.constants import HTTP_STATUS

class BadRequestError(AppError):
    def __init__(
        self, 
        message:str = "Bad Request Error",
        code: str = "BAD_REQUEST_ERROR",
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.BAD_REQUEST)