"""Service handler for reporting API liveness and process uptime."""

import time
from fastapi import Request
from server.src.utils import send_response
from server.src.constants import HTTP_STATUS

# Monotonic clock avoids jumps caused by system wall-clock adjustments.
START_TIME = time.monotonic()


def health_service(request: Request):
    """Return HTTP 200 with a health status message and elapsed uptime.

    Args:
        request: Incoming FastAPI/Starlette request.

    Returns:
        A ``JSONResponse`` containing ``message``, ``uptime``, and ``success``.
    """
    status_code = HTTP_STATUS.OK
    data = {
        "message": "Server is healthy",
        "uptime": time.monotonic() - START_TIME,
    }
    json_data = {"success": True}

    return send_response(
        request=request,
        status_code=status_code,
        data=data,
        json_data=json_data,
    )