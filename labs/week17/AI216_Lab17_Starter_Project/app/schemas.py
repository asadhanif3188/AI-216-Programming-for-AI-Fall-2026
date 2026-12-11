from pydantic import BaseModel, ConfigDict, Field


class InspectionRequest(BaseModel):
    """Request contract; keep this aligned with FEATURE_COLUMNS."""
    model_config = ConfigDict(extra="forbid")

    # TODO: add the six feature fields.
    # site and machine_type: non-empty strings with sensible maximum lengths.
    # vibration_mm_s, runtime_hours, days_since_service: non-negative.
    # temperature_c: numeric.
    pass


class PredictionResponse(BaseModel):
    """Stable response contract for a prediction."""
    # TODO: add:
    # prediction: integer constrained to 0 or 1
    # estimated_probability: float in [0, 1]
    # model_version: string
    # review_required: bool
    # notice: string
    pass
