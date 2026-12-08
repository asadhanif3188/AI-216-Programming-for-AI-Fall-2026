# AI-216: Programming for Artificial Intelligence

## Lab 11 — Model Evaluation & Validation

**Semester:** Fall 2026  
**Week:** 11  
**Topic:** Evaluation metrics, overfitting, data leakage, cross-validation, feature engineering, feature selection, and fair model comparison

------------------------------------------------------------------------

## 1. Objective

In Lab 10, you built a machine-learning workflow using scikit-learn. This lab moves one step further: you will evaluate whether a model is likely to generalize to unseen observations and compare candidate workflows using a fair, repeatable procedure.

By the end of this lab, you should be able to:

- Inspect a classification dataset and identify its target, features, class distribution, and missing values.
- Explain why a model’s training score is not a reliable estimate of future performance.
- Select and interpret classification metrics based on the cost of prediction errors.
- Explain how regression metrics such as MAE and RMSE differ from classification metrics.
- Establish a simple baseline before comparing more complex models.
- Build preprocessing and model steps inside scikit-learn pipelines.
- Use stratified cross-validation to compare candidate models on the same folds.
- Identify possible underfitting and overfitting by comparing training and validation scores.
- Test a feature-engineering idea and a feature-selection workflow without leaking validation information.
- Keep a final test set separate until model and feature decisions are complete.
- Document evaluation evidence, limitations, and the reason for selecting a model.

------------------------------------------------------------------------

## 2. Connection to Lab 10 and the Week 11 Lecture

Lab 10 introduced the process of preparing data, splitting it, preprocessing features, fitting estimators, and making predictions. A workflow that runs successfully is not automatically a good workflow. It may overfit, use an unsuitable metric, or accidentally learn information from data that should have remained unseen.

In this lab, you will use the same equipment-inspection dataset from Lab 10. Instead of focusing mainly on getting a model to run, you will focus on the evidence used to compare models.

The main workflow is:

``` text
Inspect the data and define the prediction task
                  ↓
Choose metrics that reflect the cost of mistakes
                  ↓
Create one final train/test split
                  ↓
Build preprocessing inside a Pipeline
                  ↓
Compare a baseline and candidate models
                  ↓
Use the same stratified CV folds for every candidate
                  ↓
Inspect fold variation and train/validation gaps
                  ↓
Evaluate feature engineering and feature selection
                  ↓
Select one workflow using validation evidence
                  ↓
Evaluate the selected workflow once on the untouched test set
```

**Important:** This lab is a continuation of Lab 10. The dataset is included again in this package so that the exercise is self-contained. If you already have the Lab 10 dataset, verify that its columns match the description in Section 4 before using it.

------------------------------------------------------------------------

## 3. Tools Required

You will need:

- Python 3.10 or later
- VS Code, PyCharm, Jupyter, or another Python environment
- pandas
- NumPy
- scikit-learn
- Git and your personal AI-216 GitHub repository

Install the required packages if they are not already available:

``` bash
python -m pip install pandas numpy scikit-learn
```

Verify your environment:

``` bash
python --version
python -c "import pandas, numpy, sklearn; print('pandas:', pandas.__version__); print('NumPy:', numpy.__version__); print('scikit-learn:', sklearn.__version__)"
```

The lab does not require an external API, GPU, or internet connection after the files have been downloaded.

------------------------------------------------------------------------

## 4. Dataset — Equipment Inspections

Use the supplied file:

``` text
Lab11_equipment_inspections.csv
```

The dataset contains 240 synthetic equipment-inspection observations. Each row represents one inspection record.

### 4.1 Columns

| Column               | Meaning                                       | Data type            | Use                                          |
|----------------------|-----------------------------------------------|----------------------|----------------------------------------------|
| `record_id`          | Unique observation identifier                 | Text                 | Identifier only; exclude from model features |
| `site`               | Site where the equipment is located           | Categorical          | Feature                                      |
| `machine_type`       | Type of equipment                             | Categorical          | Feature                                      |
| `temperature_c`      | Recorded temperature in Celsius               | Numeric              | Feature                                      |
| `vibration_mm_s`     | Recorded vibration measurement                | Numeric              | Feature                                      |
| `runtime_hours`      | Recorded equipment runtime                    | Numeric              | Feature                                      |
| `days_since_service` | Days since the previous service               | Numeric              | Feature                                      |
| `needs_inspection`   | Whether the record is labelled for inspection | Integer (`0` or `1`) | Target                                       |

Target definition:

- `0` = inspection is not required according to the supplied label.
- `1` = inspection is required according to the supplied label.

For this lab, treat class `1` as the **positive class**.

### 4.2 Dataset Facts to Verify

Your data audit should confirm the following:

| Check                               | Expected value |
|-------------------------------------|---------------:|
| Rows                                |            240 |
| Columns                             |              8 |
| Target count for class `0`          |            159 |
| Target count for class `1`          |             81 |
| Missing `site` values               |              4 |
| Missing `machine_type` values       |              5 |
| Missing `temperature_c` values      |             12 |
| Missing `vibration_mm_s` values     |             10 |
| Missing `runtime_hours` values      |              0 |
| Missing `days_since_service` values |              8 |
| Missing target values               |              0 |

The class distribution is not perfectly balanced. The dataset also contains missing feature values, so you must not simply assume every row is complete.

### 4.3 Important Dataset Limitations

- The dataset is synthetic and exists for teaching. It is not evidence that a real maintenance or safety system is accurate.
- `record_id` is an identifier, not a meaningful measurement. Do not use it as a predictive feature.
- The dataset does not contain a reliable machine-group identifier or a timestamp. For this exercise, use stratified random folds and explain why a group-based or time-based evaluation would be needed if the real prediction task involved unseen machines or future time periods.
- The supplied label is the target. Never include `needs_inspection` in `X`.

------------------------------------------------------------------------

## 5. Before You Start

Inside your personal coursework repository, create:

``` text
labs/week11/
├── data/
│   └── Lab11_equipment_inspections.csv
├── lab11_model_evaluation.py
└── README.md
```

Copy the supplied CSV into the `data/` folder. The package also includes `lab11_model_evaluation_starter.py`; copy it, rename the copy to `lab11_model_evaluation.py`, and complete the TODO sections. The Python script should load the CSV using a path relative to the script, not a hard-coded path that works only on your own computer.

Example:

``` python
from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "Lab11_equipment_inspections.csv"
data = pd.read_csv(DATA_PATH)
```

Run your program from the repository root:

``` bash
python labs/week11/lab11_model_evaluation.py
```

You may use a notebook while exploring, but your final workflow and important results must be reproducible from the submitted files.

> **README distinction:** This handout is the instructor’s lab document. The `labs/week11/README.md` file in your own repository is your lab report and evidence of completed work.

------------------------------------------------------------------------

## 6. General Coding and Evaluation Requirements

Follow these requirements throughout the lab:

1.  Use meaningful variable names and readable code.
2.  Use `random_state=42` where a random state is supported, so your experiment can be repeated.
3.  Use `stratify=y` in the initial train/test split.
4.  Exclude both `record_id` and `needs_inspection` from the feature matrix `X`.
5.  Do not fit an imputer, scaler, encoder, feature selector, or other data-dependent transformation on the full dataset before cross-validation.
6.  Put learned preprocessing steps inside a scikit-learn `Pipeline` and, where needed, a `ColumnTransformer`.
7.  Compare candidates using the same cross-validation splitter and the same folds.
8.  Do not repeatedly inspect the final test score while choosing features, models, or thresholds.
9.  Report more than one metric. A single score does not explain all prediction errors.
10. Do not submit code you cannot explain.

### Metric assumption for this exercise

Assume that missing an equipment record that genuinely needs inspection is more costly than scheduling an unnecessary inspection. Under this teaching assumption:

- **Recall for class `1`** is the primary selection metric because it measures how many actual inspection cases are identified.
- **Precision for class `1`** is an important secondary metric because it indicates how many inspection alerts are correct.
- F1, balanced accuracy, ROC-AUC, and the confusion matrix provide additional evidence.

This is an exercise assumption, not a real-world maintenance policy. In an actual system, the metric and decision threshold must be agreed with the people responsible for inspections, safety, and operational capacity.

------------------------------------------------------------------------

## 7. Task 1 — Audit the Dataset and Define the Prediction Problem

Create or complete:

``` text
lab11_model_evaluation.py
```

Load the CSV and perform a basic data audit.

Your program should:

1.  Print the dataset shape.
2.  Display the first five rows.
3.  Display column names and data types.
4.  Count missing values in each column.
5.  Count records in each target class.
6.  Display the target class proportions as percentages.
7.  Identify which columns are numeric features and which are categorical features.
8.  Separate the feature matrix `X` and target vector `y`.
9.  Exclude `record_id` and `needs_inspection` from `X`.

Use the following starting point and complete the remaining checks:

``` python
from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "Lab11_equipment_inspections.csv"
TARGET = "needs_inspection"
ID_COLUMN = "record_id"

# TODO: Load the CSV.
# TODO: Print shape, head, dtypes, and missing-value counts.
# TODO: Print target counts and percentages.
# TODO: Create X without TARGET and ID_COLUMN.
# TODO: Create y from TARGET.
```

### Questions to answer in your README

1.  Why is `record_id` excluded even though it is a column in the dataset?
2.  Which class is the positive class, and what does it mean?
3.  Why should you inspect the class distribution before selecting an evaluation metric?
4.  Why is dropping every row with a missing value not automatically the best solution?

**Expected audit checks:** Your output should match the row, column, class-count, and missing-value facts in Section 4. If it does not, check the file path and column names before continuing.

------------------------------------------------------------------------

## 8. Task 2 — Choose Metrics and Understand the Error Trade-off

Before comparing models, write down what a false positive and a false negative mean in this problem.

For the positive class `1`:

- **False positive:** the model predicts that an inspection is needed, but the supplied label is `0`.
- **False negative:** the model predicts that an inspection is not needed, but the supplied label is `1`.

For this lab’s stated assumption, a false negative is more costly because a record requiring inspection may be missed. Therefore, use recall as the primary model-selection metric and precision as a secondary metric.

### 8.1 Classification metric checklist

You will use these metrics later:

| Metric            | Question it answers                                                                      |
|-------------------|------------------------------------------------------------------------------------------|
| Precision         | Of the records predicted as class `1`, how many are actually class `1`?                  |
| Recall            | Of all actual class `1` records, how many did the model identify?                        |
| F1                | What is the harmonic balance between precision and recall?                               |
| Balanced accuracy | How well does the model perform across both classes, giving each class equal weight?     |
| ROC-AUC           | How well do model scores rank positive records above negative records across thresholds? |

Also produce a confusion matrix. It shows the actual counts of true negatives, false positives, false negatives, and true positives.

### 8.2 Short regression-metric exercise

The equipment-inspection dataset is a classification dataset. However, an AI engineer may also need to predict a numeric value, such as estimated repair duration. For this small exercise, use:

``` python
actual_hours = [4, 8, 10, 14, 18]
predicted_hours = [5, 7, 13, 10, 20]
```

Calculate:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R-squared (R²)

Use scikit-learn’s `mean_absolute_error`, `mean_squared_error`, and `r2_score`. Calculate RMSE by taking the square root of MSE with NumPy.

Answer in your README:

1.  What does an MAE of approximately `2.20` hours mean in this example?
2.  Why is RMSE more sensitive to a large prediction error than MAE?
3.  Why would accuracy, precision, and recall not be suitable metrics for predicting repair duration?

**Concepts:** positive class, false positives, false negatives, precision, recall, F1, balanced accuracy, ROC-AUC, MAE, RMSE, R²

------------------------------------------------------------------------

## 9. Task 3 — Create a Baseline Model

A baseline gives you a simple reference point. A more complex model should demonstrate useful improvement over a baseline rather than merely produce a score.

Use scikit-learn’s `DummyClassifier` with:

``` python
DummyClassifier(strategy="most_frequent")
```

Your baseline should be evaluated using the same cross-validation approach that you will use for the candidate models in Task 5. It should not be evaluated using a different split or a different metric.

Record:

- Mean cross-validation recall
- Mean cross-validation precision
- Mean cross-validation F1
- Mean cross-validation balanced accuracy
- Mean cross-validation ROC-AUC

Answer:

1.  What class does the most-frequent baseline predict?
2.  Why can a baseline have reasonable-looking accuracy while having zero recall for the positive class?
3.  What does it tell you if a candidate model does not improve on the baseline for the primary metric?

**Do not skip the baseline.** It provides context for interpreting the later model scores.

------------------------------------------------------------------------

## 10. Task 4 — Build Leakage-Safe Preprocessing Pipelines

The dataset contains both numeric and categorical features, and some feature values are missing. Build preprocessing steps that are fitted only on the training portion of each cross-validation fold.

### 10.1 Create a train/test split once

Use an 80/20 split:

``` python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)
```

Expected sizes:

| Partition  | Rows |
|------------|-----:|
| Training   |  192 |
| Final test |   48 |

The test set must now remain untouched until Task 8. Do not use it to select models, features, or thresholds.

### 10.2 Identify feature columns

Use the training feature table to identify numeric and categorical columns:

``` python
numeric_features = X_train.select_dtypes(include="number").columns.tolist()
categorical_features = X_train.select_dtypes(include="object").columns.tolist()
```

You should identify four numeric columns and two categorical columns.

### 10.3 Create separate preprocessing pipelines

Use these strategies:

**Numeric features**

- Impute missing values using the median.
- Standardize the numeric values using `StandardScaler`.

**Categorical features**

- Impute missing values using the most frequent category.
- Convert categories into numeric columns using `OneHotEncoder(handle_unknown="ignore")`.

Use `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `Pipeline`, and `ColumnTransformer`.

Your final preprocessing object should conceptually look like:

``` text
ColumnTransformer
├── numeric pipeline
│   ├── median imputer
│   └── standard scaler
└── categorical pipeline
    ├── most-frequent imputer
    └── one-hot encoder
```

### 10.4 Why the pipeline matters

The median, most-frequent category, scaling parameters, and one-hot categories are learned from data. During cross-validation, each fold must learn these values using only that fold’s training portion.

Do not do this before cross-validation:

``` python
# Incorrect approach — do not use this for your evaluation workflow.
# Fit an imputer/scaler/encoder on all rows first, then cross-validate
# the already transformed data.
```

Instead, put the preprocessor inside the model’s `Pipeline`. The complete pipeline will then be fitted separately inside each fold.

**Concepts:** train/test split, stratification, imputation, scaling, one-hot encoding, ColumnTransformer, Pipeline, leakage prevention

------------------------------------------------------------------------

## 11. Task 5 — Compare Candidate Models Using the Same Cross-Validation Folds

You will compare the following candidates:

1.  Dummy baseline — `DummyClassifier(strategy="most_frequent")`
2.  Logistic regression — `LogisticRegression(max_iter=1000)`
3.  Decision tree — `DecisionTreeClassifier(max_depth=3, random_state=42)`
4.  Random forest — `RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=42)`

Place each estimator after the same preprocessing object inside a scikit-learn `Pipeline`.

### 11.1 Configure stratified five-fold cross-validation

Use:

``` python
from sklearn.model_selection import StratifiedKFold

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42,
)
```

Each candidate must use this same `cv` configuration and the same `X_train`, `y_train` data.

### 11.2 Evaluate multiple metrics

Use `cross_validate` with these metrics:

``` python
from sklearn.metrics import make_scorer, precision_score

scoring = {
    "recall": "recall",
    "precision": make_scorer(precision_score, zero_division=0),
    "f1": "f1",
    "balanced_accuracy": "balanced_accuracy",
    "roc_auc": "roc_auc",
}
```

Set `return_train_score=True` so you can compare training and validation performance. `zero_division=0` makes precision explicitly report as zero when a fold contains no predicted positive cases (as can happen with the most-frequent baseline). This is a reporting convention; it does not mean the baseline has identified any positive records.

Evaluate all candidates with the same splitter and data:

``` python
cv_results = {}

for model_name, workflow in candidate_models.items():
    cv_results[model_name] = cross_validate(
        workflow,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )
```

Use the arrays such as `cv_results[model_name]["test_recall"]` to calculate the mean and standard deviation for your comparison table.

### 11.3 Create a model-comparison table

For each model, report the mean and standard deviation of each validation metric across the five folds.

Suggested table:

| Model               | Recall mean ± std | Precision mean ± std | F1 mean ± std | Balanced accuracy mean ± std | ROC-AUC mean ± std |
|---------------------|-------------------|----------------------|---------------|------------------------------|--------------------|
| Dummy baseline      |                   |                      |               |                              |                    |
| Logistic regression |                   |                      |               |                              |                    |
| Decision tree       |                   |                      |               |                              |                    |
| Random forest       |                   |                      |               |                              |                    |

Also report the mean training recall and mean validation recall. Use the gap as one diagnostic signal, not as an automatic pass/fail rule.

### 11.4 Interpret the results

Answer:

1.  Which candidate has the highest mean validation recall?
2.  Does it also have acceptable precision under the exercise assumption?
3.  Which candidate has the largest variation across folds?
4.  Does any model have a much higher training score than validation score?
5.  Why is comparing candidates on different folds less fair?
6.  Why should you report standard deviation instead of only the mean?

**Important:** Do not choose a model because it has the highest number in any column. Use the stated primary metric, inspect the secondary metrics, and explain the trade-off.

------------------------------------------------------------------------

## 12. Task 6 — Investigate Underfitting and Overfitting

A model that is too simple may underfit. A model that is too complex may overfit. Compare decision trees with different complexity settings:

``` python
max_depth_values = [1, 3, None]
```

For each depth:

1.  Build a fresh decision-tree pipeline using the same preprocessing steps.
2.  Evaluate it using the same five-fold `StratifiedKFold` object.
3.  Use `return_train_score=True`.
4.  Record mean training recall, mean validation recall, mean training F1, and mean validation F1.
5.  Compare the training-validation gap.

Suggested table:

| Tree depth | Train recall | CV recall | Train F1 | CV F1 | Interpretation |
|------------|-------------:|----------:|---------:|------:|----------------|
| 1          |              |           |          |       |                |
| 3          |              |           |          |       |                |
| None       |              |           |          |       |                |

Answer:

1.  Which tree appears most likely to underfit?
2.  Which tree appears most likely to overfit?
3.  Does the most complex tree necessarily have the best validation score?
4.  What other explanations, besides overfitting, could cause a large train/validation gap?

Do not assume that `max_depth=None` must always be the worst model. Use your measured results to support your explanation.

**Concepts:** model complexity, training score, validation score, generalization, underfitting, overfitting

------------------------------------------------------------------------

## 13. Task 7 — Evaluate Feature Engineering and Feature Selection

Feature engineering and feature selection are model-development decisions. They must be evaluated using training data and cross-validation, not by inspecting the final test set.

### 13.1 Part A — Create one interaction feature

Create a new feature:

``` python
temperature_vibration_interaction = temperature_c * vibration_mm_s
```

This represents an interaction between the two sensor measurements. It is a simple teaching experiment, not a proven maintenance-risk formula.

Create the feature on `X_train` for the cross-validation experiment. If your selected final workflow uses this feature, apply the identical row-wise calculation to `X_test` only when you reach Task 8. The operation uses only the current record’s input values. Missing results should be handled by the numeric imputer inside your pipeline.

Then:

1.  Build a logistic-regression pipeline using the original features.
2.  Build a logistic-regression pipeline using the original features plus the interaction feature.
3.  Evaluate both using the same five folds and the same scoring metrics.
4.  Compare mean recall, precision, F1, and ROC-AUC.

Answer:

- Did the engineered feature improve the primary metric?
- Was the change consistent across folds?
- Is the improvement large enough to justify the extra feature and its maintenance cost?

Do not assume feature engineering must improve a model. A valid experiment may show no improvement or worse performance.

### 13.2 Part B — Add feature selection inside the pipeline

Use `SelectKBest` with `f_classif` and `k=5` after preprocessing and before logistic regression.

Conceptual pipeline:

``` text
Preprocessing
      ↓
SelectKBest(k=5)
      ↓
LogisticRegression
```

Compare:

- Logistic regression with all preprocessed features.
- Logistic regression with `SelectKBest(k=5)` inside the pipeline.

Use the same training data, CV splitter, and scoring metrics.

**Critical rule:** Feature selection must happen inside each fold. Do not run `SelectKBest.fit_transform()` once on the entire training dataset before cross-validation and then evaluate the selected features. That allows validation-fold labels to influence feature selection.

Answer:

1.  Did selecting five features improve recall, precision, or F1?
2.  Did it reduce performance on any important metric?
3.  Why can fewer features be useful even if the score is similar?
4.  Why is feature selection outside cross-validation a form of leakage?

**Concepts:** row-wise feature engineering, interaction features, SelectKBest, f_classif, pipeline-based feature selection, validation integrity

------------------------------------------------------------------------

## 14. Task 8 — Select a Workflow and Evaluate the Final Test Set Once

Now use the cross-validation results to select one candidate workflow.

### 14.1 Select using validation evidence

Use the highest mean cross-validation recall as the first selection criterion, because the lab’s stated assumption prioritizes finding actual inspection cases.

Before finalizing your selection, inspect:

- Mean and standard deviation of recall
- Precision and F1
- Balanced accuracy and ROC-AUC
- Training-validation gap
- Whether the workflow is unnecessarily complex
- Whether the difference between candidates is meaningful given the small dataset

If two candidates have similar recall, use precision, stability, and simplicity to explain your choice. Document the selection rule; do not silently choose a model based on whichever metric looks most attractive.

### 14.2 Fit the selected workflow

After choosing the model using cross-validation:

1.  Fit the selected complete pipeline on all of `X_train` and `y_train`.
2.  Generate predictions for `X_test`.
3.  Generate positive-class probabilities if the selected model supports `predict_proba()`.
4.  Calculate the final test metrics.
5.  Display the confusion matrix and classification report.

Report at least:

- Precision for class `1`
- Recall for class `1`
- F1 for class `1`
- Balanced accuracy
- ROC-AUC, using probabilities or decision scores
- Confusion matrix

You may also fit the dummy baseline on the training partition and report its final test result as a reference. If the selected workflow uses the engineered feature from Task 7, create that same feature in `X_test` using the identical row-wise formula before calling `predict()`. Do not use the test result to go back and choose a different model.

### 14.3 Interpret the final test result

Answer:

1.  How many actual positive records did the model identify?
2.  How many positive records did it miss?
3.  How many false inspection alerts did it produce?
4.  Does the final test result tell the same story as cross-validation?
5.  Why might the final test score differ from the cross-validation mean?
6.  What would you do if the test result is disappointing?

If the test result is disappointing, report it honestly. Do not repeatedly change the model based on the same test set. A revised development cycle should use training/validation evidence and a new independent test set for a fresh final estimate.

------------------------------------------------------------------------

## 15. Optional Challenge — Inspect Permutation Feature Importance

After you have selected and evaluated the final workflow, use `permutation_importance` to investigate how much the fitted model’s performance changes when each original feature is shuffled.

Requirements:

1.  Use the selected fitted pipeline.
2.  Pass the original, untransformed `X_test` DataFrame and `y_test`.
3.  Use F1 as the scoring metric and at least 10 repeats.
4.  Display the original feature names in descending order of mean importance.
5.  Explain why permutation importance is not proof that a feature causes the target.

Treat this as a post-evaluation diagnostic. Do not use the same test set repeatedly to keep changing the model or its features after seeing importance results.

------------------------------------------------------------------------

## 16. Testing and Evidence Requirements

Your lab report must contain evidence that the workflow was executed, not only copied code.

Include:

- Dataset shape, target counts, and missing-value summary.
- Train/test row counts and class counts.
- Your metric choice and the assumed cost of false positives versus false negatives.
- The baseline results.
- The cross-validation comparison table with mean and standard deviation.
- The decision-tree complexity comparison.
- The feature-engineering comparison.
- The feature-selection comparison.
- The final confusion matrix and test metrics.
- A short explanation of the main limitations.

For each important experiment, verify that:

- Every candidate used the same folds.
- The test set was not used during model selection.
- Learned preprocessing steps were inside the pipeline.
- Feature selection was inside the pipeline.
- `record_id` and the target were excluded from `X`.
- You interpreted both positive-class recall and precision.

------------------------------------------------------------------------

## 17. Code Quality Expectations

Prefer clear, reusable names:

``` python
numeric_features = [...]
categorical_features = [...]
preprocessor = ...
candidate_models = {...}
cv_results = ...
```

over vague names such as:

``` python
x = ...
y1 = ...
m = ...
r = ...
```

Additional expectations:

- Keep the code in a logical order: load → inspect → split → preprocess → compare → select → test.
- Avoid copying slightly different preprocessing logic into every model. Reuse the same preprocessor definition.
- Use comments to explain decisions, not to narrate every Python statement.
- Do not hide warnings without understanding their meaning.
- Print metric labels clearly and format scores consistently, for example `0.734`.
- Do not hard-code a model as the winner. Let your evaluation results support the decision.

------------------------------------------------------------------------

## 18. Git Workflow

Commit your work in meaningful stages rather than waiting until the end.

Example:

``` bash
git status
git add labs/week11/data/Lab11_equipment_inspections.csv
git commit -m "Lab11: add equipment inspection dataset"

git add labs/week11/lab11_model_evaluation.py
git commit -m "Lab11: add cross-validation model comparison"

git add labs/week11/README.md
git commit -m "Lab11: document evaluation results"

git push
```

Commit message guidance:

- Start with `Lab11:`.
- Describe what changed.
- Prefer present-tense descriptions such as `Lab11: compare tree depth settings`.
- Avoid vague messages such as `update`, `final`, or `changes`.

------------------------------------------------------------------------

## 19. Week 11 README — Lab Report Template

Create:

``` text
labs/week11/README.md
```

Use this structure and fill it with your own results:

``` markdown
# Lab 11 — Model Evaluation & Validation

## Prediction Problem
- Target:
- Positive class:
- What a false positive means:
- What a false negative means:
- Primary metric and justification:

## Dataset Audit
- Shape:
- Target counts:
- Missing values:
- Features excluded and why:

## Data Split
- Split strategy:
- Training rows:
- Test rows:
- Why stratification was used:

## Baseline Results
- CV recall:
- CV precision:
- CV F1:
- CV balanced accuracy:
- CV ROC-AUC:

## Cross-Validation Model Comparison
| Model | Recall mean ± std | Precision mean ± std | F1 mean ± std | Balanced accuracy mean ± std | ROC-AUC mean ± std |
|---|---|---|---|---|---|

## Underfitting / Overfitting Analysis
- What I observed:
- Evidence from train and validation scores:

## Feature Engineering Experiment
- Feature added:
- CV result before:
- CV result after:
- Conclusion:

## Feature Selection Experiment
- Selection method:
- CV result with all features:
- CV result with selected features:
- Conclusion:

## Final Test Evaluation
- Selected workflow:
- Reason for selection:
- Confusion matrix:
- Precision:
- Recall:
- F1:
- Balanced accuracy:
- ROC-AUC:

## Limitations
-

## What I Found Difficult
-

## What I Learned
-

## AI Engineering Relevance
-

## AI Usage Log (if AI assistance was used)
- Tool used:
- What I asked:
- What I used:
- What I verified or changed myself:
```

Do not copy sample metrics from another student. Your report must match the results produced by your own code and environment.

------------------------------------------------------------------------

## 20. AI-Assisted Learning

You may use an AI assistant to understand concepts, debug code, generate test ideas, or review your explanation unless your instructor announces a restriction.

Useful prompts:

- “Do not write the solution. Explain how I can compare these two scikit-learn pipelines using identical cross-validation folds.”
- “Help me interpret this confusion matrix, with class 1 as the positive class.”
- “Review my code for data leakage. Identify the exact line that may cause it and explain why.”
- “Explain the difference between mean cross-validation recall and recall on the final test set.”
- “Give me a small test to confirm that my feature selector is fitted separately inside each fold.”
- “Explain what this train-validation score gap may indicate without assuming that overfitting is the only explanation.”

You remain responsible for every line of code and every result you submit. You must be able to explain, modify, and debug your workflow during evaluation.

If AI assistance was used, include the AI Usage Log in your README. Do not claim that AI-generated code was independently verified unless you actually ran and checked it.

------------------------------------------------------------------------

## 21. Self-Study Learning Resources

### Scikit-learn — Cross-validation

https://scikit-learn.org/stable/modules/cross_validation.html

Review:

- Cross-validation iterators
- StratifiedKFold
- GroupKFold
- TimeSeriesSplit
- Cross-validation score interpretation

### Scikit-learn — Model evaluation

https://scikit-learn.org/stable/modules/model_evaluation.html

Review:

- Classification metrics
- Regression metrics
- Scoring parameter
- Confusion matrix

### Scikit-learn — Common pitfalls and data leakage

https://scikit-learn.org/stable/common_pitfalls.html

Review:

- Inconsistent preprocessing
- Data leakage
- Pipelines

### Scikit-learn — Pipeline and composite estimators

https://scikit-learn.org/stable/modules/compose.html

Review:

- Pipeline
- ColumnTransformer
- Chaining preprocessing and estimators

### Scikit-learn — Feature selection

https://scikit-learn.org/stable/modules/feature_selection.html

Review:

- SelectKBest
- Univariate feature selection
- Feature selection inside a pipeline

------------------------------------------------------------------------

## 22. Submission Checklist

Before submitting, confirm:

- [ ] `labs/week11/data/Lab11_equipment_inspections.csv` is present.
- [ ] `labs/week11/lab11_model_evaluation.py` runs successfully.
- [ ] `labs/week11/README.md` contains your actual experiment results.
- [ ] The dataset audit matches the supplied dataset.
- [ ] `record_id` and `needs_inspection` are excluded from `X`.
- [ ] The initial split uses `stratify=y`.
- [ ] The final test set remains separate during model selection.
- [ ] Missing-value handling and encoding are inside a pipeline.
- [ ] Every candidate uses the same CV folds.
- [ ] The baseline is included in the comparison.
- [ ] Multiple metrics are reported and interpreted.
- [ ] Training and validation scores are compared for overfitting analysis.
- [ ] Feature engineering is evaluated using cross-validation.
- [ ] Feature selection is inside the cross-validation pipeline.
- [ ] The final test set is evaluated only after the workflow is selected.
- [ ] The final report includes the confusion matrix and limitations.
- [ ] The AI Usage Log is included if AI assistance was used.
- [ ] Multiple meaningful Git commits are visible.
- [ ] All required files are pushed to your own coursework repository.
- [ ] You can explain every submitted line of code and every reported metric.

### Submission

Push your work to your own coursework repository (`AI-216-<StudentID>-Fall-2026`) under:

``` text
labs/week11/
```

Deadline: as announced on LMS. Work pushed after the deadline may not be evaluated.

------------------------------------------------------------------------

## 23. Expected Learning Outcomes

After completing this lab, you should be able to:

- Explain why training performance is not a reliable estimate of generalization.
- Select and interpret metrics that match a classification problem.
- Recognize when accuracy can hide poor positive-class performance.
- Use a baseline and cross-validation to compare models fairly.
- Prevent preprocessing and feature-selection leakage using pipelines.
- Diagnose possible underfitting and overfitting using training and validation scores.
- Evaluate feature engineering and feature selection using validation evidence.
- Preserve a final test set for an independent final check.
- Communicate model performance with metrics, error counts, and limitations.

------------------------------------------------------------------------

## Lab 11 Key Message

> **A model is not trustworthy because it runs or produces a high score. It becomes more credible when its evaluation is fair, leakage-safe, repeatable, and aligned with the cost of real mistakes.**
