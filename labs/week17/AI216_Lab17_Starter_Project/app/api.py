import logging

from fastapi import FastAPI, HTTPException

from app.schemas import InspectionRequest, PredictionResponse

logger = logging.getLogger(__name__)


def create_app(service=None) -> FastAPI:
    """Create the API with an injected prediction service."""
    app = FastAPI(title="AI-216 Equipment Inspection Decision-Support API")
    app.state.service = service

    @app.get("/health")
    def health():
        # TODO: report process liveness without claiming model readiness.
        raise NotImplementedError

    @app.get("/ready")
    def ready():
        # TODO: return 503 if no service is available; otherwise include version.
        raise NotImplementedError

    @app.post("/predict", response_model=PredictionResponse)
    def predict(request: InspectionRequest):
        # TODO:
        # - Return 503 if service is unavailable.
        # - Call the service using the validated request data.
        # - Log internal failures and return a generic 503 response.
        raise NotImplementedError

    return app
