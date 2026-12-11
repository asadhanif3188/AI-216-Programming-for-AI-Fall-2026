import pandas as pd
import pytest

from app.data import FEATURE_COLUMNS, TARGET_COLUMN, load_training_data


def test_loads_and_validates_supplied_dataset(data_path):
    frame = load_training_data(data_path)
    assert not frame.empty
    assert set(FEATURE_COLUMNS).issubset(frame.columns)
    assert set(frame[TARGET_COLUMN].unique()).issubset({0, 1})
    assert frame["record_id"].is_unique


def test_preserves_missing_feature_values_for_pipeline_imputation(data_path):
    frame = load_training_data(data_path)
    assert frame[FEATURE_COLUMNS].isna().any().any()


def test_rejects_missing_required_column(tmp_path, data_path):
    frame = pd.read_csv(data_path).drop(columns=["machine_type"])
    bad_path = tmp_path / "missing.csv"
    frame.to_csv(bad_path, index=False)
    with pytest.raises(ValueError):
        load_training_data(bad_path)


def test_rejects_duplicate_record_ids(tmp_path, data_path):
    frame = pd.read_csv(data_path)
    frame.loc[1, "record_id"] = frame.loc[0, "record_id"]
    bad_path = tmp_path / "duplicates.csv"
    frame.to_csv(bad_path, index=False)
    with pytest.raises(ValueError):
        load_training_data(bad_path)


def test_rejects_non_binary_target(tmp_path, data_path):
    frame = pd.read_csv(data_path)
    frame.loc[0, TARGET_COLUMN] = 7
    bad_path = tmp_path / "bad_target.csv"
    frame.to_csv(bad_path, index=False)
    with pytest.raises(ValueError):
        load_training_data(bad_path)


def test_rejects_missing_target(tmp_path, data_path):
    frame = pd.read_csv(data_path)
    frame.loc[0, TARGET_COLUMN] = None
    bad_path = tmp_path / "missing_target.csv"
    frame.to_csv(bad_path, index=False)
    with pytest.raises(ValueError):
        load_training_data(bad_path)
