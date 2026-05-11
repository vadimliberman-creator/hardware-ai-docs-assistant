"""Datasheet analysis endpoint."""
import json
import time

from fastapi import APIRouter, HTTPException

from backend.config import settings
from backend.metrics import REQUEST_COUNT, REQUEST_TIME
from backend.models import AnalysisRequest, AnalysisResponse
from backend.services import anthropic_client, build_prompt

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_datasheet(req: AnalysisRequest):
    """Call Claude to extract structured insights about a hardware component."""
    start_time = time.time()
    try:
        response = await anthropic_client.messages.create(
            model=settings.anthropic_model,
            max_tokens=settings.anthropic_max_tokens,
            temperature=settings.anthropic_temperature,
            messages=[{"role": "user", "content": build_prompt(req.component_name, req.query)}],
        )

        raw_content = response.content[0].text
        clean_json = raw_content.replace("```json", "").replace("```", "").strip()
        insights = json.loads(clean_json)

        REQUEST_COUNT.labels("POST", "/api/analyze", 200).inc()
        return AnalysisResponse(
            status="success",
            component=req.component_name,
            insights=insights,
        )

    except json.JSONDecodeError:
        REQUEST_COUNT.labels("POST", "/api/analyze", 502).inc()
        raise HTTPException(status_code=502, detail="AI returned invalid JSON format")
    except Exception as exc:  # noqa: BLE001 — surface upstream errors as 500
        REQUEST_COUNT.labels("POST", "/api/analyze", 500).inc()
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        REQUEST_TIME.labels("POST", "/api/analyze").observe(time.time() - start_time)
