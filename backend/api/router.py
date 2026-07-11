from fastapi import APIRouter

from backend.api import health, recommendations

api_router = APIRouter()

api_router.include_router(health.router, tags=["monitoring"])
api_router.include_router(recommendations.router, tags=["recommendations"])
