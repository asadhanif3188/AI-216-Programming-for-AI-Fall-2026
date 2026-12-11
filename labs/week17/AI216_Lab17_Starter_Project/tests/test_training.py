import json

from scripts.train import train_and_save


def test_training_creates_model_manifest_and_evaluation_report(
    tmp_path, data_path
):
    artifacts = tmp_path / "artifacts"
    reports = tmp_path / "reports"
    manifest = train_and_save(data_path, artifacts, reports)

    assert (artifacts / "model.joblib").is_file()
    assert (artifacts / "manifest.json").is_file()
    assert (reports / "evaluation_report.json").is_file()
    stored = json.loads((artifacts / "manifest.json").read_text())
    assert stored["model_version"] == manifest["model_version"]
    assert "candidate" in stored["metrics"]
    assert "baseline" in stored["metrics"]
