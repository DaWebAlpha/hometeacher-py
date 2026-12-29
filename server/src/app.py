"""FastAPI application instance configuration.

Separated from server startup so routes and handlers can be imported and tested
without launching Uvicorn.
"""

from fastapi import FastAPI, Request
from starlette.exceptions import HTTPException as StarletteHTTPException
from server.src.constants import HTTP_STATUS
from server.src.errors import AppError
from server.src.middlewares.error_handler_middleware import error_handler_middleware
from server.src.middlewares.not_found_middleware import not_found_middleware
from server.src.routes import router

app = FastAPI()

app.include_router(router)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    """Format operational ``AppError`` exceptions into unified responses."""
    return error_handler_middleware(request, exc)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Route HTTP 404 errors through ``not_found_middleware`` and format others."""
    if exc.status_code == HTTP_STATUS.NOT_FOUND:
        try:
            not_found_middleware(request)
        except AppError as not_found_error:
            return error_handler_middleware(request, not_found_error)

    http_error = AppError(
        message=str(exc.detail),
        code="HTTP_ERROR",
        status_code=exc.status_code,
    )
    return error_handler_middleware(request, http_error)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Mask unexpected exceptions behind a generic HTTP 500 response."""
    return error_handler_middleware(request, exc)