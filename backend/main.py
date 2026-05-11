"""FastAPI application entrypoint.

Composed of small modules:
- `config`   — env-driven settings
- `metrics`  — Prometheus counters + /metrics ASGI app
- `models`   — Pydantic request/response schemas
- `routers`  — endpoint groups (health, analyze)
- `services` — Anthropic client wrapper

Run locally:
    uvicorn backend.main:app --reload --port 8000
"""
from fastapi import FastAPI

from backend.config import settings
from backend.metrics import metrics_app
from backend.routers import analyze, health

app = FastAPI(
    title="Hardware-AI Docs Assistant",
    description="Agentic API for hardware component datasheets analysis.",
    version=settings.app_version,
)

app.include_router(health.router)
app.include_router(analyze.router)
app.mount("/metrics", metrics_app)
