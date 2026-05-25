from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_ready_endpoint() -> None:
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_orders_endpoint_returns_orders() -> None:
    response = client.get("/orders")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["orders"]) == 3
    assert payload["orders"][0]["id"] == "ord-1001"


def test_metrics_endpoint_exposes_prometheus_metrics() -> None:
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "orders_api_requests_total" in response.text
