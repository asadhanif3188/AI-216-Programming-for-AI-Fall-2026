import pytest
from pydantic import ValidationError

from app.schemas import InspectionRequest, PredictionResponse


def test_request_schema_accepts_valid_payload(valid_request):
    request = InspectionRequest.model_validate(valid_request)
    assert request.site == "north"
    assert request.machine_type == "pump"


def test_request_schema_rejects_negative_nonnegative_measurement(valid_request):
    payload = dict(valid_request)
    payload["runtime_hours"] = -1
    with pytest.raises(ValidationError):
        InspectionRequest.model_validate(payload)


def test_request_schema_rejects_unknown_fields(valid_request):
    payload = dict(valid_request)
    payload["unexpected"] = "value"
    with pytest.raises(ValidationError):
        InspectionRequest.model_validate(payload)


def test_response_schema_validates_prediction_contract():
    response = PredictionResponse.model_validate({
        "prediction": 1,
        "estimated_probability": 0.75,
        "model_version": "test-model",
        "review_required": True,
        "notice": "Human review is required.",
    })
    assert response.prediction == 1
