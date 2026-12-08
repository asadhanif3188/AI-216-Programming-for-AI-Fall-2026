# Lab 10 — Dataset Notes

**Course:** AI-216 — Programming for Artificial Intelligence  
**Semester:** Fall 2026  
**Dataset:** Equipment inspection records  
**Data type:** Synthetic teaching data

---

## 1. Purpose

The dataset is designed for practising a complete introductory supervised machine-learning workflow with pandas and scikit-learn.

The classification task is to predict whether an equipment record is labelled as requiring inspection, based on machine operating measurements and categorical information.

The dataset is synthetic and intended only for education. It is not a source of real maintenance evidence and must not be used to make operational or safety decisions.

## 2. Files

Keep these files together:

```text
lab10/
├── Lab10_equipment_inspections.csv
└── Lab10_new_equipment_readings.csv
```

- `Lab10_equipment_inspections.csv` contains labelled historical examples for training and evaluation.
- `Lab10_new_equipment_readings.csv` contains six unlabelled records for practising inference.

## 3. Historical dataset summary

The labelled dataset contains **240 rows and 8 columns**.

| Property | Value |
|---|---:|
| Number of records | 240 |
| Number of columns | 8 |
| Target column | `needs_inspection` |
| Class `0` | 159 records |
| Class `1` | 81 records |
| Missing `site` values | 4 |
| Missing `machine_type` values | 5 |
| Missing `temperature_c` values | 12 |
| Missing `vibration_mm_s` values | 10 |
| Missing `days_since_service` values | 8 |

Target interpretation:

- `0`: the record is labelled as not needing inspection.
- `1`: the record is labelled as needing inspection.

The target distribution is not perfectly balanced. Students should inspect class counts and should not rely on accuracy alone when interpreting model performance.

## 4. Column descriptions

| Column | Meaning | Type | Role |
|---|---|---|---|
| `record_id` | Unique synthetic record identifier | Text | Identifier; exclude from model features |
| `site` | Site associated with the machine | Categorical | Feature |
| `machine_type` | Type of machine | Categorical | Feature |
| `temperature_c` | Recorded temperature in degrees Celsius | Numeric | Feature |
| `vibration_mm_s` | Recorded vibration measurement | Numeric | Feature |
| `runtime_hours` | Recorded machine runtime in hours | Numeric | Feature |
| `days_since_service` | Number of days since last service | Numeric | Feature |
| `needs_inspection` | Historical binary inspection label | Integer / binary | Target |

### Categorical values in the labelled dataset

- `site`: `north`, `south`, `workshop`
- `machine_type`: `compressor`, `fan`, `pump`

Some categorical entries are missing. Students should handle them through a preprocessing step rather than silently discarding rows.

## 5. Missing values

Missing values are deliberately included so that students can practise imputation.

Recommended introductory approach:

- Numeric columns: use `SimpleImputer(strategy="median")`.
- Categorical columns: use `SimpleImputer(strategy="most_frequent")`.

Fit imputers only on the training data. The safest approach in this lab is to place imputation, scaling, encoding, and the estimator inside a scikit-learn `Pipeline` / `ColumnTransformer` workflow.

Do not fill missing values using statistics calculated from the complete dataset before the train/test split.

## 6. New inference records

`Lab10_new_equipment_readings.csv` contains six rows and does **not** contain `needs_inspection`.

The file intentionally includes:

- missing values in some input fields;
- a `site` value (`remote`) not present in the labelled training dataset;
- a `machine_type` value (`chiller`) not present in the labelled training dataset.

This gives students an opportunity to test whether their preprocessing workflow can handle missing values and previously unseen categories. For one-hot encoding, use:

```python
OneHotEncoder(handle_unknown="ignore")
```

The new records have no ground-truth labels in this exercise. Students can generate predictions, but they cannot calculate accuracy, precision, recall, or other supervised evaluation metrics for these rows.

## 7. Recommended feature and target separation

```python
X = df.drop(columns=["needs_inspection", "record_id"])
y = df["needs_inspection"]
```

Do not include:

- `needs_inspection` in `X`, because it is the value being predicted;
- `record_id` in `X`, because it is an identifier rather than an equipment measurement.

## 8. Reproducibility

For the lab, use a fixed random seed in the train/test split, for example:

```python
train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)
```

The seed makes the split reproducible. Stratification helps preserve the class proportions in the training and test subsets.

## 9. Responsible interpretation

This dataset is synthetic. Its patterns may be simpler and cleaner than patterns found in actual industrial equipment data. A model's score on this dataset does not establish:

- real-world predictive performance;
- reliability across different machines, sites, or operating conditions;
- suitability for safety-critical maintenance decisions;
- that a predicted inspection label is a confirmed diagnosis.

In real applications, model performance would require appropriately collected and validated data, domain-expert review, monitoring, and a safe human decision process.

---

**End of dataset notes**
