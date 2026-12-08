# Lab 10 — Machine Learning Workflows

**Course:** AI-216 — Programming for Artificial Intelligence  
**Semester:** Fall 2026  
**Topic:** Building a supervised machine-learning workflow with scikit-learn  
**Dataset:** Equipment inspection records

---

## 1. Lab overview

In this lab, you will move from preparing data to training and using a machine-learning model. You will work with a small synthetic equipment-inspection dataset and build a classification workflow that predicts whether a machine should be flagged for inspection.

The emphasis is not on finding the most complicated algorithm. The emphasis is on following a correct, repeatable workflow:

1. understand the dataset and identify the target;
2. separate features from the target;
3. create training and test sets;
4. establish a simple baseline;
5. train and evaluate a model;
6. preprocess numeric and categorical features safely;
7. use the trained workflow to make predictions on new records.

You will use Python, pandas, and scikit-learn.

### Learning outcomes

By the end of this lab, you should be able to:

- describe a supervised classification problem in terms of features and a target;
- inspect a tabular dataset and identify missing values and class distribution;
- split data into training and test subsets while preserving class proportions;
- explain why a baseline model is useful;
- use the common scikit-learn estimator interface: `fit`, `predict`, and `score`;
- build preprocessing and model steps with `Pipeline` and `ColumnTransformer`;
- encode categorical variables and impute missing values;
- apply the same fitted preprocessing steps to new, unseen records;
- report model results without confusing training performance with test performance.

---

## 2. Scenario

A maintenance team records operating information about pumps, fans, and compressors. For each machine, the team records its site, machine type, temperature, vibration, runtime, and the number of days since its last service.

The dataset contains a historical label named `needs_inspection`:

- `1` means the record is labelled as needing inspection;
- `0` means the record is labelled as not needing inspection.

Your task is to train a binary classification model that predicts this label from the available machine information.

**Important:** This is a synthetic teaching dataset. It is not a real maintenance system, and a model prediction must not be treated as an actual safety or maintenance decision.

---

## 3. Files and environment

Keep the following files in the same project folder:

```text
lab10/
├── Lab10_Machine_Learning_Workflows_Fall_2026.md
├── Lab10_Dataset_Notes.md
├── Lab10_equipment_inspections.csv
└── Lab10_new_equipment_readings.csv
```

Create and activate a virtual environment if you have not already done so.

### Install the required packages

```bash
python -m pip install pandas scikit-learn
```

If you are using Jupyter Notebook, install the packages in the same Python environment used by the notebook.

### Import the libraries

```python
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
```

You will import additional preprocessing and pipeline classes in later tasks.

---

## 4. Understand the dataset

Load the labelled dataset:

```python
df = pd.read_csv("Lab10_equipment_inspections.csv")

print(df.head())
print(df.shape)
print(df.info())
print(df.isna().sum())
print(df["needs_inspection"].value_counts())
```

Answer these questions in your notebook or report:

1. How many rows and columns are present?
2. Which column represents the target?
3. Which columns are numeric and which are categorical?
4. Which columns contain missing values?
5. How many records belong to each target class?
6. Why should `record_id` normally be excluded from the model features?

Do not begin model training until you can explain what each column represents.

---

## 5. Tasks

### Task 1 — Define the features and target

Separate the input features (`X`) from the target (`y`).

The target is `needs_inspection`. The identifier `record_id` is not a meaningful machine measurement, so exclude it from the feature matrix.

```python
X = df.drop(columns=["needs_inspection", "record_id"])
y = df["needs_inspection"]

print("Feature shape:", X.shape)
print("Target shape:", y.shape)
print("Features:", X.columns.tolist())
```

**Questions**

- Why must the target column not be included in `X`?
- Why is an identifier usually not a useful predictive feature?
- What would happen if the model were allowed to use the target as one of its inputs?

### Task 2 — Create training and test sets

A model should be evaluated on records that were not used to fit it. Split the labelled dataset into a training set and a test set.

Use an 80/20 split, a fixed random seed, and stratification.

```python
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training features:", X_train.shape)
print("Test features:", X_test.shape)

print("\nTraining target distribution:")
print(y_train.value_counts(normalize=True))

print("\nTest target distribution:")
print(y_test.value_counts(normalize=True))
```

**Questions**

- What is the purpose of the training set?
- What is the purpose of the test set?
- Why is `stratify=y` useful for a classification problem?
- Why should the test set not be used repeatedly to tune the model?

### Task 3 — Establish a baseline model

Before trying a more sophisticated model, build a simple baseline. A baseline helps you determine whether a trained model is doing better than a very simple strategy.

```python
baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

baseline_predictions = baseline.predict(X_test)

print("Baseline accuracy:",
      accuracy_score(y_test, baseline_predictions))

print("Baseline confusion matrix:")
print(confusion_matrix(y_test, baseline_predictions))
```

**Questions**

- What class does the `most_frequent` strategy predict?
- Why can accuracy be misleading when classes are imbalanced?
- Why should a machine-learning model be compared with a baseline?

### Task 4 — Train a first classifier

Try a logistic regression classifier. At this stage, use only the numeric columns and handle missing numeric values with a simple median imputation step.

```python
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

numeric_features = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service"
]

numeric_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000))
])

numeric_pipeline.fit(X_train[numeric_features], y_train)

numeric_predictions = numeric_pipeline.predict(X_test[numeric_features])

print("Accuracy:",
      accuracy_score(y_test, numeric_predictions))

print("Confusion matrix:")
print(confusion_matrix(y_test, numeric_predictions))

print("Classification report:")
print(classification_report(y_test, numeric_predictions, zero_division=0))
```

**Questions**

- Why do we impute missing values?
- Why is scaling commonly used with logistic regression?
- What do precision and recall tell you?
- Which type of prediction error could be more serious in this maintenance scenario: a false positive or a false negative? Explain your reasoning.

### Task 5 — Preprocess numeric and categorical columns

The dataset also contains categorical columns: `site` and `machine_type`. Most scikit-learn estimators require categorical text values to be converted into numeric representations.

Build a preprocessing workflow that:

- imputes missing numeric values using the median;
- scales numeric features;
- imputes missing categorical values using the most frequent value;
- one-hot encodes categorical values;
- combines the preprocessing steps with a classifier.

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder

numeric_features = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service"
]

categorical_features = [
    "site",
    "machine_type"
]

numeric_preprocessor = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_preprocessor = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(transformers=[
    ("numeric", numeric_preprocessor, numeric_features),
    ("categorical", categorical_preprocessor, categorical_features)
])

model_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(max_iter=1000))
])

model_pipeline.fit(X_train, y_train)

predictions = model_pipeline.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print(confusion_matrix(y_test, predictions))
print(classification_report(y_test, predictions, zero_division=0))
```

**Questions**

- What does `ColumnTransformer` do?
- Why do we use `handle_unknown="ignore"`?
- Why is it useful to place preprocessing and the estimator inside one `Pipeline`?
- Why is fitting an imputer or encoder on the full dataset before splitting a poor practice?

### Task 6 — Compare another estimator

Train a decision tree classifier using the same preprocessing workflow. Compare its test results with logistic regression.

```python
from sklearn.tree import DecisionTreeClassifier

tree_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", DecisionTreeClassifier(
        max_depth=4,
        random_state=42
    ))
])

tree_pipeline.fit(X_train, y_train)
tree_predictions = tree_pipeline.predict(X_test)

print("Decision tree accuracy:",
      accuracy_score(y_test, tree_predictions))

print("Decision tree confusion matrix:")
print(confusion_matrix(y_test, tree_predictions))

print("Decision tree report:")
print(classification_report(
    y_test,
    tree_predictions,
    zero_division=0
))
```

Create a small comparison table in your notebook:

| Model | Accuracy | Precision (class 1) | Recall (class 1) | F1-score (class 1) |
|---|---:|---:|---:|---:|
| Baseline | | | | |
| Logistic regression | | | | |
| Decision tree | | | | |

Use your own measured results. Do not copy values from another student's work.

**Questions**

- Which model performed better on the test set?
- Did the model with higher accuracy also have higher recall?
- Why should model selection consider the problem's costs and not just one metric?

### Task 7 — Predict on new equipment records

The file `Lab10_new_equipment_readings.csv` contains records without a `needs_inspection` label. These records represent new inputs for inference.

Load the file and use the fitted pipeline to generate predictions.

```python
new_data = pd.read_csv("Lab10_new_equipment_readings.csv")

print(new_data.head())
print(new_data.isna().sum())

# Keep the same feature columns used during training.
new_X = new_data.drop(columns=["record_id"])

new_predictions = model_pipeline.predict(new_X)

results = new_data[["record_id"]].copy()
results["predicted_needs_inspection"] = new_predictions

print(results)
```

**Questions**

- Why is there no accuracy score for this file?
- Why must the same fitted pipeline be used for training and inference?
- What could happen if the input columns or their meanings change?
- Why is `handle_unknown="ignore"` relevant when new records contain a category not seen during training?

**Important:** These are model-generated predictions, not verified maintenance decisions. Do not invent ground-truth labels for the new records.

### Task 8 — Save the model workflow

Save the fitted pipeline so that it can be loaded later without repeating the training process.

```python
import joblib

joblib.dump(model_pipeline, "equipment_inspection_pipeline.joblib")

loaded_pipeline = joblib.load("equipment_inspection_pipeline.joblib")

loaded_predictions = loaded_pipeline.predict(new_X)

print(loaded_predictions)
```

**Questions**

- What is the benefit of saving the complete pipeline instead of only the classifier?
- Why should the model file be used with compatible versions of its Python dependencies?
- What information should accompany a saved model so another developer can use it correctly?

---

## 6. Reflection questions

Answer briefly, using your own experiment as evidence.

1. What is the difference between a feature and a target?
2. Why do we separate training and test data?
3. What does stratified splitting preserve?
4. What is a baseline model, and why is it useful?
5. What is the difference between precision and recall?
6. Why can accuracy be a poor metric for an imbalanced dataset?
7. What problem does `SimpleImputer` solve?
8. Why do we scale numeric features for some algorithms?
9. What is one-hot encoding?
10. What is the purpose of `ColumnTransformer`?
11. How does a `Pipeline` help prevent preprocessing leakage?
12. Why should the test set not be used for repeated model selection?
13. What is the difference between model evaluation and inference?
14. Why should a saved model be accompanied by dependency and feature information?

---

## 7. Submission checklist

Submit the following according to your instructor's directions:

- [ ] Your completed Jupyter Notebook or Python script.
- [ ] Output showing dataset inspection, feature/target separation, and the split.
- [ ] Baseline and trained-model evaluation results.
- [ ] A comparison table for the models you trained.
- [ ] Predictions for the new equipment records.
- [ ] Short answers to the reflection questions.

Your notebook should run from top to bottom in a clean session. Include explanations for important decisions instead of submitting code without interpretation.

---

## 8. Important reminders

- Do not include `needs_inspection` in the feature matrix.
- Exclude `record_id` from model features.
- Do not fit preprocessing transformations on the full dataset before the train/test split.
- Do not use the test set as a repeated tuning set.
- Use the same feature definitions and fitted preprocessing steps at inference time.
- A high score on a small synthetic dataset does not prove that a model is safe or suitable for real equipment decisions.

---

## 9. Learning resources

- [scikit-learn: Getting Started](https://scikit-learn.org/stable/getting_started.html)
- [scikit-learn: Pipeline and composite estimators](https://scikit-learn.org/stable/modules/compose.html)
- [scikit-learn: Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html)
- [scikit-learn: Model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [pandas: Getting started](https://pandas.pydata.org/docs/getting_started/index.html)

---

**End of Lab 10**
