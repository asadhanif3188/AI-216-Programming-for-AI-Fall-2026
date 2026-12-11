# Lab 13 Dataset Notes

## Files

- `equipment_inspections.csv` — labeled synthetic data for training and evaluation.
- `new_equipment_readings.csv` — unlabeled records for optional inference and batch-prediction practice.

## Labeled dataset profile

The training file is carried forward from the Week 10–12 equipment-inspection exercises.

- 240 observations
- 8 columns
- Target: `needs_inspection` (`0` or `1`)
- Target distribution: 159 records labeled `0`, 81 records labeled `1`
- No missing target values
- No duplicate `record_id` values

### Columns

| Column | Meaning | Model input? |
|---|---|---:|
| `record_id` | Observation identifier | No |
| `site` | Site/location category | Yes |
| `machine_type` | Equipment category | Yes |
| `temperature_c` | Temperature in Celsius | Yes |
| `vibration_mm_s` | Vibration measurement | Yes |
| `runtime_hours` | Accumulated runtime in hours | Yes |
| `days_since_service` | Days since previous service | Yes |
| `needs_inspection` | Training target | No |

### Missing values

| Column | Missing values |
|---|---:|
| `site` | 4 |
| `machine_type` | 5 |
| `temperature_c` | 12 |
| `vibration_mm_s` | 10 |
| `days_since_service` | 8 |

Categorical values in the labeled dataset:

- `site`: `north`, `south`, `workshop`
- `machine_type`: `compressor`, `fan`, `pump`

The inference CSV contains six unlabeled observations and includes unseen category values such as `remote` and `chiller`, as well as missing feature values. These records are useful for optional batch-inference experimentation. They are not used to train or evaluate the model.

## Required feature contract

The API request contains exactly these six features:

1. `site`
2. `machine_type`
3. `temperature_c`
4. `vibration_mm_s`
5. `runtime_hours`
6. `days_since_service`

Do not send `record_id` or `needs_inspection` as prediction inputs.

## Teaching-data limitation

These files contain synthetic teaching data. They are provided to practice data processing, model training, serialization, and API engineering. They are not real equipment-maintenance records, do not validate a real maintenance model, and must not be used for operational or safety decisions.
