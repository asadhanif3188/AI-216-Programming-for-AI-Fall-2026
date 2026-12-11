import pandas as pd


class InspectionService:
    def __init__(self, pipeline, model_version: str):
        self.pipeline = pipeline
        self.model_version = model_version

    def predict(self, request: dict) -> dict:
        """Convert one validated request to a model row and return a response."""
        # TODO:
        # - Build a one-row DataFrame with exactly FEATURE_COLUMNS.
        # - Call pipeline.predict and pipeline.predict_proba.
        # - Locate the probability for class 1 using pipeline.classes_.
        # - Return prediction, estimated_probability, model_version,
        #   review_required=True, and a clear teaching/human-review notice.
        raise NotImplementedError("Implement the prediction service.")
