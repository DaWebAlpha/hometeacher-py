from .app_error import AppError
from server.src.constants import HTTP_STATUS

class ConflictError(AppError):
    def __init__(
        self, 
        message:str = "Conflict Error",
        code: str = "CONFLICT_ERROR",
    ):
        super().__init__(message, code, status_code=HTTP_STATUS.CONFLICT)