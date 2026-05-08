import os
import json
import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from prometheus_client import make_asgi_app, Counter, Histogram
from anthropic import AsyncAnthropic
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Hardware-AI Docs Assistant",
    description="Agentic API for hardware component datasheets analysis.",
    version="1.0.0"
)

# Initialize Anthropic Client
anthropic_client = AsyncAnthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", "dummy_key_for_ci"))

# --- Observability: Prometheus Metrics ---
REQUEST_COUNT = Counter(
    "api_requests_total", 
    "Total number of API requests", 
    ["method", "endpoint", "http_status"]
)
REQUEST_TIME = Histogram(
    "api_request_duration_seconds", 
    "Time spent processing a request",
    ["method", "endpoint"]
)

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


# --- Data Models ---
class AnalysisRequest(BaseModel):
    component_name: str
    query: str

class AnalysisResponse(BaseModel):
    status: str
    component: str
    insights: dict


# --- Routes ---
@app.get("/health")
async def health_check():
    """Basic health check endpoint."""
    REQUEST_COUNT.labels("GET", "/health", 200).inc()
    return {"status": "ok", "version": "1.0.0"}


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_datasheet(req: AnalysisRequest):
    """
    Agentic endpoint that calls Claude Opus 4.7 to analyze hardware components.
    """
    start_time = time.time()
    
    try:
        prompt = f"""You are a senior hardware engineering AI. 
Analyze the following component and user query. 
Return ONLY a raw JSON object with no markdown fences, structured exactly like this:
{{
  "vcc_max": "voltage string or N/A",
  "operating_temp": "temp string or N/A",
  "package_type": "package string or N/A",
  "summary": "1 sentence summary addressing the query"
}}

Component: {req.component_name}
Query: {req.query}
"""
        response = await anthropic_client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1000,
            temperature=0.1,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Parse Claude's response safely
        raw_content = response.content[0].text
        clean_json = raw_content.replace('```json', '').replace('```', '').strip()
        insights = json.loads(clean_json)
        
        res = AnalysisResponse(
            status="success",
            component=req.component_name,
            insights=insights
        )
        
        REQUEST_COUNT.labels("POST", "/api/analyze", 200).inc()
        return res
        
    except json.JSONDecodeError as e:
        REQUEST_COUNT.labels("POST", "/api/analyze", 502).inc()
        raise HTTPException(status_code=502, detail="AI returned invalid JSON format")
    except Exception as e:
        REQUEST_COUNT.labels("POST", "/api/analyze", 500).inc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        REQUEST_TIME.labels("POST", "/api/analyze").observe(time.time() - start_time)

