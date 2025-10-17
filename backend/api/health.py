"""
Health check endpoints for Kubernetes probes
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import time
import asyncio

from backend.core.observability import health_checker, logger

router = APIRouter()

@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Liveness probe endpoint
    Returns basic health status
    """
    try:
        # Basic health check - just return OK if we can respond
        return {
            "status": "healthy",
            "timestamp": time.time(),
            "service": "k8s-network-debugger"
        }
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(status_code=503, detail="Service unhealthy")

@router.get("/ready")
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness probe endpoint
    Checks if service is ready to accept requests
    """
    try:
        # Run comprehensive health checks
        health_status = await health_checker.run_checks()
        
        if health_status.status == "unhealthy":
            raise HTTPException(
                status_code=503, 
                detail=f"Service not ready: {health_status.checks}"
            )
        
        return {
            "status": health_status.status,
            "checks": health_status.checks,
            "timestamp": health_status.timestamp,
            "service": "k8s-network-debugger"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Readiness check failed", error=str(e))
        raise HTTPException(status_code=503, detail="Service not ready")

@router.get("/health/detailed")
async def detailed_health_check() -> Dict[str, Any]:
    """
    Detailed health check for debugging
    """
    try:
        health_status = await health_checker.run_checks()
        
        return {
            "overall_status": health_status.status,
            "checks": health_status.checks,
            "timestamp": health_status.timestamp,
            "service": "k8s-network-debugger",
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error("Detailed health check failed", error=str(e))
        return {
            "overall_status": "unhealthy",
            "error": str(e),
            "timestamp": time.time(),
            "service": "k8s-network-debugger"
        }
