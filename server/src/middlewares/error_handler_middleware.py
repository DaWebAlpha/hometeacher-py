"""Centralized exception handler for formatting HTTP error responses."""

import traceback
from fastapi import Request
from server.src.utils import send_response
from server.src.config import config
from server.src.constants import HTTP_STATUS


def error_handler_middleware(request: Request, exc: Exception):
    """Build a JSON or HTML response for an unhandled or operational exception.

    Operational exceptions (``is_operational = True``) expose their message,
    code, and status code. Unexpected exceptions are masked behind a generic
    HTTP 500 response. Stack traces are included in JSON only in development.

    Args:
        request: Incoming FastAPI/Starlette request.
        exc: Raised exception instance.

    Returns:
        A ``JSONResponse`` or ``TemplateResponse`` produced by ``send_response``.
    """
    is_operational = getattr(exc, "is_operational", False)
    code = (getattr(exc, "code", None) or "INTERNAL_SERVER_ERROR") if is_operational else "INTERNAL_SERVER_ERROR"
    status_code = (
        (getattr(exc, "status_code", None) or HTTP_STATUS.INTERNAL_SERVER_ERROR)
        if is_operational
        else HTTP_STATUS.INTERNAL_SERVER_ERROR
    )
    message = str(exc) if is_operational else "Something went wrong"
    details = getattr(exc, "details", None) if is_operational else None

    data = {
        "message": message,
        "code": code,
    }
    if details is not None:
        data["details"] = details

    json_data = {"success": False}
    if config.is_development:
        # Format the exception instance directly so stack traces work even outside an active `except` block.
        json_data["stack"] = "".join(traceback.format_exception(exc))

    return send_response(
        request,
        status_code=status_code,
        view="pages/error",
        data=data,
        json_data=json_data,
    )
