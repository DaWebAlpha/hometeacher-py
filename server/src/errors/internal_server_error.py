from server.src.constants import HTTP_STATUS
from .app_error import AppError

class InternalServerError(AppError):
    def __init__(
        self, 
        message:str = "Internal Server Error",
        code:str = "INTERNAL_SERVER_ERROR"
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.INTERNAL_SERVER_ERROR)

    