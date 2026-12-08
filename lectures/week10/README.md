# AI-216: Programming for Artificial Intelligence
## Week 10 Lecture Handout — Machine Learning Workflows with scikit-learn

**Semester:** Fall 2026  
**Week:** 10  
**Theme:** From prepared data to a reproducible baseline model, a safe preprocessing pipeline, and predictions for new observations

---

## 1. Why Week 10 Matters

In the first eight teaching weeks, you learned to program in Python, organize code and data, compute with NumPy, analyze tables with Pandas, ingest information from files and other sources, and investigate data quality through preprocessing and exploratory data analysis (EDA). Week 9 was the midterm.

Those skills support an important next step: **using prepared data to teach a model to make predictions about new observations**.

Imagine an AI application that receives information about an equipment inspection:

```text
Equipment reading -> Clean numerical and category fields
                  -> Trained model
                  -> Prediction: inspect / normal
```

The prediction is not a hand-written rule such as `if temperature > 40`. Instead, the model learns a relationship from examples containing both input information and known outcomes. This is **supervised machine learning**.

A useful model is more than one call to `.fit()`. We also need to ask:

- What exactly is the **target** we are trying to predict?
- Which **features** will be available when the model is used?
- What simple **baseline** must our model beat to provide value?
- How do we keep a **test set** separate from training?
- Which transformations must be learned from the **training data only**?
- Can the trained workflow process **new records** in the same way?
- What do our initial results establish—and what do they *not* establish?

This week introduces the practical **scikit-learn workflow**, not deep learning or model optimization.

```text
Data collection / ingestion (Week 7)
                 ↓
Inspection and preprocessing (Weeks 6–8)
                 ↓
Define features X and target y
                 ↓
Split training and test data
                 ↓
Establish a simple baseline
                 ↓
Build preprocessing + model pipeline
                 ↓
Fit on training data
                 ↓
Predict on held-out data
                 ↓
Inspect initial behavior
                 ↓
Predict for new observations
```

> **AI engineering question:** Can we develop a model workflow that is understandable, reproducible, and safe against common mistakes—not merely produce a prediction once?

---

## 2. Week 10 Learning Outcomes

By the end of this lecture, you should be able to:

1. Explain supervised learning using **samples**, **features**, **targets**, **training**, and **inference**.
2. Distinguish **classification** from **regression**.
3. Organize a dataset into a two-dimensional feature matrix `X` and target vector `y`.
4. Identify features that are unavailable at prediction time or leak the answer.
5. Perform a reproducible train/test split and explain the purpose of `random_state` and `stratify`.
6. Establish a baseline with `DummyClassifier` or `DummyRegressor`.
7. Use the scikit-learn estimator interface: `.fit()`, `.predict()`, `.transform()`, `.fit_transform()`, and `.score()`.
8. Train introductory classification and regression estimators.
9. Distinguish an early model sanity check from a rigorous evaluation study.
10. Explain why preprocessing must be fitted on training data rather than the full dataset.
11. Build `Pipeline` objects that combine preprocessing with a model.
12. Use `ColumnTransformer` when numeric and categorical columns need different processing.
13. Predict on new rows with a consistent feature schema.
14. Describe reproducibility, leakage risks, and sensible boundaries of an introductory ML workflow.

---

## 3. Scope: What We Study Now and What Comes Next

This distinction keeps our learning manageable:

| This week: building a sound first workflow | Next week: evaluating and comparing rigorously |
| --- | --- |
| `X` and `y` | Choosing and interpreting metrics in depth |
| Train/test split | Cross-validation and alternative split strategies |
| Majority/mean baseline | Comparing models fairly |
| `fit`, `predict`, basic `score` | Overfitting and underfitting diagnosis |
| Preprocessing inside `Pipeline` | More comprehensive leakage analysis |
| An inference example | Feature engineering and selection |

You should **understand** why a held-out test set matters today. You are **not** expected to master hyperparameter tuning, cross-validation, or production model serving yet.

---

## 4. Environment and Imports

We use libraries from earlier weeks plus scikit-learn. Install the required packages in your course Python environment:

```bash
python -m pip install numpy pandas scikit-learn
```

Check your installation:

```bash
python -c "import sklearn; print(sklearn.__version__)"
```

If your computer uses `python3`, substitute it for `python`. No dataset download or network access is needed for this lecture: examples use small in-memory records or datasets bundled with scikit-learn.

Common imports for the examples are:

```python
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
```

Individual examples show additional imports when needed. Treat snippets as separate demonstrations unless they explicitly tell you to continue from an earlier step. Their values are illustrations, not evidence that a model performs well in the real world.

---

# 5. Supervised Learning: Learn From Examples

In **supervised learning**, training records contain both input information and the answer we want the algorithm to learn to predict.

- A **sample** (or observation) is one row.
- A **feature** is an input field known when a prediction is requested.
- A **target** (or label, for classification) is the answer used during training.
- The **model** learns relationships between input features and the target.
- **Inference** means using a fitted model to predict a target for an observation whose target is unknown.

### 5.1 Basic Example — A Single Feature

```text
hours_studied (feature)    passed_exam (target)
2                        no
5                        yes
7                        yes
```

One student's recorded study hours are a feature; whether the student passed is the target. A classifier tries to learn a relationship from many labeled examples. **This does not prove that study time causes passing**: other influences may matter.

### 5.2 Intermediate Example — More Than One Feature

```text
hours_studied    attendance_pct    passed_exam
2                70                0
5                90                1
7                95                1
```

The model receives two features per observation. The target is not itself an input feature.

### 5.3 Advanced Example — Design a Realistic Prediction Contract

Consider an equipment monitor with the columns `machine_id`, `temperature_c`, `vibration`, `inspection_outcome`, and `repair_completed_at`.

At prediction time, a machine's temperature and vibration may be available. The **inspection outcome** is what we want to predict; `repair_completed_at` happens *after* the outcome and must not be used as an input. `machine_id` is an identifier, not automatically a useful predictive feature. It may encourage memorizing specific machines rather than learning meaningful behavior.

**Key idea:** Deciding what to predict—and what the model is allowed to know—is an engineering decision made **before** choosing an algorithm.

---

# 6. Classification Versus Regression

The target determines the learning task.

- **Classification:** predict a category or class.
- **Regression:** predict a numerical quantity.

### 6.1 Basic Example — Binary Classification

```text
Input:  message length, link count
Target: spam or not-spam
```

There are two classes. A classification estimator may produce a class prediction and, when supported, a probability estimate.

### 6.2 Intermediate Example — Multiclass Classification

```text
Input:  flower measurements
Target: setosa, versicolor, or virginica
```

There are three possible categories. The built-in Iris dataset is a convenient educational example; its records are not representative of all real prediction problems.

### 6.3 Advanced Example — Regression

```text
Input:  floor area, rooms, building age
Target: monthly energy consumption (kWh)
```

The target is numerical rather than categorical. A prediction of `185.4 kWh` makes sense; “Class 1” would not answer this question.

| Question | Classification | Regression |
| --- | --- | --- |
| What is predicted? | A category | A number |
| Example target | `needs_inspection` | `latency_ms` |
| Possible baseline | Most frequent class | Mean target |
| Typical output | `"normal"` | `124.5` |

**Boundary:** Do not turn a numerical target into categories without considering what information is lost and why the application needs those categories.

---

# 7. Feature Matrix `X` and Target Vector `y`

scikit-learn conventionally uses uppercase `X` for the input features and lowercase `y` for the target. For **tabular** supervised learning, `X` normally has two dimensions and `y` one.

```text
X shape: (number_of_samples, number_of_features)
y shape: (number_of_samples,)
```

### 7.1 Basic Example — Separate Features and Labels

```python
import numpy as np

X = np.array([[2], [5], [7], [8]])  # Four rows, one feature

y = np.array([0, 1, 1, 1])        # Four known outcomes

print("X shape:", X.shape)
print("y shape:", y.shape)
```

Output:

```text
X shape: (4, 1)
y shape: (4,)
```

The double brackets around each observation are intentional. `X = np.array([2, 5, 7, 8])` has shape `(4,)`, which is not the usual two-dimensional input expected by a tabular estimator.

### 7.2 Intermediate Example — Named Pandas Columns

```python
import pandas as pd

records = pd.DataFrame({
    "hours": [2, 5, 7, 8],
    "attendance_pct": [70, 85, 90, 95],
    "passed": [0, 1, 1, 1],
})

X = records[["hours", "attendance_pct"]]
y = records["passed"]

print(X.columns.tolist())
print(X.shape, y.shape)
```

Using `records[["hours", "attendance_pct"]]` selects a **DataFrame** with both named features; `records["passed"]` selects a **Series**. Keep the target separate to prevent accidentally training a model using the answer as an input.

### 7.3 Advanced Example — Built-in Dataset With Known Column Names

```python
from sklearn.datasets import load_iris

iris = load_iris(as_frame=True)
X = iris.data
y = iris.target

print("Feature names:", X.columns.tolist())
print("X shape:", X.shape)
print("y shape:", y.shape)
print("Classes:", iris.target_names.tolist())
```

This dataset has 150 samples, four numeric features, and three classes. The target codes (`0`, `1`, `2`) are class identifiers, not ordered measurements.

**Key idea:** Think in terms of rows, columns, names, and target meaning before fitting a model.

---

# 8. Check the Input Contract Before Training

A model cannot reliably learn from records whose meaning or shape is unclear. Examine row counts, feature names, missing values, data types, and possible leakage.

### 8.1 Basic Example — Check Dimensions

```python
import numpy as np

X = np.array([[18.0, 4.2], [20.0, 3.8], [19.5, 4.1]])
y = np.array([0, 1, 0])

print(X.shape, y.shape)
assert len(X) == len(y)
```

Three rows in `X` must correspond to three targets in `y`.

### 8.2 Intermediate Example — Inspect Missingness and Types

```python
import pandas as pd

records = pd.DataFrame({
    "temperature_c": [20.0, 22.0, None],
    "vibration": [2.1, 2.8, 2.4],
    "status": ["normal", "inspect", "normal"],
})

print(records.dtypes)
print(records.isna().sum())
```

This inspection detects the missing temperature. **Do not** fill it using a statistic computed from the combined training and test records; the safe place to learn that statistic is inside a fitted training pipeline.

### 8.3 Advanced Example — Check Prediction-Time Availability

Suppose a service stores `request_size_kb`, `model_version`, `response_latency_ms`, and `incident_opened_after_request`.

If the goal is to predict response latency *before* serving a request, `response_latency_ms` must be the target, not a feature. The incident field may also leak post-request information. A useful review is:

```text
For every proposed feature:
  Was it known at the moment a prediction would be made?
  Would its value change only after the target was observed?
  Is it an identifier, an outcome, or a genuine input?
```

**Key idea:** Data types can be corrected programmatically; **feature availability** requires understanding the real workflow.

---

# 9. Train/Test Split: Learning and Checking Must Be Separate

If we train and assess using exactly the same records, we mostly learn how well the model reproduces data it has already seen. A **held-out test set** lets us observe behavior on examples not used to fit the model.

`train_test_split` shuffles and divides rows by default. It returns aligned feature and target subsets.

### 9.1 Basic Example — A Reproducible Split

```python
import numpy as np
from sklearn.model_selection import train_test_split

X = np.arange(20).reshape(10, 2)
y = np.array([0, 1] * 5)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

print(X_train.shape, X_test.shape)
print(y_train.shape, y_test.shape)
```

Output:

```text
(7, 2) (3, 2)
(7,) (3,)
```

`test_size=0.3` reserves 30% of these records; `random_state=42` makes the random split repeatable for the same data and implementation. The number `42` has no special mathematical significance.

### 9.2 Intermediate Example — Stratify a Classification Split

```python
import numpy as np
from sklearn.model_selection import train_test_split

X = np.arange(60).reshape(30, 2)
y = np.array([0] * 15 + [1] * 15)

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=7,
    stratify=y,
)

print("Training class counts:", np.bincount(y_train))
print("Test class counts:", np.bincount(y_test))
```

Stratification attempts to preserve class proportions in each subset. It is generally useful for classification, but it can fail if classes contain too few samples or the test subset is too small to include each class.

### 9.3 Advanced Example — When Random Splitting Is Not Appropriate

Consider hourly sensor readings where tomorrow's observations follow today's, or multiple records from the **same person or device**. Randomly splitting individual rows can make the test set too similar to training data.

```text
Time-ordered observations -> consider chronological evaluation
Repeated patients/devices  -> consider group-aware evaluation
Independent observations    -> a random split may be appropriate
```

For these cases, select a splitting strategy that matches how the model will be used. Time-series and group-aware validation are introduced more deeply in Week 11. **Do not assume `stratify=y` solves time or group leakage.**

**Key idea:** A split is part of the experimental design, not just a library argument.

---

# 10. Why We Need Baseline Models

A baseline is a simple reference result. Without one, an accuracy value or error number has little context.

In this lecture:

- `DummyClassifier(strategy="most_frequent")` predicts the most common training class.
- `DummyRegressor(strategy="mean")` predicts the average training target.

A baseline is not a complete evaluation, but it prevents an obvious error: celebrating a complicated model that does no better than a trivial guess.

### 10.1 Basic Example — Majority-Class Classification Baseline

```python
import numpy as np
from sklearn.dummy import DummyClassifier

X_train = np.array([[1], [2], [3], [4]])
y_train = np.array([0, 0, 0, 1])

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

print(baseline.predict(np.array([[10], [20]])))
```

Output:

```text
[0 0]
```

The baseline uses the labels observed during `.fit()`; input values do not change its majority-class prediction.

### 10.2 Intermediate Example — Compare on Held-Out Records

```python
from sklearn.datasets import load_iris
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

print("Baseline accuracy:", baseline.score(X_test, y_test))
```

The score measures the fraction of correctly predicted test labels for this classifier. A multiclass majority baseline on a balanced dataset is often relatively low; **do not treat a numerical score as meaningful without understanding the class distribution**.

### 10.3 Advanced Example — Mean Prediction as Regression Baseline

```python
import numpy as np
from sklearn.dummy import DummyRegressor

X_train = np.array([[1], [2], [3]])
y_train = np.array([10.0, 20.0, 30.0])

baseline = DummyRegressor(strategy="mean")
baseline.fit(X_train, y_train)

predictions = baseline.predict(np.array([[4], [5]]))
print(predictions)
```

Output:

```text
[20. 20.]
```

A meaningful regression model should generally improve on simple constant predictions **on appropriate held-out data**. Evaluation metrics and how to compare results are examined in Week 11.

---

# 11. The scikit-learn Estimator Interface

scikit-learn provides a consistent interface across many algorithms. A typical **predictor** supports:

```text
estimator = SomeEstimator(parameters)
estimator.fit(X_train, y_train)
predictions = estimator.predict(X_new)
```

A **transformer** (such as a scaler) learns a transformation from training data:

```text
transformer.fit(X_train)
X_train_transformed = transformer.transform(X_train)
X_new_transformed = transformer.transform(X_new)
```

Not every estimator supports every method; for example, a predictor need not support `transform`, and `predict_proba` is not universal.

### 11.1 Basic Example — Fit and Predict

```python
import numpy as np
from sklearn.tree import DecisionTreeClassifier

X = np.array([[1], [2], [7], [8]])
y = np.array([0, 0, 1, 1])

model = DecisionTreeClassifier(max_depth=1, random_state=0)
model.fit(X, y)
print(model.predict(np.array([[1.5], [7.5]])))
```

This tiny example illustrates the API, **not** dependable predictive performance. It predicts classes from a fitted decision tree.

### 11.2 Intermediate Example — Inspect an Estimator's Parameters

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=3, random_state=0)
print(model.get_params()["max_depth"])
```

Output:

```text
3
```

Parameters (set before fitting) are different from the learned state after `.fit()`.

### 11.3 Advanced Example — Transformer `fit` Versus `transform`

```python
import numpy as np
from sklearn.preprocessing import StandardScaler

X_train = np.array([[10.0], [20.0], [30.0]])
X_new = np.array([[25.0]])

scaler = StandardScaler()
scaler.fit(X_train)          # Learn mean and standard deviation

print("Training mean:", scaler.mean_)
print("New record scaled:", scaler.transform(X_new))
```

Output:

```text
Training mean: [20.]
New record scaled: [[0.61237244]]
```

The trailing underscore in `mean_` is scikit-learn's convention for an attribute learned after fitting. Use `transform`—**not another `fit`**—on new data.

---

# 12. First Classification Workflow

A classifier predicts discrete classes. For a first complete workflow, we can use the Iris dataset and a simple decision tree.

### 12.1 Basic Example — Fit a Small Classifier

```python
import numpy as np
from sklearn.tree import DecisionTreeClassifier

X = np.array([[1, 2], [2, 1], [8, 9], [9, 8]])
y = np.array([0, 0, 1, 1])

model = DecisionTreeClassifier(max_depth=1, random_state=42)
model.fit(X, y)
print(model.predict(np.array([[1, 1], [9, 9]])))
```

The new rows each have **two features**, matching the training layout. This is only a demonstration with four observations, not a credible performance study.

### 12.2 Intermediate Example — Train/Test Classifier

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)

print("Predictions for first five test rows:", model.predict(X_test[:5]))
print("Actual first five labels:", y_test[:5])
```

The first five comparisons illustrate prediction, but do not replace evaluation across the held-out set.

### 12.3 Advanced Example — Map Numeric Classes Back to Names

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

iris = load_iris(as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target,
    test_size=0.2, stratify=iris.target, random_state=42
)

model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)

predicted_codes = model.predict(X_test.iloc[:3])
predicted_names = iris.target_names[predicted_codes]
print(predicted_names)
```

The target codes are *labels*, not meaningful numbers to average. Use a target-name mapping when displaying predictions to people.

---

# 13. First Regression Workflow

A regressor predicts continuous numerical outcomes. The estimator API is nearly identical to classification, but the model output and evaluation questions differ.

### 13.1 Basic Example — Predict a Number

```python
import numpy as np
from sklearn.linear_model import LinearRegression

X = np.array([[1], [2], [3], [4]], dtype=float)
y = np.array([10.0, 20.0, 30.0, 40.0])

model = LinearRegression()
model.fit(X, y)
print(model.predict(np.array([[5.0]])))
```

Output:

```text
[50.]
```

This artificial linear relationship makes the mechanism easy to see. In real data, relationships are noisy and may not be linear.

### 13.2 Intermediate Example — Regression With a Held-Out Set

```python
from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LinearRegression()
model.fit(X_train, y_train)
predictions = model.predict(X_test)

print("Prediction count:", len(predictions))
print("Test count:", len(y_test))
```

The built-in diabetes dataset is used here as a numerical regression demonstration, **not for medical decision-making**. The two counts must match because every test sample receives one prediction.

### 13.3 Advanced Example — Compare Against a Mean Baseline

```python
from sklearn.datasets import load_diabetes
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

baseline = DummyRegressor(strategy="mean").fit(X_train, y_train)
model = LinearRegression().fit(X_train, y_train)

print("Baseline MAE:", round(mean_absolute_error(y_test, baseline.predict(X_test)), 2))
print("Model MAE:", round(mean_absolute_error(y_test, model.predict(X_test)), 2))
```

**Mean absolute error (MAE)** averages the absolute distance between predictions and true numerical values; smaller is better. We use it only for a first comparison here. Week 11 studies metric selection and limitations in depth.

---

# 14. What Does `.score()` Actually Mean?

Many predictors expose `.score(X, y)`, but **its meaning depends on the estimator**. This is a common source of false conclusions.

### 14.1 Basic Example — Classifier Score

```python
from sklearn.dummy import DummyClassifier

X_train = [[1], [2], [3], [4]]
y_train = [0, 0, 0, 1]

model = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
print(model.score([[5], [6]], [0, 1]))
```

Output:

```text
0.5
```

For this classifier, `.score()` returns **accuracy**: one out of two examples was predicted correctly.

### 14.2 Intermediate Example — Regressor Score

```python
from sklearn.linear_model import LinearRegression

model = LinearRegression().fit([[1], [2], [3]], [2, 4, 6])
print(model.score([[4], [5]], [8, 10]))
```

Output:

```text
1.0
```

For this regressor, `.score()` returns **R²** by default, *not* classification accuracy. R² can be negative; it is not a percentage of correct predictions.

### 14.3 Advanced Example — Why One Number Is Not Enough

Imagine a dataset with 95% `normal` examples and 5% `needs_inspection` examples. A model that predicts `normal` every time gets 95% accuracy yet catches **none** of the inspection cases.

```text
Model accuracy:         95%
Inspection cases found:  0%
```

This example is conceptual. The appropriate metric depends on the application's costs, class balance, and risks. Week 11 introduces precision, recall, F1, confusion matrices, and more careful comparisons.

---

# 15. Preprocessing Is Part of the Model Workflow

Data preprocessing from Weeks 6–8 does not disappear when we start ML. Some operations are fixed rules; others **learn statistics** from data, such as a mean, median, category vocabulary, or scaling values. Those learned operations must not use the held-out test set.

### 15.1 Basic Example — Fixed Transformation Versus Learned Transformation

```python
import numpy as np
from sklearn.preprocessing import StandardScaler

X_train = np.array([[10.0], [20.0], [30.0]])

fixed_units = X_train / 100.0      # Fixed conversion rule
learned_scale = StandardScaler().fit_transform(X_train)

print(fixed_units.ravel())
print(learned_scale.round(3).ravel())
```

Dividing by 100 is a predefined rule. Standardizing requires learning the mean and spread from data.

### 15.2 Intermediate Example — `fit_transform` on Training Data

```python
import numpy as np
from sklearn.preprocessing import StandardScaler

X_train = np.array([[10.0], [20.0], [30.0]])
X_test = np.array([[40.0]])

scaler = StandardScaler()
scaled_train = scaler.fit_transform(X_train)
scaled_test = scaler.transform(X_test)

print("Train mean after scaling:", scaled_train.mean().round(6))
print("Scaled test value:", scaled_test.round(3))
```

The test observation is transformed using the **training** mean and standard deviation. Its scaled value may be larger than 1, which is perfectly possible.

### 15.3 Advanced Example — Identify Leakage

**Incorrect sequence:**

```python
# Incorrect concept: fitting a scaler on ALL records before splitting
# X_scaled = StandardScaler().fit_transform(X)
# X_train, X_test, y_train, y_test = train_test_split(X_scaled, y)
```

The test records influence the statistics in the scaler. Even if the label `y` is not used, this can make the evaluation unrealistically favorable.

**Correct sequence:** split first, then fit on training data, and apply that fitted transformation to the held-out data. A `Pipeline` makes this rule easier to follow consistently.

**Key idea:** The test set is for *checking*, not for *teaching* the preprocessing steps or the model.

---

# 16. Pipelines: Keep Transformation and Estimation Together

A scikit-learn `Pipeline` chains transformations and a final estimator. When you fit the pipeline on `X_train`, it fits each transformation using training data before fitting the model.

```text
Raw input X
    ↓
Preprocessing transformer
    ↓
Classifier or regressor
    ↓
Prediction
```

### 16.1 Basic Example — Two-Step Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

model = Pipeline([
    ("scale", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000)),
])

print(model.named_steps.keys())
```

The named stages are easy to inspect. `LogisticRegression` is a **classification** algorithm despite the word “regression” in its name.

### 16.2 Intermediate Example — Train and Predict With One Object

```python
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_iris(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = Pipeline([
    ("scale", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000)),
])

model.fit(X_train, y_train)
print("Number of predictions:", len(model.predict(X_test)))
```

You do not separately call `scaler.transform(X_test)`: the pipeline applies its fitted preprocessing automatically during `predict`.

### 16.3 Advanced Example — Inspect the Learned Transformation

```python
from sklearn.datasets import load_iris
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

X, y = load_iris(return_X_y=True)
model = Pipeline([
    ("scale", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000)),
]).fit(X, y)

print("Scaler learned means:", model.named_steps["scale"].mean_.round(2))
print("Class names stored as codes:", model.named_steps["classifier"].classes_)
```

Here we fit on the full data **only to inspect the API**, not to claim an unbiased evaluation score. In an actual experiment, use `X_train` for fitting and keep `X_test` held out.

---

# 17. Why Some Features Need Different Preprocessing

A table can have both numeric measurements and categories. Applying a numerical scaler to raw strings is not meaningful; handing strings directly to most numerical estimators also does not work.

### 17.1 Basic Example — A Numerical Field

```python
import pandas as pd

X = pd.DataFrame({"temperature_c": [20.0, 23.0, 25.0]})
print(X.dtypes)
```

The numeric column can be passed to many estimators, possibly after scaling.

### 17.2 Intermediate Example — A Categorical Field

```python
import pandas as pd
from sklearn.preprocessing import OneHotEncoder

X = pd.DataFrame({"machine_type": ["fan", "pump", "fan"]})
encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
encoded = encoder.fit_transform(X)

print(encoder.get_feature_names_out())
print(encoded)
```

One-hot encoding produces indicator features (such as `machine_type_fan`). `handle_unknown="ignore"` allows an unseen machine type at inference time instead of raising an error. The unseen category is represented with zeros for this encoder's category columns; it should still be monitored as a possible schema or data-quality issue.

### 17.3 Advanced Example — Different Rules by Feature Type

```text
Numeric: temperature, vibration
   -> replace missing values with training median
   -> scale using training statistics

Categorical: machine_type
   -> replace missing categories with a training-derived value
   -> one-hot encode using training categories
```

This motivates `ColumnTransformer`, which lets one workflow apply separate transformations to chosen column groups.

---

# 18. `ColumnTransformer`: Mixed Numerical and Categorical Data

`ColumnTransformer` applies different transformers to named columns. It is especially useful with Pandas DataFrames because names communicate the feature contract.

### 18.1 Basic Example — Select and Transform a Numerical Column

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler

X = pd.DataFrame({"temperature_c": [18.0, 22.0, 26.0], "type": ["A", "B", "A"]})

preprocess = ColumnTransformer([
    ("numeric", StandardScaler(), ["temperature_c"]),
])

result = preprocess.fit_transform(X)
print("Output shape:", result.shape)
```

By default, unselected columns are dropped (`remainder="drop"`). Here only one numeric feature remains.

### 18.2 Intermediate Example — Numeric and Categorical Columns

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

X = pd.DataFrame({
    "temperature_c": [18.0, 22.0, 26.0],
    "type": ["A", "B", "A"],
})

preprocess = ColumnTransformer([
    ("numeric", StandardScaler(), ["temperature_c"]),
    ("category", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["type"]),
])

transformed = preprocess.fit_transform(X)
print("Output shape:", transformed.shape)
print("Feature names:", preprocess.get_feature_names_out().tolist())
```

This produces one scaled numeric column and two category-indicator columns. The **output schema** is different from the input table—but it is created consistently by the fitted transformer.

### 18.3 Advanced Example — Wrap It in a Predictive Pipeline

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

X = pd.DataFrame({
    "temperature_c": [18., 19., 21., 22., 27., 29., 30., 31.],
    "machine_type": ["fan", "pump", "fan", "pump", "fan", "pump", "fan", "pump"],
})
y = [0, 0, 0, 0, 1, 1, 1, 1]

preprocess = ColumnTransformer([
    ("numeric", StandardScaler(), ["temperature_c"]),
    ("category", OneHotEncoder(handle_unknown="ignore"), ["machine_type"]),
])

model = Pipeline([
    ("prepare", preprocess),
    ("classifier", LogisticRegression(max_iter=1000)),
])
model.fit(X, y)

new_records = pd.DataFrame({
    "temperature_c": [24.0],
    "machine_type": ["fan"],
})
print(model.predict(new_records))
```

This small artificial example shows the end-to-end API, not evidence of reliable machine monitoring.

---

# 19. Missing Values Inside the Training Pipeline

In Week 8, you examined missing values and possible treatments. In ML, a critical detail is **where the replacement value is learned**.

`SimpleImputer` can calculate a training mean, median, or most frequent category and reuse it later.

### 19.1 Basic Example — Numerical Imputation

```python
import numpy as np
from sklearn.impute import SimpleImputer

X_train = np.array([[10.0], [np.nan], [30.0]])

imputer = SimpleImputer(strategy="median")
print(imputer.fit_transform(X_train))
```

Output:

```text
[[10.]
 [20.]
 [30.]]
```

The missing value is replaced by the median learned from the nonmissing training entries.

### 19.2 Intermediate Example — Impute, Then Scale

```python
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

numeric_steps = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
])

X_train = np.array([[10.0], [np.nan], [30.0]])
X_test = np.array([[np.nan], [40.0]])

numeric_steps.fit(X_train)
print(numeric_steps.transform(X_test).round(3))
```

The imputer and scaler use only the training records to learn their statistics; the test records receive those fitted rules.

### 19.3 Advanced Example — Numeric and Categorical Imputation

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

X_train = pd.DataFrame({
    "temperature_c": [18.0, None, 26.0, 28.0],
    "type": ["fan", "pump", None, "fan"],
})

numeric_steps = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
])
category_steps = Pipeline([
    ("impute", SimpleImputer(strategy="most_frequent")),
    ("encode", OneHotEncoder(handle_unknown="ignore")),
])

preprocess = ColumnTransformer([
    ("numeric", numeric_steps, ["temperature_c"]),
    ("category", category_steps, ["type"]),
])

prepared = preprocess.fit_transform(X_train)
print("Prepared shape:", prepared.shape)
```

This treats missingness as part of the model workflow. It does **not** make all missingness harmless: an input may be absent for a meaningful reason, and imputation choices should be documented and later evaluated.

---

# 20. Training, Testing, and Inference Are Different Operations

The same fitted pipeline serves all three stages, but each has a different purpose.

| Stage | Has known targets? | What do we call? | What must not happen? |
| --- | --- | --- | --- |
| Training | Yes | `.fit(X_train, y_train)` | Do not use test records to learn parameters |
| Held-out check | Yes | `.predict(X_test)` | Do not re-fit on the test set |
| Inference | Usually no | `.predict(X_new)` | Do not silently change feature meaning/order |

### 20.1 Basic Example — Predict After Fitting

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=1, random_state=0)
model.fit([[1], [2], [8], [9]], [0, 0, 1, 1])

print(model.predict([[7]]))
```

The new observation contains one input feature, consistent with training.

### 20.2 Intermediate Example — Multiple Rows in One Call

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=1, random_state=0)
model.fit([[1], [2], [8], [9]], [0, 0, 1, 1])

new_rows = [[1.5], [7.5], [8.5]]
print("Predictions:", model.predict(new_rows))
```

Passing several rows together is **batch inference**. There is still one predicted target per sample.

### 20.3 Advanced Example — Protect Feature Names and Order

```python
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

X_train = pd.DataFrame({
    "temperature_c": [18., 20., 23., 27., 29., 32.],
    "vibration": [1., 2., 1.5, 3.5, 4., 5.],
})
y_train = [0, 0, 0, 1, 1, 1]

model = Pipeline([
    ("scale", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000)),
]).fit(X_train, y_train)

new_rows = pd.DataFrame({
    "temperature_c": [25.0],
    "vibration": [3.2],
})
assert new_rows.columns.tolist() == X_train.columns.tolist()
print(model.predict(new_rows))
```

A DataFrame with named columns helps detect schema mismatches. A model trained on `[temperature_c, vibration]` should not receive unlabeled values in the reverse order. The assertion checks a basic shape/order contract; real applications also validate ranges, types, missing fields, and units.

---

# 21. Reproducibility and Engineering Hygiene

A reliable experiment is one you can explain and recreate. A single random seed is useful, but it is **not** a complete reproducibility strategy.

### 21.1 Basic Example — Set and Record a Split Seed

```python
RANDOM_STATE = 42
TEST_SIZE = 0.20

print("Split seed:", RANDOM_STATE)
print("Test fraction:", TEST_SIZE)
```

Named constants make the intended experimental setup visible.

### 21.2 Intermediate Example — Record Dependencies

```python
import numpy as np
import pandas as pd
import sklearn

print("NumPy:", np.__version__)
print("Pandas:", pd.__version__)
print("scikit-learn:", sklearn.__version__)
```

Data versions, package versions, model parameters, and split design can affect results. Record them alongside the model experiment.

### 21.3 Advanced Example — Separate Configuration, Construction, and Execution

```python
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def make_classifier():
    """Return a fresh, unfitted numerical classification pipeline."""
    return Pipeline([
        ("scale", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=1000)),
    ])

model_a = make_classifier()
model_b = make_classifier()
print(model_a is model_b)  # False: independent estimator objects
```

Keeping model construction in a function reduces the chance of accidentally reusing an already-fitted object in an unrelated experiment. Later, Week 12 will add tests, dependency management, logging, and more formal project structure.

---

# 22. Integrated AI-Oriented Example — Equipment Inspection Workflow

This end-to-end example brings the ideas together: labeled tabular data, held-out splitting, a baseline, numeric/categorical preprocessing, a classifier, and inference on new records.

**Scenario:** A hypothetical maintenance system receives a machine type, temperature, and vibration reading and predicts whether an inspection is needed (`1`) or not (`0`). The dataset below is **synthetic and deliberately small**. It is appropriate for learning APIs, not for real maintenance decisions.

## 22.1 Input Data and Target

```python
import numpy as np
import pandas as pd

records = pd.DataFrame({
    "machine_type": ["fan", "pump", "fan", "pump", "fan", "pump",
                     "fan", "pump", "fan", "pump", "fan", "pump",
                     "fan", "pump", "fan", "pump", "fan", "pump",
                     "fan", "pump", "fan", "pump", "fan", "pump"],
    "temperature_c": [18, 21, 19, 22, 23, 24, 20, 25, 22, 26, 21, 23,
                      29, 31, 27, 32, 30, 34, 28, 33, 31, 35, 29, 36],
    "vibration": [1.0, 1.4, 1.2, 1.7, 1.8, 2.1, 1.6, 2.4, 1.7, 2.6, 1.5, 2.0,
                  3.2, 3.8, 3.0, 4.0, 3.5, 4.4, 3.1, 4.2, 3.6, 4.8, 3.3, 5.0],
    "needs_inspection": [0] * 12 + [1] * 12,
})

# Two missing values demonstrate fitted imputation.
records.loc[3, "temperature_c"] = np.nan
records.loc[18, "vibration"] = np.nan

FEATURE_COLUMNS = ["machine_type", "temperature_c", "vibration"]
TARGET_COLUMN = "needs_inspection"

X = records[FEATURE_COLUMNS]
y = records[TARGET_COLUMN]

print("Samples:", len(records))
print("Missing feature values:\n", X.isna().sum())
print("Target counts:\n", y.value_counts().sort_index())
```

This is a *binary classification* task. The target is never included in `FEATURE_COLUMNS`. During inference, target values will not be present.

## 22.2 Separate Training and Test Records

```python
from sklearn.model_selection import train_test_split

RANDOM_STATE = 42
TEST_SIZE = 0.25

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE,
    stratify=y,
)

print("Training rows:", len(X_train))
print("Test rows:", len(X_test))
```

Expected row counts:

```text
Training rows: 18
Test rows: 6
```

Because there are enough examples of both classes, stratification can place both classes in the two subsets.

## 22.3 Establish a Majority-Class Baseline

```python
from sklearn.dummy import DummyClassifier

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

baseline_predictions = baseline.predict(X_test)
print("Baseline predictions:", baseline_predictions)
print("Baseline accuracy:", baseline.score(X_test, y_test))
```

This is the reference result our more elaborate workflow should be compared with. A baseline is *not* a trained feature-based classifier just because its API includes `.fit()`.

## 22.4 Build the Preprocessing and Estimator Pipeline

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

numeric_columns = ["temperature_c", "vibration"]
category_columns = ["machine_type"]

numeric_pipeline = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
])

category_pipeline = Pipeline([
    ("impute", SimpleImputer(strategy="most_frequent")),
    ("encode", OneHotEncoder(handle_unknown="ignore")),
])

preprocess = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_columns),
    ("category", category_pipeline, category_columns),
])

model = Pipeline([
    ("prepare", preprocess),
    ("classifier", LogisticRegression(max_iter=1000)),
])

print(model)
```

The preprocessing steps live *inside* the pipeline. The numeric and categorical paths are different because their meanings are different.

## 22.5 Fit on the Training Subset

```python
model.fit(X_train, y_train)
print("Classes:", model.named_steps["classifier"].classes_)
```

Fitting learns imputation values, scaling statistics, category encodings, and model parameters **from `X_train` and `y_train` only**.

## 22.6 Inspect Held-Out Predictions

```python
from sklearn.metrics import accuracy_score

predictions = model.predict(X_test)

comparison = pd.DataFrame({
    "actual": y_test.to_numpy(),
    "predicted": predictions,
})
print(comparison.head())
print("Held-out accuracy:", round(accuracy_score(y_test, predictions), 3))
```

This is a **sanity check**, not a claim of field performance. The test subset contains only six rows, so its score is highly unstable. The data were artificially constructed, and performance may be inflated by how clear the synthetic pattern is. In Week 11, we will learn stronger evaluation designs and metrics.

## 22.7 Predict for New Readings

```python
new_readings = pd.DataFrame({
    "machine_type": ["fan", "pump", "new_device_type"],
    "temperature_c": [20.0, 33.0, 27.0],
    "vibration": [1.5, 4.1, 3.1],
})

new_readings = new_readings[FEATURE_COLUMNS]
new_predictions = model.predict(new_readings)

for reading, prediction in zip(new_readings.to_dict("records"), new_predictions):
    print(reading, "->", "inspect" if prediction == 1 else "normal")
```

Notice that `new_readings` has exactly the same **input columns** as the training table but no target column. The novel machine type does not crash the encoder because `handle_unknown="ignore"` was configured. However, unknown categories still deserve monitoring; successful execution does not guarantee meaningful prediction for a previously unseen device.

## 22.8 What This Example Demonstrates—and What It Does Not

| Demonstrates | Does **not** demonstrate |
| --- | --- |
| Define `X` and `y` | A validated maintenance model |
| Split held-out records | Reliable performance estimate from six tests |
| Train a baseline | Fair comparison across many models |
| Fit imputation/scaling on training data | That imputation is always the best choice |
| Handle numeric and categorical fields | Generalization to all equipment types |
| Predict new observations | Deployment, monitoring, or automated decisions |

**Week 10's main accomplishment is the *workflow*, not a particular accuracy number.**

---

# 23. Common Mistakes and Engineering Pitfalls

## 23.1 Accidentally Including the Target in `X`

Incorrect:

```python
# X = records[["temperature_c", "needs_inspection"]]
# y = records["needs_inspection"]
```

The target is already the answer. A model trained with it can appear nearly perfect without learning useful input–outcome relationships.

## 23.2 Training and Testing on the Same Records

```python
# model.fit(X, y)
# model.score(X, y)  # Training score is NOT an unbiased test result
```

A training score can be useful for debugging, but not for estimating generalization alone.

## 23.3 Fitting a Scaler or Imputer Before Splitting

Do not learn preprocessing statistics using test records. **Split first and fit preprocessing on training data**—ideally inside a pipeline.

## 23.4 Re-fitting a Transformer on New Data

```python
# Wrong at inference: scaler.fit_transform(X_new)
# Correct:          scaler.transform(X_new)
```

Re-fitting changes the meaning of the features seen by the trained model.

## 23.5 Confusing a Classification Probability With a Guarantee

A value from `predict_proba` is a model output, not a promise of truth. Probability quality and calibration need separate assessment, beyond this week's scope.

## 23.6 Using `.score()` Without Knowing Its Meaning

Classification estimators typically report accuracy; many regressors report R². Use a metric appropriate to the task and risks.

## 23.7 Ignoring Class Imbalance

High accuracy can hide failure on a minority but important class. Inspect class counts and always compare with a baseline.

## 23.8 Inconsistent Feature Names or Order

A model trained on `temperature_c` and `vibration` must receive those same meanings at inference time. A swapped column can yield nonsense without an obvious crash in unlabeled arrays.

## 23.9 Feeding Raw Categories Into a Numeric Model

Many estimators cannot directly process strings. Use an appropriate encoder and ensure it is fitted on training data only.

## 23.10 Treating Missing Values as Harmless

Not every estimator accepts missing values; imputation may lose information. Understand why data are missing and verify the pipeline's behavior.

## 23.11 Comparing Models Under Different Splits

If two models use different records or different data-cleaning decisions, the scores may not be directly comparable. More rigorous comparison procedures follow in Week 11.

## 23.12 Assuming a Random Split Is Always Safe

Time dependence, repeated entities, near-duplicate records, and related groups can make random row splitting misleading.

## 23.13 Mistaking a Small Synthetic Demo for Real Evidence

The integrated example is for understanding the **API and flow**. Small, artificially separable records should never justify real-world automation or high-stakes decisions.

## 23.14 Assuming Every Algorithm Needs the Same Scaling

Distance-based and many linear models often benefit from scaling; tree-based models commonly do not require it in the same way. Choose preprocessing based on the features and algorithm, not habit.

---

# 24. A Practical Mental Model for a scikit-learn Workflow

Before writing code, answer these questions in order:

| Stage | Question | Typical artifact |
| --- | --- | --- |
| Define problem | What target should we predict? | Target definition |
| Define inputs | What will be known at prediction time? | Feature list |
| Inspect | What types, missing values, and categories exist? | Data audit |
| Split | What records must remain unseen during fitting? | `X_train`, `X_test`, `y_train`, `y_test` |
| Baseline | What is a simple reference predictor? | `DummyClassifier` / `DummyRegressor` |
| Preprocess | What must be learned from training data? | Imputer, scaler, encoder |
| Train | Which estimator should learn the relationship? | Fitted `Pipeline` |
| Check | Does it improve over baseline on held-out records? | Initial comparison |
| Infer | Does a new row satisfy the input contract? | `model.predict(X_new)` |
| Record | Can someone reproduce this experiment? | Seeds, parameters, data and package versions |

> A model is not a workflow until its training-time transformations can also be applied correctly at inference time.

---

# 25. Thinking Like an AI Engineer

### Define a Meaningful Prediction Problem

Do not start with an algorithm name. Define the prediction target, unit of observation, allowed inputs, and context of use.

### Prefer Baselines Before Complexity

A basic classifier or regressor gives a reference. A more complex model is useful only if it improves the properties the application actually cares about.

### Treat the Data Split as Part of the Specification

A test set should reflect the situation the model will face. Avoid using future information or duplicated/group-related observations in a way that compromises this separation.

### Make Preprocessing Repeatable

A fitted pipeline can apply the same transformations to training, test, and inference data. The pipeline is not merely a convenience; it reduces a common class of engineering mistakes.

### Check More Than Whether the Program Runs

A pipeline may execute successfully while its features are meaningless, labels leak the outcome, or results fail to generalize. Data validity, target definition, and evaluation design all matter.

---

# 26. Terminology You Should Be Comfortable Using

| Term | Working meaning |
| --- | --- |
| Sample / observation | One row describing an item or event |
| Feature | An input variable used for prediction |
| Target / label | The known outcome used for supervised training |
| Classification | Predict a category |
| Regression | Predict a number |
| Fitting | Learn parameters or preprocessing statistics from data |
| Inference | Predict on previously unseen input records |
| Baseline | A simple model used as a reference |
| Train/test split | Separate data for fitting and an initial held-out check |
| Stratification | Split while approximately preserving class proportions |
| Estimator | A scikit-learn object supporting `fit` |
| Transformer | An object that learns/applies a data transformation |
| Pipeline | Ordered sequence of transformations and a final estimator |
| Data leakage | Using information during fitting that should not be available there |
| Reproducibility | Ability to recreate a result from recorded data, settings, and environment |

---

# 27. Responsible Use of AI Tools

AI assistants can be used to **explain concepts, help inspect errors, and review reasoning**, not to replace understanding.

Useful study prompts:

- “Explain why `X` is two-dimensional and `y` is one-dimensional; do not write my entire solution.”
- “Show which feature in this example leaks the target, and explain why.”
- “Explain how a `DummyClassifier` provides context for a model's score.”
- “Trace `.fit()`, `.transform()`, and `.predict()` through this pipeline.”
- “Help me identify whether my code fitted preprocessing on the test data.”
- “Explain why I might stratify a classification split and when it can fail.”
- “Review my inference column schema without implementing the full project.”
- “Suggest sanity checks that show a pipeline can handle missing values and unseen categories.”

**Verification matters:** Run code, inspect shapes, question unusually high scores, confirm the target has not leaked into inputs, and explain every step you submit. Never upload real sensitive student, patient, employee, or customer data to a tool without proper authorization and safeguards.

---

# 28. Self-Check Questions

Try answering from memory; then revisit the example that addresses your uncertainty.

1. What does supervised learning require in the training data?
2. What is the difference between a feature and a target?
3. Why must a target not be part of `X`?
4. What determines whether a task is classification or regression?
5. Why does a tabular model usually expect a two-dimensional `X`?
6. What are the shapes of `X` and `y` when there are 100 records and 5 features?
7. What does `train_test_split` return, and why four arrays/objects?
8. What does `test_size=0.2` mean?
9. What is the purpose of `random_state`?
10. When could `stratify=y` be useful?
11. Why can stratification fail on a tiny dataset?
12. When might a chronological or group-aware split be preferable?
13. What problem does `DummyClassifier` help us identify?
14. What does `DummyRegressor(strategy="mean")` predict?
15. What is the meaning of `.fit()`?
16. What is the meaning of `.predict()`?
17. What distinguishes estimator parameters from learned attributes ending with `_`?
18. Why does `.score()` mean different things for classifiers and regressors?
19. Why is a high classification accuracy not always impressive?
20. What is a transformation that does *not* need fitted statistics?
21. Which operations need training-derived statistics or categories?
22. Why should you split before fitting a scaler or imputer?
23. What does `fit_transform` do for a transformer?
24. Why call only `transform` on held-out or new data?
25. What is the purpose of `Pipeline`?
26. What does a pipeline do before calling its final estimator during `.predict()`?
27. Why can raw strings be problematic for numerical estimators?
28. What does `OneHotEncoder` produce?
29. Why might `handle_unknown="ignore"` be useful?
30. What does `ColumnTransformer` add to the workflow?
31. Why might numeric and categorical columns need different imputation?
32. What is the difference between training and inference?
33. Why should inference use the same feature names and units as training?
34. Why is a six-row test set an unstable basis for broad conclusions?
35. Which settings and artifacts would you record to reproduce an experiment?
36. What are at least three ways a model can appear successful while being unreliable?

---

# 29. Official Learning Resources

These resources expand the material taught here. Refer to the **stable** documentation for the installed scikit-learn version when APIs differ.

1. **scikit-learn — Getting Started**  
   https://scikit-learn.org/stable/getting_started.html  
   Core `fit`/`predict` conventions, data representation, preprocessing, and basic pipelines.

2. **`train_test_split` API Reference**  
   https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html  
   Learn `test_size`, `random_state`, `shuffle`, and `stratify`.

3. **Pipelines and Composite Estimators**  
   https://scikit-learn.org/stable/modules/compose.html  
   Understand `Pipeline` and `ColumnTransformer`.

4. **Common Pitfalls and Recommended Practices**  
   https://scikit-learn.org/stable/common_pitfalls.html  
   Focus on inconsistent preprocessing and data leakage.

5. **Preprocessing Data**  
   https://scikit-learn.org/stable/modules/preprocessing.html  
   See feature scaling and categorical encoding.

6. **Dummy Estimators**  
   https://scikit-learn.org/stable/modules/model_evaluation.html#dummy-estimators  
   Understand simple reference predictors for classification and regression.

7. **Pandas — Getting Started**  
   https://pandas.pydata.org/docs/getting_started/index.html  
   Review selecting columns, inspecting missingness, and handling tabular input.

**Suggested study sequence:** `X/y` → split → baseline → `fit/predict` → preprocessing → `Pipeline` → `ColumnTransformer` → inference.

---

# 30. Looking Ahead

**Week 11 — Model Evaluation & Validation** takes the next step. Once a model can train and predict, we must assess whether its performance is reliable and useful.

We will study:

- classification and regression metrics in greater depth
- overfitting and underfitting
- more careful diagnosis of data leakage
- cross-validation
- feature engineering and feature selection
- principled comparison of model candidates

The Week 10 lecture establishes the **first correct workflow**. Week 11 examines **how to evaluate that workflow responsibly**.

---

## Week 10 Key Message

> **A machine-learning model is not just an algorithm. It is a repeatable process for defining inputs and targets, separating data, establishing a baseline, fitting preprocessing and a model safely, and predicting on new records.**

A small, clear pipeline that respects these boundaries is a stronger foundation for AI engineering than an impressive-looking score from an unreliable experiment.
