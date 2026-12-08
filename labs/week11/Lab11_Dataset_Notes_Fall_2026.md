# Lab 11 Dataset Notes — Equipment Inspections

**Course:** AI-216 — Programming for Artificial Intelligence  
**Semester:** Fall 2026  
**Dataset file:** `Lab11_equipment_inspections.csv`  
**Source:** Reuse of the synthetic equipment-inspection dataset supplied with Lab 10

## Purpose

This synthetic dataset is intended for practising classification evaluation, cross-validation, preprocessing pipelines, feature engineering, feature selection, and fair model comparison. It is not a real equipment-maintenance dataset and must not be used to make operational or safety decisions.

## Shape and target

- Rows: 240
- Columns: 8
- Target column: `needs_inspection`
- Class `0`: 159 rows
- Class `1`: 81 rows
- Positive class: `1` (inspection required)

## Columns

| Column               | Description                   | Role                        |
|----------------------|-------------------------------|-----------------------------|
| `record_id`          | Unique observation identifier | Exclude from model features |
| `site`               | Equipment site                | Categorical feature         |
| `machine_type`       | Equipment type                | Categorical feature         |
| `temperature_c`      | Temperature measurement       | Numeric feature             |
| `vibration_mm_s`     | Vibration measurement         | Numeric feature             |
| `runtime_hours`      | Recorded runtime              | Numeric feature             |
| `days_since_service` | Days since previous service   | Numeric feature             |
| `needs_inspection`   | Inspection label              | Target                      |

## Missing values

| Column               | Missing rows |
|----------------------|-------------:|
| `record_id`          |            0 |
| `site`               |            4 |
| `machine_type`       |            5 |
| `temperature_c`      |           12 |
| `vibration_mm_s`     |           10 |
| `runtime_hours`      |            0 |
| `days_since_service` |            8 |
| `needs_inspection`   |            0 |

## Important instructions

1.  Do not use `record_id` as a predictor.
2.  Do not include `needs_inspection` in the feature matrix `X`.
3.  Do not drop all incomplete rows by default. Practise imputing missing values inside the pipeline.
4.  Use stratified splitting for the supplied independent-observation exercise.
5.  The file does not include a reliable machine-group ID or timestamp. Discuss when GroupKFold or TimeSeriesSplit would be more appropriate in a real prediction scenario.
6.  The data is synthetic. Results are useful for learning the evaluation process only.
