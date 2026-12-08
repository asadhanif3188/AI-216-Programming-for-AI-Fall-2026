"""AI-216 Lab 11 — Model Evaluation & Validation.

Complete the TODO sections in order. Keep the workflow reproducible and
preserve the final test set until the model-selection process is complete.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    make_scorer,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


RANDOM_STATE = 42
TARGET = "needs_inspection"
ID_COLUMN = "record_id"
DATA_PATH = Path(__file__).parent / "data" / "Lab11_equipment_inspections.csv"


def load_and_audit_data():
    """Load the CSV and complete the Task 1 data audit."""
    # TODO: Load DATA_PATH into a DataFrame.
    # TODO: Print shape, head, dtypes, missing values, and target counts.
    # TODO: Create X without TARGET and ID_COLUMN; create y from TARGET.
    raise NotImplementedError("Complete Task 1")


def build_preprocessor(X_train):
    """Create numeric and categorical preprocessing pipelines."""
    # TODO: Identify numeric and categorical feature names from X_train.
    # TODO: Numeric: median imputation followed by StandardScaler.
    # TODO: Categorical: most-frequent imputation followed by OneHotEncoder.
    # TODO: Combine them with ColumnTransformer and return the preprocessor.
    raise NotImplementedError("Complete Task 4")


def build_candidate_models(preprocessor):
    """Return a dictionary of baseline and candidate Pipeline objects."""
    # TODO: Add DummyClassifier(strategy="most_frequent").
    # TODO: Add LogisticRegression(max_iter=1000).
    # TODO: Add DecisionTreeClassifier(max_depth=3, random_state=42).
    # TODO: Add RandomForestClassifier with the settings in the handout.
    # TODO: Put the preprocessor and each estimator in a Pipeline.
    raise NotImplementedError("Complete Tasks 3 and 5")


def compare_with_cross_validation(candidate_models, X_train, y_train):
    """Evaluate every candidate using the same StratifiedKFold splits."""
    # TODO: Configure StratifiedKFold(n_splits=5, shuffle=True, random_state=42).
    # TODO: Define recall, precision, f1, balanced_accuracy, and roc_auc scoring.
    # TODO: Use cross_validate(..., return_train_score=True) for each candidate.
    # TODO: Summarize mean and standard deviation for each validation metric.
    raise NotImplementedError("Complete Task 5")


def main():
    # Task 1 — load and audit.
    X, y = load_and_audit_data()

    # Task 4 — split once. Do not use X_test or y_test before Task 8.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    # TODO: Build preprocessing and candidate models.
    # TODO: Run cross-validation and record the comparison.
    # TODO: Add the feature-engineering and feature-selection experiments.
    # TODO: Select a workflow using CV evidence.
    # TODO: Fit the selected workflow on X_train, y_train.
    # TODO: Evaluate X_test, y_test once and report the required metrics.


if __name__ == "__main__":
    main()
