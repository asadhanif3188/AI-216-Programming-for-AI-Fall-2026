from pathlib import Path

import numpy as np
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "equipment_inspections.csv"


class FakePipeline:
    classes_ = np.array([0, 1])

    def predict(self, frame):
        return np.array([1] * len(frame))

    def predict_proba(self, frame):
        return np.tile(np.array([[0.25, 0.75]]), (len(frame), 1))


@pytest.fixture
def data_path():
    return DATA_PATH


@pytest.fixture
def fake_pipeline():
    return FakePipeline()


@pytest.fixture
def valid_request():
    return {
        "site": "north",
        "machine_type": "pump",
        "temperature_c": 65.0,
        "vibration_mm_s": 2.5,
        "runtime_hours": 900.0,
        "days_since_service": 35,
    }
