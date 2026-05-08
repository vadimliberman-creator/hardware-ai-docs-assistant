import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from prometheus_client import make_asgi_app, Counter, Histogram

app = FastAPI(
    title="Hardware-AI Docs Assistant",
    description="Agentic API for hardware component datasheets analysis.",
    version="1.0.0"
)

# --- Observability: Prometheus Metrics ---
# This is a huge green flag for recruiters/engineering managers.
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

# Add prometheus asgi middleware to route /metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


# --- Data Models ---
class AnalysisRequest(BaseModel):
    component_name: str
    query: str
    # In a real scenario, this might be a file upload (UploadFile)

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
    Mock endpoint for datasheet analysis.
    In production, this would call Claude/LangChain with the uploaded PDF.
    """
    start_time = time.time()
    
    try:
        # Simulate AI processing time
        # time.sleep(0.5) 
        
        # Mocked AI Response
        mock_insights = {
            "vcc_max": "5.5V",
            "operating_temp": "-40C to 85C",
            "package_type": "SOIC-8",
            "summary": f"The {req.component_name} is a standard component. The query '{req.query}' indicates a need for voltage validation."
        }
        
        response = AnalysisResponse(
            status="success",
            component=req.component_name,
            insights=mock_insights
        )
        
        REQUEST_COUNT.labels("POST", "/api/analyze", 200).inc()
        return response
        
    except Exception as e:
        REQUEST_COUNT.labels("POST", "/api/analyze", 500).inc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        REQUEST_TIME.labels("POST", "/api/analyze").observe(time.time() - start_time)
