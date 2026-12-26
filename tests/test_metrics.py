from fastapi.testclient import TestClient

from src.main import app


def test_metrics_endpoint_counts_requests_by_route_template():
    client = TestClient(app)
    assert client.get("/healthz").status_code == 200
    body = client.get("/metrics/").text
    assert "http_requests_total" in body
    assert 'route="/healthz"' in body
