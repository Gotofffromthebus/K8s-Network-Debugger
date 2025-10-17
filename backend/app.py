"""
K8s Network Debugger - FastAPI Application

Main FastAPI application with all routes and middleware.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn

from backend.api import router as api_router
from backend.core.config import settings
from backend.core.logging import setup_logging

# Setup logging
setup_logging()

# Create FastAPI app
app = FastAPI(
    title="K8s Network Debugger",
    description="AI-Powered Kubernetes Network Diagnostics Tool",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# Serve static files (React build)
app.mount("/static", StaticFiles(directory="frontend/dist"), name="static")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the React frontend"""
    try:
        with open("frontend/dist/index.html", "r") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(
            content="<h1>K8s Network Debugger</h1><p>Frontend not built yet. Run 'npm run build'</p>"
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "k8s-network-debugger"}

@app.get("/api/v1/status")
async def status():
    """API status endpoint"""
    return {
        "status": "running",
        "version": "1.0.0",
        "features": [
            "network-analysis",
            "ai-diagnostics", 
            "visualization",
            "real-time-monitoring"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=8080,
        reload=True
    )
