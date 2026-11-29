
import pytest
from fastapi.testclient import TestClient

from backend.api.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_single_prediction(client):
    payload = {
        "traffic_mbps": 450.0,
        "latency_ms": 25.0,
        "packet_loss_pct": 4.1,
        "cpu_utilization_pct": 35.0,
        "active_connections": 1100,
    }

    response = client.post(
        "/api/v1/predict",
        json=payload,
    )

    assert response.status_code == 200

    result = response.json()

    assert result["predicted_anomaly"] in [0, 1]
    assert result["status"] in ["Normal", "Anomaly detected"]


def test_batch_prediction(client):
    payload = {
        "records": [
            {
                "traffic_mbps": 450.0,
                "latency_ms": 25.0,
                "packet_loss_pct": 4.1,
                "cpu_utilization_pct": 35.0,
                "active_connections": 1100,
            },
            {
                "traffic_mbps": 200.0,
                "latency_ms": 20.0,
                "packet_loss_pct": 0.1,
                "cpu_utilization_pct": 30.0,
                "active_connections": 500,
            },
        ]
    }

    response = client.post(
        "/api/v1/predict/batch",
        json=payload,
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_records"] == 2
    assert result["total_anomalies"] + result["total_normal"] == 2
    assert len(result["predictions"]) == 2


def test_invalid_prediction(client):
    payload = {
        "traffic_mbps": 450.0,
        "latency_ms": 25.0,
        "packet_loss_pct": 150.0,
        "cpu_utilization_pct": 35.0,
        "active_connections": 1100,
    }

    response = client.post(
        "/api/v1/predict",
        json=payload,
    )

    assert response.status_code == 422


def test_empty_batch_rejected(client):
    response = client.post(
        "/api/v1/predict/batch",
        json={"records": []},
    )

    assert response.status_code == 422
