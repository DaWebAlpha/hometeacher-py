from fastapi import FastAPI
from server.src.routes import router

app = FastAPI()

app.include_router(router)