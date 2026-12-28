import time
from fastapi import Request
from server.src.utils import send_response
from server.src.constants import HTTP_STATUS

START_TIME = time.monotonic()
def health_service(request:Request):
    
    status_code = HTTP_STATUS.OK
    data = {
        "message" : "Server is healthy",
        "uptime": time.monotonic() - START_TIME,
    }
    json_data = {"success": True}

    return send_response(
        request=request,
        status_code=status_code,
        data=data,
        json_data=json_data
    )