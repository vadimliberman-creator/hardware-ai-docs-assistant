from unittest.mock import AsyncMock, MagicMock, patch

from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": settings.app_version}


def test_metrics_endpoint():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "api_requests_total" in response.text


@patch("backend.routers.analyze.anthropic_client.messages.create", new_callable=AsyncMock)
def test_analyze_datasheet(mock_create):
    # Setup mock response from Claude
    mock_message = MagicMock()
    mock_message.content = [
        MagicMock(
            text='{"vcc_max": "5.5V", "operating_temp": "-40C to 85C", '
            '"package_type": "SOIC-8", "summary": "Mocked AI"}'
        )
    ]
    mock_create.return_value = mock_message

    payload = {
        "component_name": "NE555",
        "query": "What is the maximum supply voltage?",
    }
    response = client.post("/api/analyze", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["component"] == "NE555"
    assert "vcc_max" in data["insights"]
    assert data["insights"]["vcc_max"] == "5.5V"

    # Verify Claude was called with the configured model
    mock_create.assert_called_once()
    assert mock_create.call_args[1]["model"] == settings.anthropic_model


def test_analyze_datasheet_invalid_payload():
    payload = {"query": "Missing component name"}
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 422  # Pydantic validation error
