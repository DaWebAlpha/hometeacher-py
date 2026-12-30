from fastapi import Request
from server.src.constants import HTTP_STATUS
from server.src.utils import send_response

def not_found_middleware(request: Request, exc: Exception | None = None):
    path = request.url.path
    method = request.method
    status_code = HTTP_STATUS.NOT_FOUND
    code = "404_NOT_FOUND_ERROR"
    message = f"The requested resource '{path}' could not be found on the server"

    return send_response(
        request,
        status_code=status_code,
        view="pages/404",
        data={
            "title": code,
            "message": message,
            "code": code,
            "path": path,
            "method": method,
            "homeUrl": "/",
        },
        json_data={
            "success": False,
        },
    )
