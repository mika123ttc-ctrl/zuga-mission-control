from fastapi import APIRouter

from backend.api import health, recommendations, crawl

api_router = APIRouter()

api_router.include_router(health.router, tags=["monitoring"])
api_router.include_router(recommendations.router, tags=["recommendations"])
api_router.include_router(crawl.router, tags=["crawling"])
