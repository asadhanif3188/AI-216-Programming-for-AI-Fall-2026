import json
import os
from pathlib import Path

import joblib

from app.api import create_app
from app.data import FEATURE_COLUMNS
from app.service import InspectionService


def load_service():
    """Load a trusted local artifact and its manifest."""
    project_root = Path(__file__).resolve().parents[1]
    model_path = Path(
        os.getenv("MODEL_PATH", str(project_root / "artifacts" / "model.joblib"))
    )
    manifest_path = model_path.with_name("manifest.json")

    # TODO:
    # - Return None if model or manifest is absent.
    # - Read and validate the manifest.
    # - Confirm the feature contract matches FEATURE_COLUMNS.
    # - Load only a trusted artifact; never accept a user-uploaded joblib file.
    # - Return InspectionService(pipeline, model_version).
    raise NotImplementedError("Implement trusted artifact loading.")


app = create_app(load_service())
