# Lab 12 Dataset Notes — Equipment Inspections

## Purpose

This dataset is reused from the AI-216 Week 10/11 equipment-inspection workflow so
students can focus on software engineering rather than learning a new dataset.

## Dataset profile

- Rows: 240
- Columns: 8
- Target: `needs_inspection`
- Target distribution: {0: 159, 1: 81}
- Duplicate `record_id` values: 0

## Columns

| Column | Role | Type |
|---|---|---|
| `record_id` | Identifier; exclude from model features | String |
| `site` | Feature | Categorical |
| `machine_type` | Feature | Categorical |
| `temperature_c` | Feature | Numeric |
| `vibration_mm_s` | Feature | Numeric |
| `runtime_hours` | Feature | Numeric |
| `days_since_service` | Feature | Numeric |
| `needs_inspection` | Target | Binary integer |

## Missing values

- `site`: 4
- `machine_type`: 5
- `temperature_c`: 12
- `vibration_mm_s`: 10
- `days_since_service`: 8

Categorical values present in the labeled dataset:
- `site`: north, south, workshop
- `machine_type`: compressor, fan, pump

## Important handling notes

- `record_id` is an identifier, not a predictive feature.
- `needs_inspection` is the label and must not be included in `X`.
- The target column has no missing values.
- Feature missingness is intentional. Use preprocessing inside the scikit-learn
  pipeline so imputers and encoders are fitted only on training data.
- The data is synthetic teaching data, not real maintenance evidence. Do not use
  model predictions for actual maintenance, safety, or operational decisions.
