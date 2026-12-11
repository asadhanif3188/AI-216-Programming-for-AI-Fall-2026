import argparse
from pathlib import Path


def train_and_save(
    data_path: Path,
    artifact_dir: Path,
    reports_dir: Path,
    random_state: int = 42,
    test_size: float = 0.20,
) -> dict:
    """Validate data, compare a baseline, train, evaluate, and save artifacts."""
    # TODO:
    # 1. Load data with app.data.load_training_data.
    # 2. Separate FEATURE_COLUMNS and TARGET_COLUMN.
    # 3. Check that both target classes are present.
    # 4. Split before fitting any preprocessing.
    # 5. Fit a DummyClassifier baseline and build_pipeline() candidate.
    # 6. Compute metrics for both on the same held-out test partition.
    # 7. Save candidate to artifact_dir/model.joblib.
    # 8. Save manifest.json with versions, features, target, seed, test_size,
    #    dataset SHA-256, model version, and metrics.
    # 9. Save a readable evaluation JSON under reports_dir.
    # 10. Return the manifest dictionary.
    raise NotImplementedError("Implement the end-to-end training workflow.")


def main():
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        type=Path,
        default=project_root / "data" / "equipment_inspections.csv",
    )
    parser.add_argument(
        "--artifacts",
        type=Path,
        default=project_root / "artifacts",
    )
    parser.add_argument(
        "--reports",
        type=Path,
        default=project_root / "reports",
    )
    args = parser.parse_args()
    manifest = train_and_save(args.data, args.artifacts, args.reports)
    print(manifest)


if __name__ == "__main__":
    main()
