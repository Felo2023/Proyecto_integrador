"""
Main FastAPI application entry point
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.utils.config import get_settings
from src.utils.logging import setup_logging

# Setup logging
logger = setup_logging()

# Get settings
settings = get_settings()


# Lifespan context
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    # Startup
    logger.info(f"Starting {settings.app_name} in {settings.environment} mode")
    logger.info(f"Debug mode: {settings.debug}")

    yield

    # Shutdown
    logger.info("Shutting down application")


# Create FastAPI app
app = FastAPI(
    title="ChatBot MLOps API",
    description="Production-ready hybrid LLM+RAG chatbot API",
    version="0.1.0",
    lifespan=lifespan,
    debug=settings.debug,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "environment": settings.environment,
        "version": "0.1.0",
    }


# Ready check endpoint
@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint."""
    try:
        # Add actual readiness checks here (DB, Redis, etc)
        return {
            "status": "ready",
            "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail="Service not ready")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "ChatBot MLOps API",
        "version": "0.1.0",
        "docs_url": "/docs",
        "health_url": "/health",
        "ready_url": "/ready",
    }


# API v1 routes
@app.get("/api/v1/info")
async def api_info():
    """Get API information."""
    return {
        "name": "ChatBot MLOps API",
        "version": "0.1.0",
        "endpoints": {
            "chat": "/api/v1/chat",
            "documents": "/api/v1/documents",
            "health": "/health",
        },
    }


# Error handling
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.debug else "An error occurred",
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
    )
