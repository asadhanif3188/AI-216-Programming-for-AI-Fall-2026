# Dataset

See `../DATASET_NOTES.md` for the full schema and limitations.

`equipment_inspections.csv` is a synthetic teaching dataset. It includes
missing feature values intentionally. Preserve feature missingness
through validation and handle it inside the training preprocessing
pipeline. Do not use `record_id` as a predictive feature.
