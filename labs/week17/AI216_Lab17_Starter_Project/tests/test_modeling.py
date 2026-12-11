import numpy as np
from sklearn.model_selection import train_test_split

from app.data import FEATURE_COLUMNS, TARGET_COLUMN, load_training_data
from app.modeling import build_pipeline, compute_metrics


def test_pipeline_fits_and_predicts(data_path):
    frame = load_training_data(data_path)
    X = frame[FEATURE_COLUMNS]
    y = frame[TARGET_COLUMN].astype(int)
    X_train, X_test, y_train, _ = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)
    assert len(predictions) == len(X_test)
    assert probabilities.shape == (len(X_test), 2)


def test_compute_metrics_returns_expected_keys():
    metrics = compute_metrics(
        [0, 1, 1, 0],
        [0, 1, 0, 0],
        [0.10, 0.90, 0.40, 0.20],
    )
    assert set(metrics) == {"accuracy", "precision", "recall", "f1", "roc_auc"}
    assert 0 <= metrics["accuracy"] <= 1
    assert 0 <= metrics["roc_auc"] <= 1


def test_roc_auc_is_none_for_single_class():
    metrics = compute_metrics([1, 1], [1, 0], [0.8, 0.3])
    assert metrics["roc_auc"] is None
