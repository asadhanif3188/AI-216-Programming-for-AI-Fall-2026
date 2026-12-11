from pathlib import Path

import pandas as pd

FEATURE_COLUMNS = [
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
NUMERIC_COLUMNS = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
CATEGORICAL_COLUMNS = ["site", "machine_type"]
TARGET_COLUMN = "needs_inspection"
REQUIRED_COLUMNS = {"record_id", *FEATURE_COLUMNS, TARGET_COLUMN}


def load_training_data(path: str | Path) -> pd.DataFrame:
    """Load and validate the training dataset against the project data contract."""
    # TODO:
    # 1. Read the CSV.
    # 2. Reject an empty frame and missing required columns.
    # 3. Validate record_id presence and uniqueness.
    # 4. Reject missing target values; preserve missing feature values.
    # 5. Validate present numeric values and binary target labels.
    # 6. Record missing-feature counts for the data-quality report.
    # 7. Return the validated frame. Imputation belongs inside the training Pipeline.
    raise NotImplementedError("Implement the data contract checks.")
