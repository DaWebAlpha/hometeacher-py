"""FastAPI application instance configuration.

Separated from server startup so routes and handlers can be imported and tested
without launching Uvicorn.
"""

from fastapi import FastAPI
from server.src.routes import router

app = FastAPI()

app.include_router(router)