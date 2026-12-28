from fastapi import APIRouter
from .health.health_route import health_router

router = APIRouter()

router.include_router(health_router)