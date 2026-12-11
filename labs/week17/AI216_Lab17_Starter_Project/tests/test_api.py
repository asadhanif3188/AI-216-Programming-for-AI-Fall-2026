from fastapi.testclient import TestClient

from app.api import create_app
from app.service import InspectionService


def build_client(fake_pipeline):
    service = InspectionService(fake_pipeline, "test-model")
    return TestClient(create_app(service))


def test_health_and_ready_endpoints(fake_pipeline):
    client = build_client(fake_pipeline)
    assert client.get("/health").status_code == 200
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["model_version"] == "test-model"


def test_valid_prediction_request(fake_pipeline, valid_request):
    response = build_client(fake_pipeline).post("/predict", json=valid_request)
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] == 1
    assert body["model_version"] == "test-model"
    assert body["review_required"] is True


def test_missing_and_unexpected_fields_are_rejected(fake_pipeline, valid_request):
    client = build_client(fake_pipeline)

    missing = dict(valid_request)
    missing.pop("machine_type")
    assert client.post("/predict", json=missing).status_code == 422

    unexpected = dict(valid_request)
    unexpected["extra_field"] = "not allowed"
    assert client.post("/predict", json=unexpected).status_code == 422


def test_invalid_negative_measurement_is_rejected(fake_pipeline, valid_request):
    payload = dict(valid_request)
    payload["vibration_mm_s"] = -1
    assert build_client(fake_pipeline).post("/predict", json=payload).status_code == 422


def test_api_reports_unavailable_service():
    client = TestClient(create_app(service=None))
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 503
    assert client.post("/predict", json={
        "site": "north",
        "machine_type": "pump",
        "temperature_c": 65.0,
        "vibration_mm_s": 2.5,
        "runtime_hours": 900.0,
        "days_since_service": 35,
    }).status_code == 503
