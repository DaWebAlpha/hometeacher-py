from fastapi import FastAPI
from starlette.exceptions import HTTPException as StarletteHTTPException
from server.src.errors import AppError
from server.src.middlewares.error_handler_middleware import error_handler_middleware
from server.src.middlewares.not_found_middleware import not_found_middleware
from server.src.routes import router

app = FastAPI()

app.include_router(router)
app.add_exception_handler(404, not_found_middleware)
app.add_exception_handler(AppError, error_handler_middleware)
app.add_exception_handler(Exception, error_handler_middleware)
