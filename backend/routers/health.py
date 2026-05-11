"""Liveness / readiness endpoints."""
from fastapi import APIRouter

from backend.config import settings
from backend.metrics import REQUEST_COUNT

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check endpoint."""
    REQUEST_COUNT.labels("GET", "/health", 200).inc()
    return {"status": "ok", "version": settings.app_version}
