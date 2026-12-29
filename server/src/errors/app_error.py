from server.src.constants import HTTP_STATUS

class AppError(Exception):
    def __init__(
            self, 
            message:str = "Internal Server Error",
            code:str = "INTERNAL_SERVER_ERROR",
            status_code:int = HTTP_STATUS.INTERNAL_SERVER_ERROR
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.is_operational = True
