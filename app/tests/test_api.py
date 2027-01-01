import json
import logging

from src.logging_config import JsonFormatter
from src.main import runtime_drill_state


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["service"] == "sentinelops"
    assert "uptime_seconds" in body
    assert "X-Request-ID" in res.headers


def test_ready_endpoint_success_and_drill_failure(client):
    res = client.get("/ready")
    assert res.status_code == 200
    assert res.json() == {"status": "ready", "database": "connected"}

    runtime_drill_state["fail_readiness"] = True
    failed = client.get("/ready")
    assert failed.status_code == 503
    runtime_drill_state["fail_readiness"] = False


def test_metrics_endpoint_exposes_prometheus_format(client):
    client.get("/health")
    res = client.get("/metrics")
    assert res.status_code == 200
    assert "sentinelops_http_requests_total" in res.text
    assert "sentinelops_http_request_duration_seconds" in res.text


def test_incident_crud_lifecycle(client):
    # Create
    create_res = client.post(
        "/api/v1/incidents",
        json={
            "title": "Checkout API 502 spike",
            "service": "checkout-api",
            "severity": "SEV1",
            "summary": "Elevated 502 errors from upstream payment gateway.",
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    incident_id = created["id"]
    assert created["status"] == "open"
    assert created["resolved_at"] is None

    # List with filter
    list_res = client.get("/api/v1/incidents", params={"severity": "SEV1"})
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) == 1
    assert items[0]["id"] == incident_id

    # Get by ID
    get_res = client.get(f"/api/v1/incidents/{incident_id}")
    assert get_res.status_code == 200
    assert get_res.json()["title"] == "Checkout API 502 spike"

    # Patch -> resolve
    patch_res = client.patch(
        f"/api/v1/incidents/{incident_id}",
        json={"status": "resolved", "summary": "Rolled back bad deploy."},
    )
    assert patch_res.status_code == 200
    patched = patch_res.json()
    assert patched["status"] == "resolved"
    assert patched["resolved_at"] is not None

    # Delete
    del_res = client.delete(f"/api/v1/incidents/{incident_id}")
    assert del_res.status_code == 204

    # Confirm 404 after delete
    missing = client.get(f"/api/v1/incidents/{incident_id}")
    assert missing.status_code == 404


def test_incident_validation_rejects_bad_severity(client):
    res = client.post(
        "/api/v1/incidents",
        json={"title": "Bad severity test", "service": "auth", "severity": "SEV99"},
    )
    assert res.status_code == 422


def test_chaos_endpoints_disabled_by_default(client):
    res = client.post("/api/v1/chaos/latency", params={"ms": 500})
    assert res.status_code == 403


def test_json_log_formatter():
    formatter = JsonFormatter(service="sentinelops", env="test")
    record = logging.LogRecord(
        name="sentinelops",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="test_event",
        args=(),
        exc_info=None,
    )
    record.request_id = "req-123"
    parsed = json.loads(formatter.format(record))
    assert parsed["service"] == "sentinelops"
    assert parsed["env"] == "test"
    assert parsed["message"] == "test_event"
    assert parsed["request_id"] == "req-123"
