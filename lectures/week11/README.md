# AI-216: Programming for Artificial Intelligence

## Week 11 Lecture Handout — Model Evaluation & Validation

**Semester:** Fall 2026  
**Week:** 11  
**Theme:** From a trained model to trustworthy evidence about how it will perform on unseen data

---

## 1. Why Week 11 Matters

In Week 10, we learned how to build a machine-learning workflow with scikit-learn: define features and a target, split the data, establish a baseline, preprocess data, train an estimator, and make predictions.

However, **a model that runs successfully is not necessarily a useful model**. A model can achieve a high training score by memorizing examples. It can appear accurate because one class is much more common than another. It can also receive information during training that would not be available when a real prediction is made.

Week 11 asks a more important question:

> **What evidence do we have that this model will perform well on new data, under the conditions in which it will actually be used?**

This week connects model evaluation, validation, and feature decisions:

```text
Week 10: Build a reproducible ML workflow
                  ↓
Define the prediction task and the cost of mistakes
                  ↓
Choose metrics that reflect the task
                  ↓
Check generalization: underfitting or overfitting?
                  ↓
Prevent leakage and choose a valid split strategy
                  ↓
Use cross-validation for a more stable estimate
                  ↓
Engineer and select features without contaminating evaluation
                  ↓
Compare candidate models fairly
                  ↓
Keep a final test set for one last evaluation
```

A single score is not a complete evaluation. We need to understand **what the metric measures, which observations were used to calculate it, how the data was split, and what kinds of mistakes remain possible**.

**Connection to the course:** Week 8 introduced data quality, preprocessing, and EDA. Week 10 introduced model training with scikit-learn. Week 11 builds on both by teaching how to evaluate models without accidentally giving them information from the data they are supposed to predict.

---

## 2. Week 11 Learning Outcomes

By the end of this lecture, you should be able to:

1. Explain why training performance is not a reliable estimate of performance on unseen data.
2. Select suitable evaluation metrics for classification and regression tasks.
3. Interpret a confusion matrix and explain accuracy, precision, recall, specificity, F1, and ROC-AUC.
4. Interpret MAE, MSE, RMSE, and R² for regression.
5. Recognize symptoms of underfitting and overfitting.
6. Identify preprocessing, target, temporal, and group leakage.
7. Choose an appropriate train/test split and cross-validation strategy.
8. Use scikit-learn cross-validation tools to evaluate candidate models.
9. Explain how feature engineering and feature selection affect model quality.
10. Compare models fairly using the same data partitions and a task-appropriate metric.
11. Communicate model results with limitations and evidence rather than relying on one attractive number.

### Tools used in this lecture

```python
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    cross_val_score,
    cross_validate,
    StratifiedKFold,
    KFold,
    GroupKFold,
    TimeSeriesSplit,
    learning_curve,
)
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    average_precision_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.inspection import permutation_importance
```

The examples use familiar Python, NumPy, Pandas, and scikit-learn APIs. Import only the tools needed by the example you are running.

---

## 3. What Does Model Evaluation Actually Measure?

A supervised model learns a relationship between input features `X` and a target `y`. Evaluation checks how well the fitted model predicts targets for observations that were not used to fit it.

### 3.1 Training, validation, and test data

| Dataset | Purpose | May it be used to fit model parameters? | May it guide model choices? |
|---|---|---:|---:|
| Training set | Learn model parameters and preprocessing values | Yes | Yes, through training procedures |
| Validation data / CV folds | Compare models, features, thresholds, or settings | Each fold's training portion only | Yes |
| Final test set | Estimate final performance after decisions are complete | No | No; do not repeatedly tune against it |

The names can be confusing. In cross-validation, each fold temporarily acts as validation data. The final test set remains separate until the end.

### 3.2 Basic Example — Fit on Training Data, Evaluate on Held-Out Data

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

iris = load_iris(as_frame=True)
X = iris.data
y = iris.target

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y,
)

model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

predictions = model.predict(X_test)
print("Test accuracy:", accuracy_score(y_test, predictions))
```

**Explanation:**

- `X_train` and `y_train` are used to learn the decision tree.
- `X_test` is not passed to `fit()`.
- `y_test` is used only to compare the predictions with the correct answers.
- `stratify=y` helps preserve class proportions in both subsets.
- `random_state=42` makes the split repeatable; it does not make the model inherently better.

The test score estimates performance for data resembling the test observations and the way they were sampled. It does not guarantee performance in every future environment.

### 3.3 Intermediate Example — Why Scoring the Training Set Is Not Enough

```python
from sklearn.metrics import accuracy_score

train_predictions = model.predict(X_train)
test_predictions = model.predict(X_test)

print("Training accuracy:", accuracy_score(y_train, train_predictions))
print("Test accuracy:", accuracy_score(y_test, test_predictions))
```

A much higher training score than test score can indicate overfitting. A small difference is encouraging, but it does not prove that the model is suitable. Both scores may be poor, the test set may be too small, or the test set may not represent future data.

### 3.4 Advanced Example — Keep the Test Set Out of Model Selection

Imagine evaluating five classifiers and trying ten feature combinations. If you repeatedly inspect the same test score and keep the combination with the highest score, you have indirectly used the test set to make decisions. The test set is no longer an independent final check.

A better sequence is:

1. Split off a final test set once.
2. Use training data and cross-validation to compare candidate models and features.
3. Choose the workflow using the validation evidence.
4. Fit the chosen workflow on all available training data.
5. Evaluate it once on the untouched test set.
6. Report the metric, split strategy, sample counts, and limitations.

**Key distinction:** Validation helps us make decisions. The final test set helps us estimate how the selected workflow performs after those decisions are complete.

---

## 4. Choose the Metric Before Looking for the Best Score

A metric is a measurement rule. It describes one aspect of prediction quality; it does not decide whether the model is appropriate for a real task.

Before selecting a metric, ask:

- What exactly is being predicted?
- Which class or outcome is important?
- Are false positives or false negatives more costly?
- Are target classes balanced?
- Does the task need a numerical estimate or a ranked probability?
- What level of error is acceptable in the units of the problem?
- Will the metric be meaningful for the people affected by the prediction?

### 4.1 Basic Example — Two Tasks Need Different Metrics

**Task A: Predict whether a routine image is correctly labeled.** If the classes are balanced and both kinds of mistake have similar cost, accuracy may be a useful first metric.

**Task B: Flag a rare equipment fault before it causes a safety incident.** A model that predicts “no fault” for every machine may achieve high accuracy if faults are rare. Recall, precision, the confusion matrix, and the operational cost of missed faults are more informative.

### 4.2 Intermediate Example — Define the Positive Class

For a binary classifier, decide which label represents the event of interest. In an equipment example:

- `0` = no maintenance required
- `1` = maintenance required

Here, the positive class is `1`. Recall then answers: “Of all machines that actually required maintenance, what fraction did the model identify?”

If the positive class is reversed, the interpretation of precision and recall changes. Always document the label meaning.

### 4.3 Advanced Example — Map Metrics to Operational Consequences

| Situation | Metric(s) to examine | Why |
|---|---|---|
| Missing a positive event is costly | Recall, false-negative count | Measures how many actual positives are found |
| Unnecessary alerts are costly | Precision, false-positive count | Measures how many alerts are correct |
| Both error types matter | F1, balanced accuracy, confusion matrix | Shows a trade-off rather than one class dominating |
| Ranking cases for human review | ROC-AUC or average precision | Evaluates ranking across score thresholds |
| Predicting a numeric quantity | MAE and RMSE, plus R² | Measures error size and a relative fit summary |

No metric should be chosen merely because it gives the largest number. A score of `0.92` is not automatically better than `0.81` if the metrics, data splits, or business consequences differ.

---

## 5. Classification Metrics: Understand the Confusion Matrix

A confusion matrix compares actual labels with predicted labels. For binary classification, using label order `[0, 1]`:

| | Predicted 0 | Predicted 1 |
|---|---:|---:|
| Actual 0 | True Negative (TN) | False Positive (FP) |
| Actual 1 | False Negative (FN) | True Positive (TP) |

- **True positive:** the positive event occurred and the model predicted positive.
- **True negative:** the negative event occurred and the model predicted negative.
- **False positive:** the model raised an alert, but the event did not occur.
- **False negative:** the event occurred, but the model missed it.

### 5.1 Basic Example — Read a Confusion Matrix

```python
from sklearn.metrics import confusion_matrix

actual = [0, 0, 0, 1, 1, 1, 1, 0]
predicted = [0, 0, 1, 1, 0, 1, 1, 0]

cm = confusion_matrix(actual, predicted, labels=[0, 1])
print(cm)
```

Output:

```text
[[3 1]
 [1 3]]
```

Interpretation:

- 3 actual negatives were correctly predicted as negative.
- 1 actual negative was incorrectly flagged positive.
- 1 actual positive was missed.
- 3 actual positives were correctly identified.

The matrix contains more information than accuracy alone because it reveals the two types of error.

### 5.2 Intermediate Example — Calculate Common Classification Metrics

```python
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    balanced_accuracy_score,
)

print("Accuracy:", accuracy_score(actual, predicted))
print("Precision:", precision_score(actual, predicted, zero_division=0))
print("Recall:", recall_score(actual, predicted, zero_division=0))
print("F1:", f1_score(actual, predicted, zero_division=0))
print("Balanced accuracy:", balanced_accuracy_score(actual, predicted))
```

The metrics answer different questions:

**Accuracy**

\[
\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}
\]

The fraction of all predictions that are correct.

**Precision**

\[
\text{Precision} = \frac{TP}{TP + FP}
\]

Of all predicted positives, how many were actually positive?

**Recall (Sensitivity)**

\[
\text{Recall} = \frac{TP}{TP + FN}
\]

Of all actual positives, how many did the model find?

**Specificity**

\[
\text{Specificity} = \frac{TN}{TN + FP}
\]

Of all actual negatives, how many did the model correctly reject?

**F1 score**

\[
F1 = 2 \times \frac{\text{Precision} \times \text{Recall}}
{\text{Precision} + \text{Recall}}
\]

The harmonic mean of precision and recall. It is useful when both matter, but it does not include true negatives directly.

**Balanced accuracy**

For binary classification, this is the average of sensitivity and specificity. It is often more informative than ordinary accuracy when class frequencies are uneven.

### 5.3 Advanced Example — Why Accuracy Can Be Misleading

Suppose a dataset contains 1,000 machine inspections:

- 980 inspections do not require maintenance.
- 20 inspections do require maintenance.

A model predicts “no maintenance” for every inspection.

```python
from sklearn.metrics import accuracy_score, recall_score, balanced_accuracy_score

actual = [0] * 980 + [1] * 20
always_negative = [0] * 1000

print("Accuracy:", accuracy_score(actual, always_negative))
print("Positive-class recall:", recall_score(actual, always_negative, zero_division=0))
print("Balanced accuracy:", balanced_accuracy_score(actual, always_negative))
```

Output:

```text
Accuracy: 0.98
Positive-class recall: 0.0
Balanced accuracy: 0.5
```

The accuracy appears excellent, but the model misses every maintenance case. This is why class distribution and the cost of false negatives must be considered.

For a fuller report:

```python
from sklearn.metrics import classification_report

print(classification_report(actual, always_negative, zero_division=0))
```

`classification_report` displays precision, recall, F1, and support for each class. Support is the number of true observations in that class. In a multiclass problem, inspect per-class values and choose an averaging strategy deliberately rather than accepting a default without understanding it:

- **Macro average:** calculate the metric for each class and give every class equal weight.
- **Weighted average:** calculate the metric for each class and weight it by that class's support.
- **Micro average:** aggregate the underlying true/false positive and negative counts before calculating the metric. In ordinary single-label multiclass classification, micro precision, recall, and F1 are equal to accuracy.

---

## 6. Prediction Scores, Decision Thresholds, and Trade-offs

Many classifiers can produce a probability or decision score. `predict()` converts that score into a class using a decision rule. For many binary probabilistic classifiers, the default threshold is `0.5`, but this is a convention—not a universal optimum.

### 6.1 Basic Example — Convert a Probability to a Class

```python
probabilities = np.array([0.12, 0.48, 0.67, 0.91])

predicted_at_half = (probabilities >= 0.50).astype(int)
print(predicted_at_half)
```

Output:

```text
[0 0 1 1]
```

A value exactly equal to the threshold is classified as positive because the comparison uses `>=`.

### 6.2 Intermediate Example — Lower the Threshold to Find More Positives

```python
predicted_at_30 = (probabilities >= 0.30).astype(int)
print(predicted_at_30)
```

Output:

```text
[0 1 1 1]
```

The second observation changes from negative to positive. Lowering a threshold often increases recall, but can also increase false positives and reduce precision. The actual change depends on the data and score distribution.

### 6.3 Advanced Example — Choose a Threshold on Validation Data

A threshold should be selected using training/validation data—not by repeatedly trying thresholds on the final test set.

```python
from sklearn.metrics import precision_recall_curve

# Fit a probabilistic classifier using training data only.
# model.fit(X_train, y_train)

# Use a validation set that was not used to fit the model.
# validation_probabilities = model.predict_proba(X_validation)[:, 1]
# precision, recall, thresholds = precision_recall_curve(
#     y_validation, validation_probabilities
# )

# Example policy: find thresholds whose validation recall is at least 0.90.
# eligible = np.where(recall[:-1] >= 0.90)[0]
# if len(eligible) == 0:
#     raise ValueError("No threshold meets the required recall")
# chosen_index = eligible[np.argmax(precision[eligible])]
# chosen_threshold = thresholds[chosen_index]
```

This example is a template: replace the comments with a fitted model and a genuine validation set. The final test set remains untouched until the threshold and other choices are fixed.

**Important:** A threshold policy should reflect the actual costs and capacity constraints. For example, a maintenance team may be able to inspect only 30 machines per day. Maximizing recall without considering alert volume may produce an unusable queue.

---

## 7. ROC-AUC and Precision-Recall Evaluation

Accuracy, precision, recall, and F1 are calculated from class predictions. ROC-AUC and average precision use model scores, allowing evaluation across multiple thresholds.

### 7.1 Basic Example — ROC-AUC Uses Scores, Not Just Class Labels

```python
from sklearn.metrics import roc_auc_score

actual = [0, 0, 1, 1]
probability_of_positive = [0.10, 0.40, 0.35, 0.90]

print("ROC-AUC:", roc_auc_score(actual, probability_of_positive))
```

ROC-AUC measures how well the model ranks positive observations above negative observations across possible thresholds. It is not the same as accuracy and does not tell us which threshold to deploy.

### 7.2 Intermediate Example — Average Precision for an Imbalanced Problem

```python
from sklearn.metrics import average_precision_score

actual = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1]
scores = [0.05, 0.10, 0.20, 0.15, 0.80, 0.30, 0.65, 0.12, 0.18, 0.55]

print("Average precision:", average_precision_score(actual, scores))
```

Average precision summarizes the precision-recall curve. It is often useful when the positive class is rare and the quality of positive predictions matters.

### 7.3 Advanced Example — Do Not Treat AUC as a Complete Deployment Evaluation

A model can have a good ROC-AUC but still produce too many false alerts at the threshold used in production. It can also rank cases correctly without producing well-calibrated probabilities.

Use a combination of evidence:

- ROC-AUC or average precision for ranking performance.
- Precision, recall, and a confusion matrix at the chosen threshold.
- Calibration checks if probabilities will be interpreted as risk estimates.
- Operational measures such as alerts per day, review capacity, or cost per missed event.

**Rule:** AUC evaluates ranking; threshold metrics evaluate a particular decision rule; calibration evaluates whether predicted probabilities correspond to observed frequencies.

---

## 8. Regression Metrics: Measure the Size of Numerical Errors

Regression predicts a numerical target such as energy use, delivery time, temperature, or equipment lifetime. The predicted value is compared with the actual value using residuals:

\[
\text{Residual} = y_{true} - y_{predicted}
\]

### 8.1 Basic Example — MAE, MSE, RMSE, and R²

```python
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    root_mean_squared_error,
    r2_score,
)

actual = np.array([100, 120, 130, 150])
predicted = np.array([110, 115, 125, 160])

print("MAE:", mean_absolute_error(actual, predicted))
print("MSE:", mean_squared_error(actual, predicted))
print("RMSE:", root_mean_squared_error(actual, predicted))
print("R2:", r2_score(actual, predicted))
```

Interpretation:

- **MAE (Mean Absolute Error):** average absolute error, in the same units as the target.
- **MSE (Mean Squared Error):** average squared error; large errors receive a stronger penalty.
- **RMSE (Root Mean Squared Error):** square root of MSE, in the target's units, with extra sensitivity to large errors.
- **R² (coefficient of determination):** compares the model's squared error with a constant-mean prediction baseline. It can be negative when the model performs worse than that baseline on the evaluated data.

For the example, MAE is 7.5 units. A lower MAE or RMSE is better; a higher R² is generally better. R² is not a percentage of predictions that are correct.

### 8.2 Intermediate Example — One Large Error Changes RMSE More Than MAE

```python
actual = np.array([10, 10, 10, 10, 10])
prediction_a = np.array([9, 11, 10, 10, 10])
prediction_b = np.array([10, 10, 10, 10, 18])

for name, prediction in [("A", prediction_a), ("B", prediction_b)]:
    print(
        name,
        "MAE:", mean_absolute_error(actual, prediction),
        "RMSE:", root_mean_squared_error(actual, prediction),
    )
```

Model B has one much larger error. RMSE penalizes that error more strongly than MAE. If rare large mistakes are especially harmful, RMSE can reveal a problem that MAE may make look less severe.

### 8.3 Advanced Example — MAPE Has Important Limitations

Mean Absolute Percentage Error (MAPE) expresses errors as percentages. It can be difficult to interpret when actual values are zero or close to zero, and it may overweight errors for small actual values.

```python
from sklearn.metrics import mean_absolute_percentage_error

actual = np.array([0.0, 10.0, 100.0])
predicted = np.array([1.0, 12.0, 90.0])

print(mean_absolute_percentage_error(actual, predicted))
```

The result can be extremely large because the first actual value is zero. Do not choose MAPE automatically. Check whether the target can be zero, whether percentage error is meaningful, and whether the metric reflects the real cost of mistakes.

For a practical regression report, include at least one error metric in the target's units (often MAE or RMSE), explain R² if used, and inspect large residuals rather than reporting only an average.

---

## 9. Underfitting and Overfitting

A model should learn meaningful patterns without memorizing random details of the training observations.

**Underfitting** occurs when the model is too simple, too constrained, or insufficiently trained to capture important patterns. It performs poorly on training data and usually also performs poorly on validation data.

**Overfitting** occurs when the model learns patterns specific to the training observations, including noise. It performs very well on training data but noticeably worse on validation or test data.

| Pattern | Training performance | Validation performance | Possible interpretation |
|---|---|---|---|
| Both poor | Poor | Poor | Underfitting, weak features, noisy data, or unsuitable model |
| Train much better | Strong | Weak | Overfitting or a data-distribution problem |
| Both strong and similar | Strong | Strong | Encouraging generalization evidence; still check split validity and test data |
| Validation varies widely | Variable | Unstable across folds | Small dataset, unstable model, groups, or distribution differences |

### 9.1 Basic Example — Read the Learning Pattern

Suppose three experiments produce these scores:

| Model | Training accuracy | Validation accuracy |
|---|---:|---:|
| A | 0.62 | 0.60 |
| B | 0.98 | 0.78 |
| C | 0.88 | 0.85 |

- Model A may be underfitting: both scores are low.
- Model B may be overfitting: the training score is very high but validation is much lower.
- Model C has a smaller gap and stronger validation performance in this example.

This table is illustrative, not a universal threshold. A score gap must be interpreted with the task, data size, and split strategy in mind.

### 9.2 Intermediate Example — Compare Training and Cross-Validation Scores

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

for depth in [1, 3, None]:
    candidate = DecisionTreeClassifier(max_depth=depth, random_state=42)
    result = cross_validate(
        candidate,
        X,
        y,
        cv=cv,
        scoring="accuracy",
        return_train_score=True,
    )
    print(
        "depth=", depth,
        "train mean=", round(result["train_score"].mean(), 3),
        "validation mean=", round(result["test_score"].mean(), 3),
    )
```

A shallow tree may underfit. An unrestricted tree may fit training observations very closely and show a larger training-validation gap. The cross-validation results help assess whether additional complexity improves validation performance.

### 9.3 Advanced Example — Learning Curves Show the Effect of More Training Data

A learning curve compares training and validation performance as the amount of training data increases.

```python
from sklearn.model_selection import learning_curve, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
model = DecisionTreeClassifier(max_depth=None, random_state=42)

sizes, train_scores, validation_scores = learning_curve(
    model,
    X,
    y,
    cv=cv,
    scoring="accuracy",
    train_sizes=np.linspace(0.2, 1.0, 5),
    n_jobs=-1,
)

print("Training means:", train_scores.mean(axis=1))
print("Validation means:", validation_scores.mean(axis=1))
```

How to interpret the pattern:

- If training and validation scores are both low and close, the model may be underfitting.
- If training is high and validation is much lower, the model may be overfitting.
- If validation performance improves as more data is added, collecting more representative data may help.
- If validation performance plateaus, more data alone may not solve the problem; features, model assumptions, label quality, or the task definition may need attention.

A learning curve is diagnostic evidence, not a guarantee that adding data will improve every model.

---

## 10. Controlling Model Complexity and Improving Generalization

When a model underfits, it may need more expressive features or a more flexible algorithm. When it overfits, possible responses include simplifying the model, regularization, better feature selection, more representative data, or a more realistic validation strategy.

### 10.1 Basic Example — Limit a Decision Tree

```python
from sklearn.tree import DecisionTreeClassifier

small_tree = DecisionTreeClassifier(max_depth=3, random_state=42)
large_tree = DecisionTreeClassifier(max_depth=None, random_state=42)
```

`max_depth=3` limits how many decision levels the tree can learn. An unrestricted tree can create more detailed rules. More complexity is not automatically better.

### 10.2 Intermediate Example — Regularization in Logistic Regression

```python
from sklearn.linear_model import LogisticRegression

stronger_regularization = LogisticRegression(C=0.1, max_iter=1000)
weaker_regularization = LogisticRegression(C=10.0, max_iter=1000)
```

For scikit-learn's logistic regression, smaller `C` means stronger regularization, while larger `C` means weaker regularization. The best setting depends on the data and should be selected with validation—not by inspecting the final test score.

### 10.3 Advanced Example — Tune Inside a Cross-Validation Procedure

```python
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

workflow = Pipeline([
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000)),
])

parameter_grid = {
    "model__C": [0.01, 0.1, 1.0, 10.0],
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
search = GridSearchCV(
    workflow,
    param_grid=parameter_grid,
    scoring="f1",
    cv=cv,
    refit=True,
)

# In a proper final workflow, pass only the training portion here.
# search.fit(X_train, y_train)
# print(search.best_params_)
# print(search.best_score_)
```

`GridSearchCV` evaluates parameter combinations using cross-validation and refits the selected workflow on the data passed to `fit()`. The test set must remain outside this search. When an unbiased estimate of the entire tuning procedure is required, nested cross-validation uses an outer loop for evaluation and an inner loop for tuning. Nested CV is more computationally expensive and is an advanced evaluation design.

---

## 11. Data Leakage: When Evaluation Receives Unfair Information

**Data leakage** occurs when information that would not be available at prediction time influences model training or evaluation. Leakage often creates unrealistically strong validation results and poor real-world performance.

A useful rule is:

> A transformation may be applied to validation or test data, but any values or rules learned from data must be learned using only the corresponding training portion.

### 11.1 Basic Example — Scaling Before the Split Is Leakage

```python
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# Incorrect: the scaler learns the mean and standard deviation
# from all observations, including the held-out test data.
# scaler = StandardScaler()
# X_scaled = scaler.fit_transform(X)
# X_train_scaled = X_scaled[train_indices]
# X_test_scaled = X_scaled[test_indices]
```

The test data has influenced the preprocessing parameters. Even though the scaler does not use the target labels, information from the test feature distribution has crossed the boundary.

### 11.2 Intermediate Example — Fit on Training Data, Transform Held-Out Data

```python
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

The scaler learns its mean and standard deviation from `X_train`. The same learned values are then applied to `X_test`. Do not call `fit()` or `fit_transform()` on the test data.

### 11.3 Advanced Example — Put Preprocessing Inside a Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

numeric_workflow = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000)),
])

# cross_val_score clones and fits the complete workflow separately
# inside each training fold. Imputation and scaling are learned
# without using that fold's validation observations.
# scores = cross_val_score(numeric_workflow, X, y, cv=5, scoring="f1")
```

The pipeline is not merely a code-organization convenience. It helps keep data-dependent transformations inside the correct training boundary during cross-validation.

### 11.4 Other Important Leakage Patterns

**Target leakage:** a feature directly or indirectly reveals the answer. For example, predicting whether a customer will cancel using a field that is only filled after cancellation.

**Temporal leakage:** a feature contains information recorded after the prediction time. For example, using next week's energy consumption to predict today's energy demand.

**Group leakage:** records from the same person, machine, patient, building, or device appear in both training and validation sets when the intended task is to predict for unseen groups. The model may recognize group-specific patterns rather than learn transferable relationships.

**Preprocessing leakage:** imputing missing values, scaling, selecting features, or reducing dimensions using all rows before cross-validation.

### 11.5 Advanced Example — Ask Whether the Feature Exists at Prediction Time

Suppose we predict whether an equipment unit will fail during the next seven days. Consider these candidate features:

| Candidate feature | Available at prediction time? | Decision |
|---|---|---|
| Current vibration reading | Yes, if measured before prediction | Potentially valid |
| Days since last maintenance | Yes, if recorded before prediction | Potentially valid |
| Repair cost after a failure | No | Leakage |
| Technician diagnosis entered after inspection | Usually no | Leakage unless prediction occurs after diagnosis |
| Failure status in the next seven days | This is the target | Never a feature |

A feature is not valid merely because it exists in a CSV file. The engineer must know when and how it was generated.

---

## 12. Choose a Split Strategy That Matches How Predictions Will Be Used

Random splitting is not suitable for every dataset. The split strategy should represent the future prediction scenario.

### 12.1 Basic Example — Stratified Random Split for Classification

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)
```

Stratification helps preserve class proportions. It is useful when observations are independent and identically distributed enough for a random split to represent the intended use.

### 12.2 Intermediate Example — Group-Based Splitting

If several rows belong to the same machine, the same machine should not appear in both training and validation folds when the goal is generalization to unseen machines.

```python
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.tree import DecisionTreeClassifier

# X: feature table; y: target; machine_ids: one group identifier per row
cv = GroupKFold(n_splits=5)
model = DecisionTreeClassifier(max_depth=4, random_state=42)

# scores = cross_val_score(
#     model, X, y, groups=machine_ids, cv=cv, scoring="f1"
# )
```

`GroupKFold` keeps each group entirely in one fold. The `groups` array must have one group identifier for each row, in the same order as `X` and `y`.

### 12.3 Advanced Example — Time-Based Splitting

For forecasting or future-event prediction, training on later observations and validating on earlier observations is usually invalid. The model should train on the past and validate on later periods.

```python
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.linear_model import Ridge

# Sort the table chronologically before using TimeSeriesSplit.
# X_time and y_time must already be in time order.
time_cv = TimeSeriesSplit(n_splits=5)
regressor = Ridge()

# scores = cross_val_score(
#     regressor,
#     X_time,
#     y_time,
#     cv=time_cv,
#     scoring="neg_mean_absolute_error",
# )
```

`TimeSeriesSplit` uses earlier observations for training and later observations for validation. It does not randomly shuffle rows. Any time-based features must also be calculated using information available at each prediction time.

**Decision rule:**

- Independent records and a random future sample: random split, often stratified for classification.
- Repeated entities and unseen-entity prediction: group-based split.
- Future periods or forecasting: chronological split.
- If more than one constraint applies, use a splitter that respects the important constraints and explain its limitations.

---

## 13. Cross-Validation: Evaluate Across Multiple Splits

A single train/test split can give a result that depends heavily on which observations happened to be held out. Cross-validation (CV) repeats training and validation across several partitions.

### 13.1 Basic Example — Five-Fold Cross-Validation

In five-fold CV:

1. Divide the available training data into five folds.
2. Train on four folds and validate on the remaining fold.
3. Repeat until each fold has served as validation data once.
4. Summarize the five validation scores.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

iris = load_iris()
X = iris.data
y = iris.target

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
model = DecisionTreeClassifier(max_depth=3, random_state=42)

scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")
print("Fold scores:", scores)
print("Mean:", scores.mean())
print("Standard deviation:", scores.std())
```

For classification, `StratifiedKFold` tries to preserve class proportions in each fold. Shuffling with a fixed `random_state` makes the partition repeatable. If the data has time or group structure, do not use a random stratified split just because it is convenient.

### 13.2 Intermediate Example — Evaluate More Than One Metric

```python
from sklearn.model_selection import cross_validate, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

workflow = Pipeline([
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000)),
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
results = cross_validate(
    workflow,
    X,
    y,
    cv=cv,
    scoring={
        "accuracy": "accuracy",
        "balanced_accuracy": "balanced_accuracy",
        "f1_macro": "f1_macro",
    },
    return_train_score=True,
)

for metric in ["accuracy", "balanced_accuracy", "f1_macro"]:
    values = results[f"test_{metric}"]
    print(metric, "mean=", values.mean(), "std=", values.std())
```

`cross_validate` returns one score per fold for each requested metric. It can also return training scores, fit times, and score times. For multiclass classification, `f1_macro` computes F1 per class and averages the class scores equally. This can reveal weak performance on a smaller class.

### 13.3 Advanced Example — Cross-Validation for Groups or Time

```python
from sklearn.model_selection import GroupKFold, TimeSeriesSplit, cross_validate
from sklearn.ensemble import RandomForestClassifier

# For repeated machines or devices:
# group_cv = GroupKFold(n_splits=5)
# group_results = cross_validate(
#     RandomForestClassifier(n_estimators=200, random_state=42),
#     X, y, groups=machine_ids, cv=group_cv, scoring="f1"
# )

# For chronologically ordered records:
# time_cv = TimeSeriesSplit(n_splits=5)
# time_results = cross_validate(
#     RandomForestClassifier(n_estimators=200, random_state=42),
#     X_time, y_time, cv=time_cv, scoring="f1"
# )
```

The splitter defines what “unseen” means. A high score from random folds does not answer the same question as a high score from unseen-machine folds or future-period folds.

### 13.4 How to Read Cross-Validation Results

Suppose two candidate models produce these validation F1 scores:

| Fold | Model A | Model B |
|---|---:|---:|
| 1 | 0.82 | 0.78 |
| 2 | 0.80 | 0.81 |
| 3 | 0.83 | 0.77 |
| 4 | 0.81 | 0.82 |
| 5 | 0.82 | 0.79 |

Model A has a slightly stronger and more consistent pattern in this illustrative table. Do not focus only on the mean: inspect variability, class-level results, data volume, and whether the folds represent the intended deployment setting.

A standard deviation across folds describes variation across these particular folds; it is not automatically a formal confidence interval.

---

## 14. Cross-Validation Pitfalls and Practical Choices

### 14.1 Basic Example — Too Few Samples in a Class

If a rare class contains fewer observations than the requested number of stratified folds, it may not be possible to place that class in every fold as intended. Check class counts before choosing `n_splits`.

```python
class_counts = pd.Series(y).value_counts()
print(class_counts)
```

For stratified K-fold, choose a fold count that is compatible with the smallest class, and remember that a tiny class still produces an uncertain evaluation.

### 14.2 Intermediate Example — Do Not Shuffle Time-Ordered Data Automatically

A dataset sorted by date may contain trends, seasonal patterns, or changes in the data-generating process. Randomly mixing earlier and later observations can let the model learn from a future period while being evaluated on an earlier period. This creates an evaluation that does not match a future-prediction task.

### 14.3 Advanced Example — Keep All Learned Steps Inside Each Fold

The following workflow is safe because the imputer, scaler, and model are fitted within each fold:

```python
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold

workflow = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000)),
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
# scores = cross_val_score(workflow, X, y, cv=cv, scoring="f1")
```

Do not impute, scale, select features, or learn category mappings on the full dataset before passing the data into cross-validation. A pipeline makes the fitting boundary explicit and repeatable.

---

## 15. Comparing Models Correctly

A fair model comparison is an experiment. Candidate models should be evaluated using the same observations, the same split strategy, and the same primary metric. Otherwise, the difference may come from the evaluation setup rather than the model.

### 15.1 Basic Example — Compare Two Models on the Same Split

```python
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

candidates = {
    "tree": DecisionTreeClassifier(max_depth=3, random_state=42),
    "logistic": LogisticRegression(max_iter=1000),
}

for name, candidate in candidates.items():
    candidate.fit(X_train, y_train)
    prediction = candidate.predict(X_test)
    print(name, "F1:", f1_score(y_test, prediction, average="macro"))
```

This demonstrates a shared split, but a single split may be unstable. Also, this simple example assumes the features are already in a suitable numeric form. In a real workflow, include preprocessing in a pipeline.

### 15.2 Intermediate Example — Compare Pipelines Using Identical CV Folds

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

X, y = load_breast_cancer(return_X_y=True)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

candidates = {
    "logistic": Pipeline([
        ("scale", StandardScaler()),
        ("model", LogisticRegression(max_iter=2000)),
    ]),
    "random_forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
    ),
}

for name, candidate in candidates.items():
    result = cross_validate(
        candidate,
        X,
        y,
        cv=cv,
        scoring={"f1": "f1", "roc_auc": "roc_auc"},
    )
    print(
        name,
        "F1:", round(result["test_f1"].mean(), 3),
        "+/-", round(result["test_f1"].std(), 3),
        "ROC-AUC:", round(result["test_roc_auc"].mean(), 3),
    )
```

Both candidates use the same `cv` object, so the validation folds are aligned. The logistic regression pipeline scales its features; the random forest does not require standardization for its tree splits. The same primary metric should guide the comparison, while secondary metrics help explain the trade-offs.

### 15.3 Advanced Example — Use a Comparison Protocol

Before running experiments, write down:

1. **Prediction task:** what is the target and when is the prediction made?
2. **Evaluation population:** which observations or groups should validation represent?
3. **Split strategy:** stratified, grouped, temporal, or another justified design?
4. **Primary metric:** which measure reflects the cost of errors?
5. **Secondary metrics:** what else will be reported to avoid hiding trade-offs?
6. **Candidate workflows:** which models and preprocessing steps will be compared?
7. **Selection rule:** how will the winning candidate be selected?
8. **Final test procedure:** when will the untouched test set be evaluated?

Do not compare a model's accuracy with another model's F1 and call the larger number the winner. Do not give one model a more favorable split. Do not repeatedly alter the workflow based on the final test score.

---

## 16. Feature Engineering: Create Useful Information from Existing Data

Feature engineering transforms raw columns into representations that help a model learn relevant patterns. It should be guided by domain knowledge and by what is available at prediction time.

Feature engineering is not permission to manufacture a relationship with the target. A derived feature must be valid, available at inference time, and calculated consistently for training and new observations.

### 16.1 Basic Example — A Meaningful Transformation

Suppose equipment temperature is recorded in Celsius and the engineering team considers 75°C a reference level.

```python
readings = pd.DataFrame({
    "temperature_c": [68.0, 75.0, 82.0, 91.0]
})

readings["temperature_excess_c"] = (
    readings["temperature_c"] - 75.0
).clip(lower=0)

print(readings)
```

The new feature records only the amount above the reference level. The threshold should come from a documented engineering rule, not from repeatedly inspecting the test labels.

### 16.2 Intermediate Example — Create a Ratio Safely

```python
readings = pd.DataFrame({
    "vibration_mm_s": [2.0, 3.5, 4.0],
    "operating_hours": [1000, 2500, 0],
})

safe_hours = readings["operating_hours"].replace(0, np.nan)
readings["vibration_per_1000_hours"] = (
    readings["vibration_mm_s"] / safe_hours * 1000
)
```

The third ratio is missing because dividing by zero would not produce a meaningful rate. A missing result should be handled according to a documented rule; it should not be silently replaced with an arbitrary number.

### 16.3 Advanced Example — Extract Time Features Without Looking into the Future

```python
events = pd.DataFrame({
    "recorded_at": pd.to_datetime([
        "2026-10-01 08:00",
        "2026-10-02 21:30",
        "2026-10-03 07:15",
    ])
})

events["hour"] = events["recorded_at"].dt.hour
events["day_of_week"] = events["recorded_at"].dt.dayofweek
events["is_weekend"] = events["day_of_week"].isin([5, 6]).astype(int)
```

These features can capture daily or weekly patterns. They are valid only if the timestamp is known at the prediction time. For cyclical variables such as hour of day, sine/cosine encodings may preserve the fact that hour 23 is close to hour 0.

### 16.4 Feature Engineering Questions

Before adding a feature, ask:

- What real-world meaning does it represent?
- Can it be calculated at the moment a prediction is requested?
- Does it use the target or information recorded after the target event?
- Is the calculation consistent for training, validation, test, and production data?
- What happens when the denominator is zero, a value is missing, or a category is unknown?
- Does it duplicate another feature or encode an identifier rather than a generalizable pattern?

---

## 17. Feature Selection: Keep Useful Inputs, Remove Unhelpful Ones

Feature selection chooses a subset of input features. It can reduce noise, improve interpretability, lower computational cost, or sometimes improve generalization. It does not guarantee better performance.

Three broad families are:

| Family | How it works | Example |
|---|---|---|
| Filter methods | Score features using statistical criteria before fitting the final estimator | `SelectKBest` |
| Wrapper methods | Evaluate feature subsets by repeatedly fitting a model | Recursive Feature Elimination (RFE) |
| Embedded methods | Select features as part of model fitting | L1-regularized models, `SelectFromModel` |

### 17.1 Basic Example — Select the Best Features

```python
from sklearn.datasets import load_breast_cancer
from sklearn.feature_selection import SelectKBest, f_classif

X, y = load_breast_cancer(return_X_y=True)
selector = SelectKBest(score_func=f_classif, k=5)

# Demonstration only: fit this selector on training data in a real workflow.
X_selected = selector.fit_transform(X, y)
print("Original shape:", X.shape)
print("Selected shape:", X_selected.shape)
print("Selected feature indices:", selector.get_support(indices=True))
```

`SelectKBest` calculates a score for each feature and retains the requested number. In this example, `f_classif` uses an ANOVA F-statistic. The selected features are not automatically causal, fair, or universally important. This block demonstrates the API on the complete built-in dataset; do not use this full-data selection pattern before evaluating a model. In a real experiment, fit the selector on training data only, preferably as a pipeline step inside cross-validation.

### 17.2 Intermediate Example — Put Feature Selection Inside a Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score

workflow = Pipeline([
    ("scale", StandardScaler()),
    ("select", SelectKBest(score_func=f_classif, k=5)),
    ("model", LogisticRegression(max_iter=2000)),
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
# scores = cross_val_score(workflow, X, y, cv=cv, scoring="accuracy")
```

Because selection is inside the pipeline, each fold selects features using only that fold's training portion. The validation fold does not influence which features are selected.

### 17.3 Advanced Example — Feature Selection Must Be Evaluated, Not Assumed

Compare a full-feature workflow with a selected-feature workflow using identical folds and the same metric. Keep the feature selection step inside each candidate pipeline.

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold

full_workflow = Pipeline([
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=2000)),
])
selected_workflow = Pipeline([
    ("scale", StandardScaler()),
    ("select", SelectKBest(score_func=f_classif, k=5)),
    ("model", LogisticRegression(max_iter=2000)),
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

# full_scores = cross_val_score(full_workflow, X, y, cv=cv, scoring="accuracy")
# selected_scores = cross_val_score(selected_workflow, X, y, cv=cv, scoring="accuracy")
```

The selected-feature workflow should be kept only if the validation evidence and engineering requirements justify it. Fewer features may improve speed and clarity, but may also remove useful information.

**Important:** Do not select features once using the entire dataset and then cross-validate the selected columns. That leaks information from each validation fold into the selection process.

---

## 18. Feature Importance: What Does the Model Rely On?

Feature importance methods help inspect which input features influence a fitted model's performance or internal decisions. Importance is not the same as causality.

### 18.1 Basic Example — Tree-Based Importance

Some tree-based estimators expose `feature_importances_`:

```python
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

cancer = load_breast_cancer(as_frame=True)
X_frame = cancer.data
y_frame = cancer.target

X_train_frame, X_test_frame, y_train_frame, y_test_frame = train_test_split(
    X_frame,
    y_frame,
    test_size=0.25,
    random_state=42,
    stratify=y_frame,
)

forest = RandomForestClassifier(n_estimators=200, random_state=42)
forest.fit(X_train_frame, y_train_frame)

importance = pd.Series(
    forest.feature_importances_,
    index=X_train_frame.columns,
).sort_values(ascending=False)

print(importance.head(10))
```

The example loads a numeric DataFrame, creates a held-out split, fits the forest on training rows, and labels importance values with the original feature names. Tree impurity-based importance can favor certain feature types and can distribute importance across correlated features.

### 18.2 Intermediate Example — Permutation Importance

Permutation importance measures how much a model's score decreases when one feature is randomly shuffled in an evaluation dataset.

```python
from sklearn.inspection import permutation_importance

# model must already be fitted; X_test and y_test must be held-out data.
# result = permutation_importance(
#     model,
#     X_test,
#     y_test,
#     scoring="f1",
#     n_repeats=20,
#     random_state=42,
# )
# importance = pd.Series(
#     result.importances_mean,
#     index=X_test.columns,
# ).sort_values(ascending=False)
# print(importance)
```

If shuffling a feature substantially reduces the score, the fitted model relies on information in that feature for this evaluation dataset and metric.

### 18.3 Advanced Example — Interpret Importance Carefully

Permutation importance is model-agnostic, but it has limitations:

- If two features are strongly correlated, shuffling one may have little effect because the other carries similar information.
- A feature may appear unimportant because the model itself performs poorly.
- Importance depends on the chosen metric and evaluation data.
- Importance does not prove that changing the feature will cause the target to change.
- Results can vary across repeated permutations and across datasets.

Use a held-out dataset or an appropriate validation procedure for inspection, report variability, and combine importance results with domain knowledge. Do not remove a feature solely because one importance chart assigns it a small value.

---

## 19. Integrated AI-Oriented Example — Equipment Maintenance Risk

This example combines feature engineering, preprocessing, cross-validation, model comparison, final evaluation, and feature inspection. It uses synthetic equipment data so that the workflow can be run without downloading a dataset.

**Prediction task:** estimate whether an equipment unit will require maintenance soon, using sensor and operating information available at the time of prediction.

**Target:** `requires_maintenance` (`1` = maintenance required soon, `0` = otherwise).

**Important:** This is a teaching dataset, not a validated maintenance model. Its metrics do not establish safety or operational readiness.

### 19.1 Generate a Reproducible Dataset

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600

operating_hours = rng.uniform(100, 9000, n)
temperature_c = rng.normal(72, 11, n)
vibration_mm_s = rng.lognormal(mean=0.8, sigma=0.45, size=n)
days_since_service = rng.integers(1, 240, n)
machine_type = rng.choice(["pump", "motor", "compressor"], size=n, p=[0.4, 0.35, 0.25])
shift = rng.choice(["day", "night"], size=n)

# A row-level feature engineering rule based on known domain thresholds.
temperature_excess = np.maximum(temperature_c - 75, 0)

# Construct a synthetic risk signal. It is used to generate the label,
# but it is not stored as a model feature.
logit = (
    -6.5
    + 0.00035 * operating_hours
    + 0.12 * temperature_excess
    + 0.80 * vibration_mm_s
    + 0.015 * days_since_service
    + 0.80 * (machine_type == "compressor")
)
probability = 1 / (1 + np.exp(-logit))
requires_maintenance = rng.binomial(1, probability)

data = pd.DataFrame({
    "operating_hours": operating_hours,
    "temperature_c": temperature_c,
    "vibration_mm_s": vibration_mm_s,
    "days_since_service": days_since_service,
    "machine_type": machine_type,
    "shift": shift,
    "requires_maintenance": requires_maintenance,
})

# Introduce realistic missing values in two input columns.
missing_numeric = rng.choice(n, size=25, replace=False)
missing_category = rng.choice(n, size=18, replace=False)
data.loc[missing_numeric, "temperature_c"] = np.nan
data.loc[missing_category, "shift"] = np.nan

print(data.head())
print("Shape:", data.shape)
print("Target counts:")
print(data["requires_maintenance"].value_counts())
```

### 19.2 Create Features and Separate the Target

```python
from sklearn.model_selection import train_test_split

# A row-wise feature that can be calculated at prediction time.
data["temperature_excess_c"] = (
    data["temperature_c"] - 75
).clip(lower=0)

X = data.drop(columns="requires_maintenance")
y = data["requires_maintenance"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

print("Training rows:", len(X_train))
print("Test rows:", len(X_test))
```

The feature is calculated independently for each row using a fixed domain threshold. It does not use the target or statistics learned from the full dataset. The final test set is now held aside.

### 19.3 Build Preprocessing and Candidate Workflows

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

numeric_features = [
    "operating_hours",
    "temperature_c",
    "vibration_mm_s",
    "days_since_service",
    "temperature_excess_c",
]
categorical_features = ["machine_type", "shift"]

numeric_preprocessing = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
])

categorical_preprocessing = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore")),
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_preprocessing, numeric_features),
    ("categorical", categorical_preprocessing, categorical_features),
])

candidates = {
    "logistic_regression": Pipeline([
        ("preprocess", preprocessor),
        ("model", LogisticRegression(max_iter=2000)),
    ]),
    "random_forest": Pipeline([
        ("preprocess", preprocessor),
        ("model", RandomForestClassifier(
            n_estimators=250,
            min_samples_leaf=3,
            random_state=42,
        )),
    ]),
}
```

The numeric and categorical transformations are separate because the feature types require different preprocessing. The imputation values and category encoding are learned inside the pipeline during fitting. `handle_unknown="ignore"` allows inference records to contain a category that was not seen during training.

### 19.4 Compare Candidate Models with Cross-Validation

```python
from sklearn.model_selection import StratifiedKFold, cross_validate

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scoring = {
    "f1": "f1",
    "balanced_accuracy": "balanced_accuracy",
    "roc_auc": "roc_auc",
}

comparison = {}

for name, workflow in candidates.items():
    result = cross_validate(
        workflow,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
    )
    comparison[name] = result
    print(f"\n{name}")
    for metric in scoring:
        values = result[f"test_{metric}"]
        print(
            f"{metric}: {values.mean():.3f} "
            f"+/- {values.std():.3f}"
        )
```

The comparison uses only `X_train` and `y_train`. Both candidates receive the same folds and the same scoring definitions. Choose a primary metric based on the maintenance task's operational requirements; do not select the model merely because one secondary score is numerically larger.

### 19.5 Select, Fit, and Evaluate Once on the Test Set

```python
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    balanced_accuracy_score,
    roc_auc_score,
)

# Illustrative selection rule: choose the workflow with the highest
# mean cross-validation F1. In a real project, document why F1 is suitable.
best_name = max(
    comparison,
    key=lambda name: comparison[name]["test_f1"].mean(),
)
best_workflow = candidates[best_name]

best_workflow.fit(X_train, y_train)
test_predictions = best_workflow.predict(X_test)
test_probabilities = best_workflow.predict_proba(X_test)[:, 1]

print("Selected workflow:", best_name)
print("Confusion matrix:")
print(confusion_matrix(y_test, test_predictions, labels=[0, 1]))
print(classification_report(y_test, test_predictions, zero_division=0))
print("Test F1:", f1_score(y_test, test_predictions))
print("Test balanced accuracy:", balanced_accuracy_score(y_test, test_predictions))
print("Test ROC-AUC:", roc_auc_score(y_test, test_probabilities))
```

The model choice is made using cross-validation on the training portion. The final test set is used only after the workflow is selected. Inspect the positive-class recall as well as F1 and ROC-AUC: if missing a maintenance case is costly, the default 0.5 threshold may not meet the operational requirement. Any threshold change must be selected using validation data, not by repeatedly trying values on this final test set. If the test results are disappointing, revisit the process and obtain a new independent evaluation set if needed.

### 19.6 Inspect Feature Importance on Held-Out Data

```python
from sklearn.inspection import permutation_importance

permutation_result = permutation_importance(
    best_workflow,
    X_test,
    y_test,
    scoring="f1",
    n_repeats=20,
    random_state=42,
)

importance = pd.Series(
    permutation_result.importances_mean,
    index=X_test.columns,
).sort_values(ascending=False)

print(importance)
```

Because the permutation function receives the full pipeline and the original DataFrame, it shuffles one original input column at a time and evaluates the pipeline's F1 score. Interpret the results as model reliance under this dataset and metric—not as causal effects.

### 19.7 What Should Be Reported?

A responsible report should include:

- the prediction target and positive-class definition;
- the number of rows and class counts;
- which features were available at prediction time;
- the split and cross-validation strategy;
- the primary and secondary metrics;
- cross-validation mean and variability;
- final test metrics and confusion matrix;
- the selected workflow and the reason for selecting it;
- limitations, missing information, and possible data shifts;
- the fact that the dataset is synthetic and the result is not deployment evidence.

---

## 20. Common Mistakes and Engineering Pitfalls

### 20.1 Using Accuracy for Every Classification Problem

Accuracy can hide failure on a rare class. Inspect class counts, confusion matrix, recall, precision, and balanced metrics.

### 20.2 Using the Training Score as the Final Result

A model is evaluated on observations it has already learned from. Use validation or cross-validation and preserve a final test set.

### 20.3 Choosing a Metric Because It Is Familiar

Choose metrics based on the prediction task and the cost of mistakes. State why the metric is appropriate.

### 20.4 Treating a 0.5 Threshold as a Universal Rule

The default threshold is not necessarily suitable for the task. Select a threshold using validation data and operational constraints.

### 20.5 Fitting a Scaler or Imputer Before Cross-Validation

Data-dependent preprocessing must be fitted separately inside each training fold. Put preprocessing in a pipeline.

### 20.6 Using Features That Exist Only After the Event

A field may be present in the historical dataset but unavailable at prediction time. Check the timeline of every feature.

### 20.7 Randomly Splitting Repeated Entities

The same person, device, or site may appear in both train and validation data. Use group-aware validation when the intended task is generalization to unseen groups.

### 20.8 Randomly Splitting Time-Ordered Data

A random split can allow future patterns to influence past predictions. Use chronological validation for future-facing tasks.

### 20.9 Comparing Models on Different Folds

Differences in data partitions can be mistaken for differences in model quality. Reuse the same split strategy and fold definitions.

### 20.10 Reporting Only the Mean Cross-Validation Score

Variation across folds matters. Report fold scores or mean and standard deviation, and explain that fold variability is not automatically a confidence interval.

### 20.11 Selecting Features Before Cross-Validation

Feature selection is a learned step. Put it inside the pipeline so each fold selects features using only its training portion.

### 20.12 Treating Feature Importance as Causality

A model may rely on a feature because it is correlated with another feature or because the dataset contains a proxy. Importance does not prove a causal relationship.

### 20.13 Repeatedly Tuning Against the Test Set

Once the test score guides a decision, the test set is no longer an untouched final check. Use validation data for model decisions.

### 20.14 Ignoring the Deployment Population

A random split may not represent a new hospital, factory, region, device family, or future time period. Validation must match the intended use.

---

## 21. A Practical Model Evaluation Decision Framework

Use the following sequence when evaluating a supervised model:

1. **Define the prediction moment.** What is known when the model must make a prediction?
2. **Define the target and positive class.** Make the label meaning explicit.
3. **Inspect the target distribution.** Check class imbalance or target range.
4. **Choose a primary metric.** Explain why it reflects the task.
5. **Choose a valid split strategy.** Respect time, groups, and independence.
6. **Create a final test set.** Do this before model selection.
7. **Build complete pipelines.** Keep imputers, scalers, encoders, and selectors inside the workflow.
8. **Use cross-validation on training data.** Compare candidate workflows on the same folds.
9. **Investigate generalization.** Check train-validation gaps and fold variability.
10. **Engineer or select features carefully.** Use domain knowledge and avoid leakage.
11. **Select the workflow using validation evidence.** Document the selection rule.
12. **Evaluate once on the final test set.** Report multiple relevant metrics and limitations.
13. **Consider deployment monitoring.** Data distributions and error costs can change after release.

---

## 22. Thinking Like an AI Engineer

A good AI engineer does not ask only, “Which model has the highest score?” They ask:

### Understanding the task

- What decision will this prediction support?
- What is the prediction time and prediction horizon?
- Who is affected by false positives and false negatives?

### Understanding the data

- Are rows independent, grouped, or time-ordered?
- Are there missing labels, duplicates, or distribution shifts?
- Are all features genuinely available at inference time?

### Understanding evaluation

- Does the metric reflect the real task?
- Are the validation folds representative?
- Is the score stable across folds and important subgroups?
- Does the final test set remain untouched?

### Understanding the model

- Is the model underfitting or overfitting?
- Do engineered features have a valid domain meaning?
- Does feature selection improve the workflow under fair evaluation?
- Can the result be explained without overstating what feature importance proves?

### Communicating evidence

- Report sample counts and class distribution.
- Report metric definitions and validation design.
- Include uncertainty or variability where possible.
- Explain known limitations and situations where the model should not be used.

**Engineering principle:** A trustworthy model is not the model with the most impressive training score. It is the model whose evaluation process gives credible evidence for its intended use.

---

## 23. Responsible Use of AI Tools

AI assistants can help explain metric definitions, review code, generate test cases, and identify possible leakage. However, they cannot infer the real operational costs or data collection timeline unless those details are provided and verified.

When using an AI tool:

- Ask it to explain why a metric fits a stated task rather than asking it to choose a metric without context.
- Ask for possible leakage paths and verify each feature's availability time.
- Ask it to review whether preprocessing occurs inside the cross-validation pipeline.
- Verify code against the installed scikit-learn version and official documentation.
- Do not accept invented performance numbers or assume a generated dataset represents a real deployment population.
- Keep a record of AI assistance and independently explain the evaluation decisions.

**Example of a useful prompt:**

> Review this scikit-learn classification workflow for data leakage. Identify every step that learns values from data, explain whether it is fitted separately inside each cross-validation fold, and suggest tests that would reveal a split or preprocessing mistake. Do not change the code until you explain the issue.

---

## 24. Self-Check Questions

Answer these questions in your own words. For calculation questions, show the steps rather than providing only the final number.

1. Why can a model achieve high training accuracy and still perform poorly on new observations?
2. What is the difference between training data, validation data, and a final test set?
3. In a binary classification task, what do TP, TN, FP, and FN represent?
4. A model predicts 90 positive cases, of which 72 are truly positive. Calculate precision.
5. A dataset contains 40 actual positive cases, and the model correctly identifies 30. Calculate recall.
6. Why can accuracy be misleading when the positive class is rare?
7. What is the difference between precision and recall in an equipment-alert system?
8. What does F1 summarize, and which confusion-matrix cell does it not directly include?
9. Why should ROC-AUC be calculated using prediction scores rather than only hard class labels?
10. When might average precision be more informative than accuracy?
11. What does MAE measure, and why is it expressed in the target's units?
12. Why does RMSE penalize a large error more strongly than MAE?
13. Can R² be negative? Explain what that means on evaluated data.
14. Describe one symptom of underfitting and one symptom of overfitting.
15. What is data leakage? Give one preprocessing example and one target-leakage example.
16. Why should an imputer and scaler be placed inside a scikit-learn pipeline during cross-validation?
17. When should GroupKFold be considered instead of ordinary random splitting?
18. Why is TimeSeriesSplit more suitable than random shuffling for some forecasting tasks?
19. What is the purpose of cross-validation, and what does the standard deviation across folds tell us?
20. Why should candidate models use the same folds and primary metric when being compared?
21. What is feature engineering? Give one valid example and explain when the feature is available.
22. What is the difference between filter, wrapper, and embedded feature selection?
23. Why can feature selection performed before cross-validation produce an overly optimistic result?
24. Does high permutation importance prove that a feature causes the target? Why or why not?
25. Why should a final test set not be used repeatedly to choose thresholds, features, and model settings?
26. A model has high recall but very low precision. What might this mean operationally?
27. If two models have similar mean F1 but one has much higher fold-to-fold variability, what additional questions should be asked?
28. Why is a strong score on a random split not sufficient evidence for predicting on unseen hospitals, machines, or future months?

---

## 25. Self-Study Learning Resources

Use the official documentation to deepen your understanding and check API details:

1. [scikit-learn — Model Evaluation: Quantifying the Quality of Predictions](https://scikit-learn.org/stable/modules/model_evaluation.html) — classification and regression metrics, scoring, and metric selection.
2. [scikit-learn — Cross-Validation: Evaluating Estimator Performance](https://scikit-learn.org/stable/modules/cross_validation.html) — K-fold, stratification, group-aware validation, and time-aware approaches.
3. [scikit-learn — Common Pitfalls and Recommended Practices](https://scikit-learn.org/stable/common_pitfalls.html) — data leakage and safe preprocessing.
4. [scikit-learn — Feature Selection](https://scikit-learn.org/stable/modules/feature_selection.html) — filter, wrapper, and embedded feature selection tools.
5. [scikit-learn — Permutation Feature Importance](https://scikit-learn.org/stable/modules/permutation_importance.html) — model inspection and interpretation cautions.
6. [scikit-learn — Learning Curves](https://scikit-learn.org/stable/modules/learning_curve.html) — diagnose model behavior as training data size changes.

When reading documentation, focus on the meaning of the metric or procedure, not just the function signature.

---

## 26. Looking Ahead — Week 12: AI Software Engineering

In Week 11, we focused on whether a model's evaluation is credible. In Week 12, we will shift attention to the engineering practices required to make AI projects maintainable and reproducible.

We will connect model development with:

- virtual environments and dependency management;
- project structure and configuration;
- logging and error handling;
- testing data and model code;
- reproducible execution and maintainability.

A model that performs well in an experiment still needs reliable software engineering before it can become a dependable application component.

---

## Week 11 Key Message

**Do not confuse a model that fits the available data with a model that generalizes.** Choose metrics that reflect the task, validate using a split strategy that represents real use, prevent leakage, compare models on the same folds, and keep the final test set independent of model-selection decisions.

A credible evaluation is an engineering process—not just a score.
