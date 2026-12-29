from .app_error import AppError
from server.src.constants import HTTP_STATUS

class UnauthenticatedError(AppError):
    def __init__(
        self, 
        message:str = "Unauthenticated Error",
        code: str = "UNAUTHENTICATED_ERROR",
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.UNAUTHENTICATED)