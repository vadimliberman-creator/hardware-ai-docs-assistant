import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}

def test_metrics_endpoint():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "api_requests_total" in response.text

def test_analyze_datasheet():
    payload = {
        "component_name": "NE555",
        "query": "What is the maximum supply voltage?"
    }
    response = client.post("/api/analyze", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["component"] == "NE555"
    assert "vcc_max" in data["insights"]
    assert data["insights"]["vcc_max"] == "5.5V"

def test_analyze_datasheet_invalid_payload():
    payload = {
        "query": "Missing component name"
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422 # Unprocessable Entity (Pydantic validation error)
