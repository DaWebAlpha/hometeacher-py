"""Route definitions for service health checks."""

from fastapi import APIRouter
from server.src.services import health_service

health_router = APIRouter()

health_router.add_api_route("/health", health_service, methods=["GET"])