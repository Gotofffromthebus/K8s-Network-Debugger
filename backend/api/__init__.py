"""
API routes for K8s Network Debugger
"""

from fastapi import APIRouter
from backend.api.analysis import router as analysis_router
from backend.api.visualization import router as visualization_router
from backend.api.ai import router as ai_router
from backend.api.kubernetes import router as k8s_router

# Main API router
router = APIRouter()

# Include sub-routers
router.include_router(analysis_router, prefix="/analysis", tags=["analysis"])
router.include_router(visualization_router, prefix="/visualization", tags=["visualization"])
router.include_router(ai_router, prefix="/ai", tags=["ai"])
router.include_router(k8s_router, prefix="/k8s", tags=["kubernetes"])
