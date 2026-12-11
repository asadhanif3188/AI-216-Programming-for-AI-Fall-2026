from app.service import InspectionService


def test_service_returns_version_and_human_review_notice(fake_pipeline, valid_request):
    service = InspectionService(fake_pipeline, "test-model")
    result = service.predict(valid_request)

    assert result["prediction"] == 1
    assert result["estimated_probability"] == 0.75
    assert result["model_version"] == "test-model"
    assert result["review_required"] is True
    assert result["notice"]
