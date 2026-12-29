"""Fallback handler for unmatched HTTP routes (404 Not Found)."""

from fastapi import Request
from server.src.errors import NotFoundError


def not_found_middleware(request: Request):
    """Raise a structured ``NotFoundError`` for an unmatched request path.

    Intended to be wired to a FastAPI 404 exception handler or catch-all route
    so ``error_handler_middleware`` renders the final JSON or HTML response.

    Args:
        request: Incoming FastAPI/Starlette request.

    Raises:
        NotFoundError: Always raised with request path and method metadata.
    """
    message = f"The requested resource '{request.url.path}' could not be found on the server"
    code = "404_NOT_FOUND_ERROR"
    details = {
        "title": "404 Not Found Page",
        "path": request.url.path,
        "method": request.method,
    }
    raise NotFoundError(
        message=message,
        code=code,
        details=details,
    )
