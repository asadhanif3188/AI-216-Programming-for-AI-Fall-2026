# AI-216 – Programming for Artificial Intelligence

# Week 17 Lecture Handout — End-to-End AI Engineering Project

**Course theme:** Programming for AI: An AI Engineering Foundation  
**Week:** 17  
**Topic:** End-to-End AI Engineering Project  
**Course sequence:** Python and data foundations → machine learning → AI software engineering → model APIs and containers → LLM applications → embeddings and RAG → **end-to-end AI engineering project**

---

## 1. Why This Week Matters

During the semester, you learned how to write Python programs, organize projects, process data, train and evaluate machine-learning models, expose predictions through APIs, package applications, call foundation-model APIs, and build retrieval-augmented generation systems.

This week brings those skills together.

An AI project is not complete merely because a model produces a prediction or an LLM generates a convincing answer. A usable AI system must connect several parts:

- a clearly defined problem and intended user;
- a reliable data pipeline;
- an appropriate AI/ML component;
- an evaluation process;
- an application interface, such as an API;
- configuration and dependency management;
- tests and reproducible execution;
- documentation and operational guidance;
- security, privacy, and responsible-use controls;
- evidence that the system works as claimed.

The engineering challenge is **integration**. Each individual component may work in isolation while the complete application still fails.

For example:

- A model may achieve a good validation score but receive differently formatted data from the API.
- A preprocessing step may be used during training but accidentally omitted during inference.
- A RAG application may retrieve useful passages but return citations that were not retrieved.
- A FastAPI service may work on a developer's laptop but fail inside a container because the model artifact or environment variable is missing.
- A project may run correctly but be impossible for another engineer to reproduce because its dependencies, data version, and setup instructions are undocumented.

The goal of an AI engineer is to turn a collection of working experiments into a coherent, testable, understandable, and maintainable system.

> **Central engineering principle:** A complete AI project is a software system with an AI component—not merely an AI component surrounded by a few scripts.

### 1.1 How Week 17 connects the course

| Course area | What it contributes to the capstone |
|---|---|
| Weeks 1–4: Python, Git, data structures, clean code | Readable code, functions, modules, version control, and project organization |
| Weeks 5–8: NumPy, Pandas, ingestion, preprocessing, EDA | Data validation, transformation, analysis, and reproducible data preparation |
| Weeks 10–11: Machine learning and evaluation | Training, baselines, validation, metrics, and model comparison |
| Week 12: AI software engineering | Dependencies, configuration, logging, type hints, and automated tests |
| Week 13: Model inference and APIs | Model loading, request schemas, FastAPI, and prediction endpoints |
| Week 14: Containers and CI | Reproducible environments, Docker, and automated checks |
| Week 15: LLM application engineering | Foundation-model APIs, prompts, structured outputs, reliability, and cost awareness |
| Week 16: Embeddings and RAG | Chunking, retrieval, grounding, citations, and retrieval evaluation |
| **Week 17: End-to-end project** | Integrating the relevant components and defending the engineering decisions |

You do not need to force every technique into every project. The objective is to choose the right components for the problem and integrate them properly.

---

## 2. Learning Outcomes

By the end of this lecture, you should be able to:

1. Explain what makes an AI project an end-to-end engineering system.
2. Translate a broad problem statement into users, requirements, constraints, and acceptance criteria.
3. Select an appropriate approach: deterministic programming, traditional machine learning, an LLM application, RAG, or a justified combination.
4. Draw an architecture that identifies components, data flow, interfaces, and trust boundaries.
5. Design a data pipeline that validates input, preserves data lineage, and avoids leakage.
6. Integrate an AI/ML component into a maintainable Python application.
7. Evaluate the AI component and the complete application using appropriate measures.
8. Design an API contract with validated requests, predictable responses, and useful error behavior.
9. Apply unit, integration, API, and end-to-end tests.
10. Make a project reproducible through dependency management, configuration, data and model versioning, and containerization.
11. Prepare documentation that enables another engineer to install, run, test, and review the project.
12. Identify privacy, security, reliability, and responsible-use risks.
13. Use AI coding assistants responsibly while retaining ownership of the code.
14. Present and defend engineering decisions using evidence rather than unsupported claims.

---

## 3. Prerequisites and Tools

### 3.1 Knowledge from previous weeks

You should be comfortable with:

- Python functions, modules, exceptions, classes, and data structures;
- NumPy and Pandas;
- reading CSV and JSON data;
- data cleaning, preprocessing, and exploratory analysis;
- scikit-learn estimators and pipelines;
- classification or regression evaluation;
- virtual environments and dependency files;
- environment variables and configuration;
- logging and `pytest`;
- FastAPI, Pydantic, HTTP, and JSON;
- Docker fundamentals;
- Git, GitHub, and basic CI;
- foundation-model APIs and structured outputs;
- embeddings, vector similarity, retrieval, and RAG.

### 3.2 Tools that may be used

The exact tools depend on the project:

- Python 3.10 or later;
- VS Code or another code editor;
- Git and GitHub;
- `venv` and `pip`;
- NumPy and Pandas;
- scikit-learn;
- Pydantic and FastAPI;
- `pytest` and HTTPX;
- Docker;
- GitHub Actions;
- an approved foundation-model API and SDK, if the project needs one;
- an embedding model or vector store, if the project needs retrieval.

### 3.3 Choose tools based on the project

A project that predicts a numeric or categorical outcome from a structured dataset may need scikit-learn and FastAPI. It may not need a foundation-model API.

A project that answers questions from a document collection may need chunking, embeddings, retrieval, and a generation API. It may not need a separately trained classifier.

A project that summarizes or classifies natural-language messages may use an LLM with structured output and human review. It may not need a vector database.

Avoid adding infrastructure simply because it is familiar or fashionable. Every additional dependency introduces setup, maintenance, security, and testing responsibilities.

---

## 4. What Does “End-to-End AI Engineering” Mean?

An end-to-end system connects the full journey from a real problem to a usable result.

A simplified view is:

```text
Problem and users
       |
       v
Requirements and acceptance criteria
       |
       v
Data collection / document ingestion
       |
       v
Validation and preprocessing
       |
       v
AI/ML component
       |
       v
Evaluation and approval
       |
       v
Application service and API
       |
       v
User or downstream system
       |
       v
Monitoring, feedback, maintenance
```

The pipeline is not always a single straight line. Training and inference are usually separate processes, and an LLM/RAG application has a different ingestion path from its question-answering path.

### 4.1 The components of a complete system

| Component | Main question | Typical evidence |
|---|---|---|
| Problem definition | What problem are we solving, and for whom? | Problem statement and user scenarios |
| Data pipeline | Where does the input come from, and how is it validated? | Data schema, validation code, data notes |
| AI/ML component | What model or AI technique performs the task? | Model, prompt, or retrieval implementation |
| Evaluation | How do we know whether it works? | Metrics, test cases, error analysis |
| Application/API | How does another person or system use it? | API contract and working endpoints |
| Reproducibility | Can another engineer recreate the environment and run it? | Dependency files, configuration, Docker instructions |
| Testing | How do we detect failures after changes? | Automated tests and CI results |
| Documentation | Can someone understand and maintain the system? | README, architecture, model/data notes |
| Responsible use | What could go wrong, and what safeguards exist? | Limitations, privacy controls, human-review process |

### 4.2 A working demo is not the same as a complete system

Consider these two descriptions:

**Description A**

> We trained a classifier and achieved 94% accuracy.

**Description B**

> We built a service that validates equipment readings, applies a fitted preprocessing-and-classification pipeline, returns a prediction through a documented API, records a model version, runs automated tests, and communicates that predictions require qualified human review. We evaluated the model on a held-out test set and documented its limitations.

Description B makes a broader and more defensible engineering claim. It explains how the model is used and what evidence supports the system.

### 4.3 Example 1 — Basic: Identify the missing components

Suppose a team has a notebook that reads a CSV file, trains a classifier, and prints accuracy.

What is still missing?

- a clear user and problem definition;
- input validation;
- a reproducible training procedure;
- a saved and versioned model artifact;
- an inference interface;
- tests;
- documentation;
- limitations and human-review guidance.

The notebook may be a valuable experiment, but it is not yet a complete application.

### 4.4 Example 2 — Intermediate: Trace one request

Imagine a user submits a new equipment reading to an API.

```text
POST /predict
      |
      v
Pydantic validates the request
      |
      v
Application service converts it to model input
      |
      v
Saved preprocessing + model pipeline
      |
      v
Prediction and estimated probability
      |
      v
Response schema validates output
      |
      v
API returns JSON and model version
```

If the request is missing `vibration_mm_s`, the API should reject it before the model is called. If the model artifact is unavailable, the service should not pretend that it produced a valid prediction.

### 4.5 Example 3 — Advanced: Separate the training and serving lifecycles

A trained model is normally produced by an offline workflow and consumed by an online inference service.

```text
OFFLINE TRAINING                         ONLINE INFERENCE

Training dataset                         User request
      |                                        |
      v                                        v
Data validation                         API validation
      |                                        |
      v                                        v
Train / validation split                 Application service
      |                                        |
      v                                        v
Preprocessing + training                 Load approved artifact
      |                                        |
      v                                        v
Evaluation and review                    Prediction
      |                                        |
      v                                        v
Model + manifest ----------------------> Response + model version
```

The serving application should not retrain the model every time a user requests a prediction. Training and inference have different performance, access, and operational requirements.

---

## 5. Start with the Problem, Not the Model

A common project mistake is to begin with a model or technology and then search for a problem that justifies it.

A better process starts by understanding the situation.

### 5.1 Write a precise problem statement

A useful problem statement answers:

1. Who experiences the problem?
2. What task are they trying to complete?
3. What input information is available?
4. What output would help them?
5. How will the output be used?
6. What happens when the system is uncertain or unavailable?
7. What is outside the project's scope?

A practical template is:

```text
For [intended user],
the system will [specific task]
using [available inputs],
and return [expected output]
so that [user benefit].

The system will not [important non-goals].
A human will [review or approval responsibility].
```

### 5.2 Example 1 — Basic: Improve a vague idea

**Vague idea**

> Build an AI system for maintenance.

This is too broad. It does not identify the user, input, output, or intended action.

**Improved idea**

> Build a prototype that accepts structured equipment readings and estimates whether a record should be flagged for inspection. The API returns the prediction and model version. A qualified person reviews the result before any maintenance action.

Now the team can identify the data, model, interface, evaluation, and safety boundaries.

### 5.3 Example 2 — Intermediate: Identify users and decisions

For the equipment-inspection prototype:

| User | Need | System output | Human responsibility |
|---|---|---|---|
| Maintenance analyst | Review equipment readings | Inspection flag and estimated probability | Decide whether to inspect |
| Project evaluator | Verify system behavior | Metrics, test results, and model metadata | Review evidence and limitations |
| Developer | Run and maintain service | API, logs, configuration, and documentation | Maintain code and dependencies |

The model does not become the maintenance authority. It provides decision support.

### 5.4 Example 3 — Advanced: Define non-goals explicitly

A prototype might explicitly exclude:

- automatic shutdown of machinery;
- autonomous maintenance scheduling;
- claims that the model detects every dangerous condition;
- use on equipment types absent from the training data;
- use as a replacement for safety inspections;
- ingestion of confidential operational records without authorization.

Non-goals prevent a small academic prototype from being described as a production safety system.

---

## 6. Requirements, Scope, and Acceptance Criteria

Requirements turn a problem statement into observable behavior.

### 6.1 Functional requirements

Functional requirements describe what the system does.

Examples:

- The system accepts an equipment record.
- The API validates required fields.
- The application returns a binary prediction.
- The response includes a model version.
- The system exposes a health endpoint.
- The project provides a command to run automated tests.

### 6.2 Non-functional requirements

Non-functional requirements describe how the system should behave.

Examples:

- Requests should complete within an agreed response-time target under a stated test environment.
- Invalid requests should receive a clear client error.
- API keys should not appear in source code or logs.
- The application should run from documented setup instructions.
- The project should have automated tests for important behavior.
- The model's limitations should be visible to users.

Do not invent performance targets without measuring them. A response-time target should identify the hardware, request size, concurrency, and measurement method.

### 6.3 Acceptance criteria should be testable

Weak acceptance criterion:

> The API should work correctly.

Stronger acceptance criteria:

- A valid request returns HTTP 200 and a response matching the documented schema.
- A request missing a required feature returns HTTP 422.
- A request with an unknown field is rejected if the schema forbids extra fields.
- The response contains the model version.
- The test suite runs without an external API key.
- The service does not load an artifact from an untrusted source.
- The README contains setup, training, test, and run instructions.

### 6.4 Example 1 — Basic: Convert a statement into a test

Requirement:

> The API must reject a request without a machine type.

Test idea:

```python
def test_missing_machine_type_is_rejected(client):
    response = client.post(
        "/predict",
        json={
            "site": "north",
            "temperature_c": 55.0,
            "vibration_mm_s": 2.4,
            "runtime_hours": 800.0,
            "days_since_service": 45,
        },
    )

    assert response.status_code == 422
```

The test is useful because it describes a specific observable result.

### 6.5 Example 2 — Intermediate: Define a measurable acceptance table

| Requirement | Evidence | Pass condition |
|---|---|---|
| Input validation | API test | Invalid request rejected |
| Model evaluation | Evaluation report | Agreed metric and baseline reported |
| Reproducibility | Setup instructions | Another environment can install and test |
| API availability | Health endpoint test | Expected health response |
| Secret protection | Repository review | No real credentials committed |
| Documentation | README review | Setup and usage are understandable |

The pass conditions should be agreed before the final demonstration.

### 6.6 Example 3 — Advanced: Separate minimum scope from stretch goals

A reasonable minimum scope might include:

- one documented data source;
- one reproducible data pipeline;
- one justified AI/ML approach;
- an evaluation report;
- one API endpoint;
- automated tests;
- a documented setup procedure.

Stretch goals might include:

- a container image;
- CI workflow;
- additional model comparison;
- retrieval or an LLM component;
- monitoring dashboard;
- batch inference.

A stretch goal should not be allowed to weaken the reliability of the minimum system.

---

## 7. Choose the Right AI Approach

Not every problem requires machine learning or a language model.

### 7.1 Compare common approaches

| Approach | Suitable when | Example |
|---|---|---|
| Deterministic Python | Rules are known and stable | Validate required fields |
| Traditional ML | Patterns must be learned from labeled examples | Predict an inspection label |
| LLM application | Input is language-heavy and flexible interpretation is useful | Summarize a support request |
| RAG | Answers must use a changing or private document collection | Ask questions about technical guides |
| Hybrid system | Different subtasks need different techniques | Classify a ticket, retrieve a guide, and prepare a reviewed response |

### 7.2 A decision sequence

Ask these questions:

1. Can a deterministic rule solve the problem reliably?
2. If not, do you have labeled examples for a supervised model?
3. Is the task mainly language understanding or generation?
4. Must the answer use a specific document collection?
5. Does the system need multiple techniques, or would one be simpler?
6. What evidence will show that the selected approach is better than a simpler baseline?

### 7.3 Example 1 — Basic: Do not use an LLM for arithmetic

If the task is to calculate a total:

```python
prices = [120.0, 75.0, 45.0]
total = sum(prices)

print(total)
```

A deterministic calculation is cheaper, faster, and easier to verify than asking a language model to add the values.

### 7.4 Example 2 — Intermediate: Use supervised learning when labels exist

Suppose a historical dataset contains equipment features and a reviewed `needs_inspection` label.

A supervised classifier can learn patterns from the labeled examples. The project must still use a valid split, a baseline, suitable metrics, and an inference pipeline.

### 7.5 Example 3 — Advanced: Use a hybrid system only when each component has a purpose

A maintenance-support application could have this flow:

```text
Equipment reading
      |
      v
ML model estimates inspection flag
      |
      v
Application checks business rules
      |
      v
RAG retrieves relevant maintenance guidance
      |
      v
LLM drafts a source-grounded explanation
      |
      v
Human reviewer approves next action
```

The classifier estimates a label. The retriever finds documents. The LLM drafts language. Deterministic code enforces permissions and business rules. A human makes the consequential decision.

This design is more complex than a single model. Use it only if the problem actually benefits from each component.

---

## 8. Design the System Architecture

An architecture diagram makes the system understandable before the code becomes large.

### 8.1 Identify boundaries

A project may contain these boundaries:

- **Data boundary:** where raw input enters and is validated.
- **Training boundary:** where data is transformed and a model is produced.
- **Inference boundary:** where requests are accepted and predictions are returned.
- **External-service boundary:** where an API call leaves your application.
- **Trust boundary:** where untrusted user input or documents enter.
- **Human boundary:** where a person reviews or approves a consequential result.

### 8.2 A simple architecture for a model API

```text
                    OFFLINE WORKFLOW
                    ----------------

CSV source
    |
    v
Data validation
    |
    v
Preprocessing + model training
    |
    v
Evaluation report
    |
    v
Approved model artifact + manifest
              |
              | release artifact
              v
              -----------------------------
                                            |
                                            v
                                  INFERENCE APPLICATION
                                  ---------------------
User / client --> FastAPI --> Pydantic validation
                                  |
                                  v
                             Service layer
                                  |
                                  v
                       Preprocessing + model
                                  |
                                  v
                          Business validation
                                  |
                                  v
                           JSON response
```

### 8.3 Keep responsibilities separate

| Layer | Responsibility | Should not become responsible for |
|---|---|---|
| API layer | HTTP, request validation, status codes | Training the model |
| Schema layer | Input and output contracts | Hidden business decisions |
| Service layer | Application workflow | HTTP transport details |
| Model layer | Prediction | User authentication |
| Data layer | Loading and validation | API response formatting |
| Configuration layer | Environment-specific settings | Hard-coded secrets |
| Tests | Verify behavior | Depend on a paid API call for every unit test |

Separation makes it easier to test and change one component without rewriting the whole project.

### 8.4 Example 1 — Basic: Draw the request path

For a prediction API, identify:

1. where the request enters;
2. where its fields are validated;
3. which component calls the model;
4. where output is checked;
5. what is returned to the user.

If the diagram cannot answer these questions, it is probably too vague.

### 8.5 Example 2 — Intermediate: Draw both training and inference

Do not draw only the API. Include how the model artifact is created and how it reaches the service.

A model artifact without a documented training recipe is difficult to reproduce. An API without a known artifact version is difficult to audit.

### 8.6 Example 3 — Advanced: Draw failure paths

A useful architecture also shows what happens when something fails:

```text
Request
  |
  v
Schema validation ---- invalid ----> HTTP 422
  |
 valid
  v
Service available? ---- no --------> HTTP 503
  |
 yes
  v
Model prediction
  |
  +---- unexpected error -----------> safe error response + internal log
  |
  v
Business checks
  |
  +---- requires review ------------> mark for human review
  |
  v
Validated response
```

A system architecture should describe failure behavior, not only the successful path.

---

## 9. Build a Reliable Data Pipeline

The data pipeline is part of the AI system. If it is unreliable, the model may learn from invalid records or receive inputs that do not match its training assumptions.

### 9.1 A practical data pipeline

```text
Source
  |
  v
Ingestion
  |
  v
Schema validation
  |
  v
Data quality checks
  |
  v
Cleaning / transformation
  |
  v
Train / validation / test split
  |
  v
Feature preparation
  |
  v
Training or indexing
```

### 9.2 Data contracts

A data contract describes what a component expects.

For a structured equipment dataset:

| Field | Expected type | Example | Role |
|---|---|---|---|
| `record_id` | string | `EQ-0001` | Identifier; not a model feature |
| `site` | category | `north` | Feature |
| `machine_type` | category | `pump` | Feature |
| `temperature_c` | number | `68.5` | Feature |
| `vibration_mm_s` | number | `2.7` | Feature |
| `runtime_hours` | number | `1200` | Feature |
| `days_since_service` | integer | `40` | Feature |
| `needs_inspection` | binary label | `1` | Target during training |

The contract should also define allowed missing values, units, category conventions, and validation rules.

### 9.3 Data lineage

Data lineage records where data came from and how it was transformed.

Useful metadata includes:

- source file or source-system identifier;
- collection date or snapshot identifier;
- schema version;
- transformation code version;
- filtering and exclusion rules;
- train/test split strategy;
- target definition;
- data-quality findings.

Do not expose private source data merely to demonstrate lineage. A dataset identifier or cryptographic hash may be enough for a teaching project.

### 9.4 Data leakage

**Data leakage** occurs when information unavailable at prediction time influences model training or evaluation.

Examples:

- using a feature that is calculated after the outcome;
- fitting a scaler on the entire dataset before splitting;
- including an identifier that indirectly encodes the target;
- allowing repeated records from the same entity to appear in both training and test sets when that makes evaluation unrealistically easy;
- using test-set results to repeatedly tune the model.

The rule is simple: learn transformations from training data, then apply the fitted transformations to validation, test, and future inference data.

### 9.5 Example 1 — Basic: Validate required columns

```python
import pandas as pd

FEATURE_COLUMNS = [
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
TARGET_COLUMN = "needs_inspection"
REQUIRED_COLUMNS = {
    "record_id",
    *FEATURE_COLUMNS,
    TARGET_COLUMN,
}


def validate_columns(frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(frame.columns)

    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {sorted(missing)}"
        )
```

**Explanation**

- `set(frame.columns)` provides the columns actually present.
- Set subtraction finds missing fields.
- The function raises an explicit error rather than allowing a later model error to obscure the real problem.

This check does not validate every value. Schema validation and value validation are separate responsibilities.

### 9.6 Example 2 — Intermediate: Validate a dataset before training

```python
from pathlib import Path

import pandas as pd

FEATURE_COLUMNS = [
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
TARGET_COLUMN = "needs_inspection"


def load_training_data(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)

    if frame.empty:
        raise ValueError("The training dataset is empty.")

    validate_columns(frame)

    if frame["record_id"].isna().any():
        raise ValueError("record_id contains missing values.")

    if frame["record_id"].duplicated().any():
        raise ValueError("record_id must be unique.")

    if frame[TARGET_COLUMN].isna().any():
        raise ValueError("The target contains missing values.")

    allowed_labels = {0, 1, False, True}
    actual_labels = set(frame[TARGET_COLUMN].unique())

    if not actual_labels.issubset(allowed_labels):
        raise ValueError(
            f"Unexpected target labels: {sorted(actual_labels)}"
        )

    return frame
```

**Explanation**

This example checks:

- the dataset is not empty;
- required columns exist;
- record identifiers are present and unique;
- the target is present;
- target values follow the expected binary contract.

A real project should add domain-specific range checks and document how invalid records are handled. Do not silently discard records without recording the reason.

### 9.7 Example 3 — Advanced: Avoid fitting preprocessing on the test set

Incorrect pattern:

```python
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
all_features_scaled = scaler.fit_transform(all_features)

# Splitting after fitting means test information influenced the scaler.
```

Better pattern:

```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

For a real scikit-learn project, a `Pipeline` is usually safer because the preprocessing steps are fitted together with the estimator and can be reused consistently at inference time.

---

## 10. Integrate the AI/ML Component Correctly

The AI/ML component should be treated as one component inside the application—not as the entire application.

### 10.1 Use a baseline

A baseline answers:

> How well can we do with a simple or naive approach?

For classification, a `DummyClassifier` can provide a reference score. A more complex model should be justified by improvement on appropriate evaluation measures, not by complexity alone.

### 10.2 Use a preprocessing pipeline

A fitted model often depends on preprocessing:

- missing-value imputation;
- numeric scaling;
- categorical encoding;
- feature selection;
- the estimator itself.

If training uses one set of transformations and inference uses another, predictions may be invalid.

A scikit-learn `Pipeline` keeps these steps together.

### 10.3 Example 1 — Basic: Establish a baseline

```python
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

baseline = DummyClassifier(strategy="most_frequent")
baseline.fit(X_train, y_train)

predictions = baseline.predict(X_test)
print("Baseline accuracy:", accuracy_score(y_test, predictions))
```

A baseline is not expected to be intelligent. It gives the team a reference point for judging whether the learned model adds value.

### 10.4 Example 2 — Intermediate: Build a reusable preprocessing and model pipeline

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

numeric_features = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
categorical_features = ["site", "machine_type"]

numeric_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

categorical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_pipeline, numeric_features),
        ("categorical", categorical_pipeline, categorical_features),
    ]
)

model_pipeline = Pipeline(
    steps=[
        ("preprocessing", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000)),
    ]
)

model_pipeline.fit(X_train, y_train)
predictions = model_pipeline.predict(X_test)
```

**Why this matters**

- The numeric and categorical columns receive different transformations.
- The preprocessing is fitted only on the training data.
- Unknown categories at inference time do not automatically crash the one-hot encoder.
- The saved pipeline can perform the same transformations when new records arrive.

### 10.5 Example 3 — Advanced: Save a model with a manifest

A model file alone is not enough for a reproducible release. Record information about how it was produced.

```python
import hashlib
import json
import platform
from pathlib import Path

import joblib
import numpy
import pandas
import sklearn


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    return digest.hexdigest()


def save_model_release(
    pipeline,
    training_data_path: Path,
    artifact_directory: Path,
    metrics: dict,
) -> None:
    artifact_directory.mkdir(parents=True, exist_ok=True)

    model_path = artifact_directory / "model.joblib"
    manifest_path = artifact_directory / "manifest.json"

    joblib.dump(pipeline, model_path)

    manifest = {
        "model_version": "inspection-baseline-1",
        "model_file": model_path.name,
        "training_data_sha256": sha256_file(training_data_path),
        "python_version": platform.python_version(),
        "scikit_learn_version": sklearn.__version__,
        "numpy_version": numpy.__version__,
        "pandas_version": pandas.__version__,
        "feature_columns": [
            "site",
            "machine_type",
            "temperature_c",
            "vibration_mm_s",
            "runtime_hours",
            "days_since_service",
        ],
        "target_column": "needs_inspection",
        "metrics": metrics,
    }

    manifest_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )
```

The manifest helps answer:

- Which data snapshot was used?
- Which library versions were involved?
- Which columns were used?
- Which target was predicted?
- What evaluation results were recorded?
- Which model version is being served?

**Security warning:** `joblib` uses Python object serialization mechanisms that can execute code when loading an artifact. Load only artifacts from a trusted and verified source. Do not accept an arbitrary uploaded model file and call `joblib.load()` on it.

### 10.6 Training and inference must use the same feature contract

If the model was trained with:

```python
FEATURE_COLUMNS = [
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
```

then inference must provide the same feature meanings, compatible types, units, and expected categories.

Do not include `record_id` merely because it exists in the CSV. Identifiers are not automatically useful predictive features and may create leakage or memorization.

---

## 11. Integrate LLM and RAG Components When They Add Value

Weeks 15 and 16 introduced foundation-model APIs and RAG. These techniques can be part of a capstone, but they should be selected based on the task.

### 11.1 LLM application integration

A reliable LLM feature typically needs:

- a clear application purpose;
- prompt instructions stored separately from application logic;
- configuration for provider, model, and credentials;
- structured output where downstream code needs fields;
- response-status and schema checks;
- bounded retry and timeout behavior;
- privacy-aware logging;
- an evaluation set;
- human review when the output affects important decisions.

### 11.2 RAG integration

A document-question-answering feature has two related workflows:

```text
DOCUMENT INGESTION

Documents
   |
   v
Parsing and access checks
   |
   v
Chunking + metadata
   |
   v
Embedding generation
   |
   v
Versioned retrieval index


QUESTION ANSWERING

User question
   |
   v
Authentication and document permissions
   |
   v
Question embedding
   |
   v
Retrieval and ranking
   |
   v
Context construction
   |
   v
Grounded generation
   |
   v
Citation validation + abstention
   |
   v
Answer
```

The authorization check must happen before restricted document content is passed to the model. A prompt instruction is not a replacement for application-level access control.

### 11.3 Example 1 — Basic: Separate the prompt from the service

```python
SYSTEM_INSTRUCTIONS = """
You summarize support requests.
Use only information present in the supplied request.
Do not invent missing facts.
If an important detail is absent, identify it as unknown.
"""
```

Keep the prompt in a module or versioned file. This makes changes visible during code review.

### 11.4 Example 2 — Intermediate: Validate structured output

```python
from pydantic import BaseModel, Field


class TicketSummary(BaseModel):
    category: str
    summary: str = Field(min_length=1)
    missing_information: list[str]
    needs_human_review: bool
```

The application should still check whether the selected category is allowed, whether the summary is supported by the input, and whether the review requirement is appropriate.

A valid Pydantic object does not prove that its claims are correct.

### 11.5 Example 3 — Advanced: Keep RAG evidence and citations traceable

A grounded answer should retain:

- the question;
- the retrieved source identifiers;
- the index or corpus version;
- the generation model and prompt version;
- the final answer;
- citation-validation results;
- whether the system abstained.

Do not store more user or document content than is necessary. Logs and evaluation records may themselves contain sensitive information.

### 11.6 Do not combine every AI technique by default

A project can be complete without using both a trained ML model and an LLM. The engineering quality comes from a justified design, reliable integration, appropriate evaluation, and honest limitations.

---

## 12. Evaluate the AI Component and the Complete System

Evaluation must happen at more than one level.

### 12.1 Model evaluation

For a classification component, useful measures may include:

- confusion matrix;
- precision;
- recall;
- F1-score;
- ROC-AUC;
- calibration;
- cross-validation results;
- performance across relevant groups or data slices.

Choose measures based on the cost of different errors.

For example, if a missed inspection is more costly than an unnecessary inspection, recall for the inspection class may be especially important. This does not mean that accuracy should be ignored; it means that the metric must reflect the intended use.

### 12.2 Application evaluation

A model can be correct while the application is broken.

Application-level evaluation should include:

- request validation;
- response schema;
- API status codes;
- error handling;
- latency;
- dependency availability;
- model or index version;
- authentication and authorization where required;
- user-facing explanations and limitations.

### 12.3 LLM and RAG evaluation

For an LLM feature, examine:

- task correctness;
- completeness;
- schema validity;
- instruction following;
- unsupported claims;
- refusal or abstention behavior;
- latency and cost.

For RAG, evaluate retrieval separately from answer generation:

- Precision@k;
- Recall@k;
- Hit Rate@k;
- Mean Reciprocal Rank;
- answer grounding;
- citation correctness;
- appropriate abstention.

A good retrieval result does not guarantee a good generated answer.

### 12.4 Example 1 — Basic: Inspect a confusion matrix

```python
from sklearn.metrics import ConfusionMatrixDisplay, classification_report

print(classification_report(y_test, predictions, zero_division=0))

ConfusionMatrixDisplay.from_predictions(
    y_test,
    predictions,
)
```

Read the confusion matrix carefully:

- true positives are correctly identified positive cases;
- true negatives are correctly identified negative cases;
- false positives are negative cases flagged as positive;
- false negatives are positive cases missed by the model.

The relative cost of false positives and false negatives depends on the application.

### 12.5 Example 2 — Intermediate: Compare a baseline and a candidate

```python
from sklearn.metrics import f1_score, precision_score, recall_score


def classification_summary(y_true, y_pred) -> dict:
    return {
        "precision": precision_score(
            y_true, y_pred, zero_division=0
        ),
        "recall": recall_score(
            y_true, y_pred, zero_division=0
        ),
        "f1": f1_score(
            y_true, y_pred, zero_division=0
        ),
    }


baseline_predictions = baseline.predict(X_test)
candidate_predictions = model_pipeline.predict(X_test)

print(
    "Baseline:",
    classification_summary(y_test, baseline_predictions),
)
print(
    "Candidate:",
    classification_summary(y_test, candidate_predictions),
)
```

The candidate should be compared on the same held-out test records. Do not compare numbers from unrelated splits and assume the difference is meaningful.

### 12.6 Example 3 — Advanced: Inspect performance by a meaningful slice

An aggregate metric can hide a weak subgroup or category.

```python
import pandas as pd
from sklearn.metrics import recall_score

test_results = X_test.copy()
test_results["actual"] = y_test.to_numpy()
test_results["predicted"] = model_pipeline.predict(X_test)

slice_recalls = {}

for machine_type, group in test_results.groupby("machine_type"):
    slice_recalls[machine_type] = recall_score(
        group["actual"],
        group["predicted"],
        zero_division=0,
    )

print(pd.Series(slice_recalls))
```

This example illustrates slice analysis. Small subgroup sizes should be reported because a metric based on very few records is unstable.

### 12.7 Evaluate the complete user journey

A useful end-to-end test should cover:

1. a user submits an input;
2. the API validates it;
3. the service calls the correct AI component;
4. the result is checked;
5. the API returns the documented response;
6. logs contain useful operational metadata without exposing secrets;
7. the user sees the correct limitation or review notice.

### 12.8 Avoid metric theater

Do not present a large list of metrics without explaining what they mean.

A useful evaluation report states:

- which dataset or test set was used;
- how the data was split;
- which baseline was used;
- which metric matters most and why;
- how many examples were evaluated;
- where the system failed;
- what the metrics do not establish.

A high score on a small synthetic dataset does not establish real-world safety or generalization.

---

## 13. Design a Clear API Contract

An API is the boundary through which other software uses your system. Its contract should be stable, explicit, and validated.

### 13.1 Request and response contracts

A request contract defines:

- required fields;
- field types;
- allowed values or ranges;
- optional fields;
- unknown-field behavior;
- units and meanings.

A response contract defines:

- returned fields;
- data types;
- error format;
- model or system version;
- uncertainty or review indicators;
- any limitations the caller must understand.

### 13.2 Example 1 — Basic: Define a Pydantic request model

```python
from pydantic import BaseModel, ConfigDict, Field


class InspectionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    site: str = Field(min_length=1, max_length=80)
    machine_type: str = Field(min_length=1, max_length=80)
    temperature_c: float
    vibration_mm_s: float = Field(ge=0)
    runtime_hours: float = Field(ge=0)
    days_since_service: int = Field(ge=0)
```

`extra="forbid"` means that unexpected fields are rejected. This can catch spelling mistakes and prevent callers from assuming that unsupported fields are used.

The numerical constraints are illustrative input checks. Real range limits should be agreed with domain experts and documented with units.

### 13.3 Example 2 — Intermediate: Define a response schema

```python
from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    prediction: int = Field(ge=0, le=1)
    estimated_probability: float = Field(ge=0, le=1)
    model_version: str
    review_required: bool
    notice: str
```

The field name `estimated_probability` is more precise than `confidence`. A probability emitted by a model is not automatically a calibrated measure of confidence.

### 13.4 Example 3 — Advanced: Expose health, readiness, and prediction separately

```python
import logging

from fastapi import FastAPI, HTTPException

from app.schemas import InspectionRequest, PredictionResponse

logger = logging.getLogger(__name__)


def create_app(service) -> FastAPI:
    app = FastAPI(
        title="Equipment Inspection API",
        version="1.0.0",
    )

    @app.get("/health")
    def health():
        return {"status": "alive"}

    @app.get("/ready")
    def ready():
        return {
            "status": "ready",
            "model_version": service.model_version,
        }

    @app.post(
        "/predict",
        response_model=PredictionResponse,
    )
    def predict(request: InspectionRequest):
        try:
            return service.predict(request)
        except Exception as exc:
            logger.exception("Prediction service failed")
            raise HTTPException(
                status_code=503,
                detail="Prediction is temporarily unavailable.",
            ) from exc

    return app
```

The endpoints have different purposes:

- `/health` indicates that the application process can respond.
- `/ready` indicates that the required prediction component has been initialized.
- `/predict` validates a request and performs the application task.

In a production service, readiness may also check required dependencies. Avoid making a health endpoint perform expensive model inference on every probe. Map known service errors to documented status codes; do not convert every possible exception into the same response. Keep diagnostic details in protected logs rather than returning stack traces to clients.

### 13.5 Choose status codes intentionally

| Situation | Typical status |
|---|---:|
| Successful request | `200` |
| Invalid request body | `422` in a typical FastAPI validation flow |
| Missing authentication | `401` |
| Authenticated but not permitted | `403` |
| Requested resource does not exist | `404` |
| Rate limit exceeded | `429` |
| Temporary dependency or service failure | `503` |
| Unexpected server-side failure | `500` |

The exact behavior depends on the API contract and framework. Document the errors clients can expect.

---

## 14. Integrate Components Through Maintainable Application Code

A project should not become one enormous file that reads data, trains a model, handles HTTP, and calls external APIs.

### 14.1 Example project structure

```text
equipment-ai-project/
|
├── app/
│   ├── __init__.py
│   ├── api.py
│   ├── config.py
│   ├── data.py
│   ├── schemas.py
│   └── service.py
|
├── scripts/
│   └── train.py
|
├── data/
│   ├── README.md
│   └── equipment_inspections.csv
|
├── artifacts/
│   ├── model.joblib
│   └── manifest.json
|
├── tests/
│   ├── test_data.py
│   ├── test_service.py
│   └── test_api.py
|
├── docs/
│   ├── architecture.md
│   ├── model_card.md
│   └── decisions/
|
├── .github/
│   └── workflows/
│       └── tests.yml
|
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── README.md
└── requirements.txt
```

The structure is an example, not a mandatory template. Use a layout that matches the project's size.

### 14.2 Example 1 — Basic: Put configuration in one place

```python
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    model_path: str
    model_version: str

    @classmethod
    def from_environment(cls):
        model_path = os.getenv(
            "MODEL_PATH",
            "artifacts/model.joblib",
        )
        model_version = os.getenv(
            "MODEL_VERSION",
            "inspection-baseline-1",
        )

        return cls(
            model_path=model_path,
            model_version=model_version,
        )
```

Configuration can differ between development, testing, and deployment without editing the source code.

### 14.3 Example 2 — Intermediate: Keep model prediction out of the API route

```python
import pandas as pd


class InspectionService:
    def __init__(self, pipeline, model_version: str):
        self.pipeline = pipeline
        self.model_version = model_version

    def predict(self, request):
        row = request.model_dump()
        frame = pd.DataFrame([row])

        prediction = int(self.pipeline.predict(frame)[0])
        classes = list(self.pipeline.classes_)

        if 1 not in classes:
            raise RuntimeError(
                "The model does not contain the positive class."
            )

        probabilities = self.pipeline.predict_proba(frame)[0]
        positive_index = classes.index(1)
        estimated_probability = float(
            probabilities[positive_index]
        )

        return {
            "prediction": prediction,
            "estimated_probability": estimated_probability,
            "model_version": self.model_version,
            "review_required": True,
            "notice": (
                "Prototype prediction; qualified human review is required."
            ),
        }
```

The service accepts a validated request object and returns application data. It does not need to know about HTTP status codes.

### 14.4 Example 3 — Advanced: Inject dependencies

The `create_app(service)` pattern shown earlier is an example of dependency injection.

Instead of creating a real model inside every route or test, the application receives the dependency from outside.

Benefits:

- tests can provide a fake service;
- the API can be tested without a model artifact;
- the service can be replaced without rewriting route definitions;
- startup code controls which model version is loaded.

This is especially useful when an application depends on a database, a model, a vector store, or an external API.

---

## 15. Test the System at Multiple Levels

A single test type cannot verify the whole application.

### 15.1 The testing layers

| Test type | What it checks | Example |
|---|---|---|
| Unit test | One function or class in isolation | Data validation rejects a missing column |
| Component test | A group of related functions | Model service converts a request into a prediction |
| API test | HTTP contract and route behavior | Invalid request returns 422 |
| Integration test | Multiple real components work together | API loads a locally saved model |
| End-to-end test | User journey across the system | Submit a record and inspect the returned response |
| Regression test | Previously working behavior remains correct | Known evaluation examples still pass |

### 15.2 Test deterministic behavior without paid APIs

Tests should not need a real foundation-model API key or a network connection for every run.

Use:

- fake clients;
- mock services;
- temporary files;
- small synthetic fixtures;
- fixed expected outputs;
- dependency injection.

A separate controlled integration test can use a live external API when authorized. It should not be confused with the ordinary offline test suite.

### 15.3 Example 1 — Basic: Test a validation function

```python
import pandas as pd
import pytest


def test_validate_columns_rejects_missing_target():
    frame = pd.DataFrame(
        {
            "record_id": ["A-1"],
            "site": ["north"],
        }
    )

    with pytest.raises(ValueError, match="missing required columns"):
        validate_columns(frame)
```

The test verifies one specific failure condition.

### 15.4 Example 2 — Intermediate: Test the service with a fake model

```python
class FakePipeline:
    classes_ = [0, 1]

    def predict(self, frame):
        return [1]

    def predict_proba(self, frame):
        return [[0.15, 0.85]]


def test_service_returns_prediction_and_model_version():
    service = InspectionService(
        pipeline=FakePipeline(),
        model_version="test-model",
    )

    request = InspectionRequest(
        site="north",
        machine_type="pump",
        temperature_c=65.0,
        vibration_mm_s=2.5,
        runtime_hours=900.0,
        days_since_service=35,
    )

    result = service.predict(request)

    assert result["prediction"] == 1
    assert result["estimated_probability"] == 0.85
    assert result["model_version"] == "test-model"
    assert result["review_required"] is True
```

This test does not measure real model quality. It verifies how the service handles a model-like dependency.

### 15.5 Example 3 — Advanced: Test the HTTP contract

```python
from fastapi.testclient import TestClient


def test_prediction_endpoint_returns_expected_contract():
    service = InspectionService(
        pipeline=FakePipeline(),
        model_version="test-model",
    )
    client = TestClient(create_app(service))

    response = client.post(
        "/predict",
        json={
            "site": "north",
            "machine_type": "pump",
            "temperature_c": 65.0,
            "vibration_mm_s": 2.5,
            "runtime_hours": 900.0,
            "days_since_service": 35,
        },
    )

    assert response.status_code == 200

    body = response.json()
    assert body["prediction"] == 1
    assert body["model_version"] == "test-model"
    assert body["review_required"] is True
```

FastAPI's `TestClient` can exercise the application without starting a separate server process. The test still checks the HTTP route, request validation, and response serialization.

### 15.6 A practical test plan

At minimum, consider tests for:

- valid request;
- missing required field;
- wrong field type;
- invalid numeric range;
- unexpected extra field;
- missing model artifact;
- model service failure;
- response schema;
- health and readiness behavior;
- data schema mismatch;
- unknown category at inference;
- no live API calls during offline tests.

---

## 16. Make the Project Reproducible

Reproducibility means that another engineer can understand and recreate the important parts of the system under documented conditions.

It does not mean that every external service will return identical output forever. Hosted model providers may update models, and floating-point computations can vary across environments.

### 16.1 What should be recorded?

| Item | Why it matters |
|---|---|
| Python version | Language/runtime compatibility |
| Dependency versions | Library behavior and model compatibility |
| Source-code revision | Which code produced the result |
| Dataset version or hash | Which data was used |
| Split strategy and random seed | How evaluation records were selected |
| Model artifact and version | Which model is being served |
| Feature schema | What the model expects |
| Prompt version | Which instructions were used |
| Embedding model and index version | Compatibility of RAG vectors and queries |
| Environment configuration | Differences between development and deployment |
| Evaluation report | Evidence associated with the release |

### 16.2 Dependency management

A basic `requirements.txt` might look like:

```text
fastapi
uvicorn[standard]
pydantic
pandas
numpy
scikit-learn
joblib
pytest
httpx
```

For a reproducible project, define and test a supported environment, then record exact versions using a lock file or a pinned requirements file.

A command such as `pip freeze` can record the current environment, but it may include unrelated packages. Prefer a deliberate dependency-management approach and review the resulting file.

### 16.3 Example 1 — Basic: Use a virtual environment

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

A virtual environment isolates project dependencies from other Python projects.

### 16.4 Example 2 — Intermediate: Record the environment

```bash
python --version
python -m pip --version
python -m pip freeze > environment_snapshot.txt
```

The snapshot is useful for diagnosis. Review it before treating it as the project's official dependency specification.

### 16.5 Example 3 — Advanced: Record data and model metadata

```python
import json
import platform
from pathlib import Path

import numpy
import pandas
import sklearn


def write_environment_manifest(
    output_path: Path,
    dataset_id: str,
    model_version: str,
) -> None:
    manifest = {
        "dataset_id": dataset_id,
        "model_version": model_version,
        "python": platform.python_version(),
        "numpy": numpy.__version__,
        "pandas": pandas.__version__,
        "scikit_learn": sklearn.__version__,
    }

    output_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )
```

This is a small example. A real manifest should also record the data hash, feature schema, training configuration, evaluation results, and source-code revision.

### 16.6 Reproducibility for LLM and RAG projects

Record at least:

- provider and model identifier;
- API or SDK version;
- prompt version;
- structured-output schema version;
- embedding model;
- chunking configuration;
- retrieval configuration;
- corpus or index version;
- evaluation dataset;
- relevant API parameters;
- date of evaluation.

Do not assume that a model name alone guarantees an identical hosted model forever. Check provider documentation for model-version and lifecycle information.

---

## 17. Package and Release the Application

A project that works only inside one developer's active terminal is difficult to hand over.

### 17.1 Configuration belongs outside the code

Use environment variables for environment-specific settings such as:

- model artifact path;
- service port;
- log level;
- external API keys;
- database connection settings;
- provider and model identifiers.

Never commit real secrets in `.env`, notebooks, screenshots, test fixtures, or logs.

### 17.2 Docker as a reproducible runtime

A container image can package:

- the Python runtime;
- dependencies;
- application code;
- required runtime artifacts.

It does not automatically make an application secure, correct, or fully reproducible. The base image, dependencies, configuration, model artifact, and external services still matter.

### 17.3 Example 1 — Basic: Build and run an image

```bash
docker build -t equipment-ai:local .
docker run --rm -p 8000:8000 equipment-ai:local
```

The image tag is a local label. For a release, use a versioned tag and record the image digest where appropriate.

### 17.4 Example 2 — Intermediate: Use a Dockerfile

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --system app \
    && useradd --system --gid app app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY artifacts/ ./artifacts/

USER app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

This is a teaching example. A production Dockerfile should also consider:

- pinned or digest-qualified base images;
- dependency pinning;
- build cache and multi-stage builds;
- vulnerability scanning;
- non-root execution;
- a minimal build context;
- health checks and graceful shutdown;
- whether model artifacts should be baked into the image or mounted securely.

The example assumes that `artifacts/model.joblib` and its manifest exist before the image is built.

### 17.5 Example 3 — Advanced: Exclude local and sensitive files

A `.dockerignore` file might contain:

```text
.git
.venv
__pycache__
.pytest_cache
.env
.env.*
!.env.example
*.pyc
notebooks/
data/private/
```

Review exclusions carefully. If the service needs a model artifact at runtime, do not accidentally exclude the approved artifact directory. If the application needs source documents, decide how they are delivered and protected.

---

## 18. Continuous Integration and Release Gates

Continuous Integration (CI) automatically runs checks when code changes.

A simple workflow can:

1. check out the repository;
2. configure Python;
3. install dependencies;
4. run tests;
5. report success or failure.

### 18.1 Example 1 — Basic: Run checks locally

```bash
python -m compileall app
python -m pytest -q
```

A local check is useful, but it does not replace an automated workflow that runs on repository changes.

### 18.2 Example 2 — Intermediate: Add a GitHub Actions test workflow

Create `.github/workflows/tests.yml`:

```yaml
name: Python tests

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Check out repository
        uses: actions/checkout@v6

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -r requirements.txt

      - name: Run tests
        run: python -m pytest -q
```

This workflow is a starting point. Check the current official action versions and project runtime before adopting it. The workflow should not require a paid API key for ordinary unit tests.

### 18.3 Example 3 — Advanced: Define a release gate

A project can define a release gate such as:

```text
A release candidate may proceed only when:

[ ] Code compiles
[ ] Unit tests pass
[ ] API tests pass
[ ] Evaluation report is reviewed
[ ] Model/data/prompt versions are recorded
[ ] No secrets are committed
[ ] Docker image builds
[ ] Container starts and readiness check passes
[ ] README and limitations are current
[ ] Responsible-use review is complete
```

For a small student project, some checks may be manual. The important point is that release decisions should be based on explicit evidence.

---

## 19. Logging, Monitoring, and Failure Handling

A working demo shows one successful path. An engineered application must also help developers diagnose failures.

### 19.1 Logging

Useful log fields may include:

- timestamp;
- severity;
- request or correlation ID;
- endpoint or operation;
- model or index version;
- processing duration;
- outcome category;
- safe error code.

Avoid logging:

- API keys;
- passwords;
- full private documents;
- unnecessary personal information;
- complete request bodies by default.

### 19.2 Metrics

Depending on the application, useful operational metrics include:

- request count;
- success and error rates;
- latency percentiles;
- timeout count;
- model-loading failures;
- external API failure count;
- token usage and estimated cost;
- retrieval empty-result rate;
- human override or escalation rate.

A model metric such as F1-score is not an operational metric. Both are useful, but they answer different questions.

### 19.3 Example 1 — Basic: Use a module logger

```python
import logging

logger = logging.getLogger(__name__)


def load_artifact(path):
    logger.info("Loading model artifact")

    try:
        artifact = load_trusted_model(path)
    except FileNotFoundError:
        logger.exception("Model artifact was not found")
        raise

    logger.info("Model artifact loaded")
    return artifact
```

The example logs the operation without printing the model file's contents or any credentials.

### 19.4 Example 2 — Intermediate: Measure request duration

```python
from time import perf_counter


def timed_prediction(service, request):
    started = perf_counter()

    try:
        return service.predict(request)
    finally:
        elapsed_seconds = perf_counter() - started
        logger.info(
            "Prediction operation completed",
            extra={
                "duration_seconds": round(elapsed_seconds, 4),
            },
        )
```

A production system should distinguish successful and failed outcomes in its structured logs. The `finally` block runs in both cases, so it should not imply success.

### 19.5 Example 3 — Advanced: Separate service health from model quality

A service may be healthy from an infrastructure perspective while the model's performance has degraded.

| Monitoring area | Example signal |
|---|---|
| Service health | Process responds to health probe |
| Readiness | Required model or index is loaded |
| API reliability | Error rate and timeout rate |
| Data quality | Missing fields or unexpected categories |
| Data drift | Input distribution changes |
| Model quality | Delayed labels show lower recall |
| RAG quality | Relevant source retrieval rate falls |
| LLM quality | More unsupported answers or invalid outputs |
| Human workflow | More overrides or escalations |

Monitoring does not replace periodic evaluation. Some quality metrics require ground-truth labels that arrive later.

---

## 20. Security, Privacy, and Data Governance

AI applications process data and may call external services. Security must be considered across the complete system.

### 20.1 Protect credentials

- Store secrets outside source code.
- Use `.env` only for local development.
- Use an appropriate secret store in deployed environments.
- Restrict credentials to the required project and permissions.
- Rotate a credential if it is exposed.
- Do not include secrets in logs or screenshots.

### 20.2 Protect data

- Collect only data required for the task.
- Confirm that the team is authorized to use the dataset.
- Remove or protect unnecessary identifiers.
- Restrict access to raw data and model artifacts.
- Understand the data-handling terms of any external API.
- Define retention and deletion behavior.
- Avoid sending private data to a provider without authorization.

### 20.3 Protect the application boundary

- Validate every API request.
- Enforce authentication and authorization where needed.
- Apply rate limits appropriate to the service.
- Avoid exposing internal stack traces to clients.
- Keep dependencies updated.
- Do not load untrusted serialized model files.
- Treat uploaded files and retrieved documents as untrusted input.
- Apply document permissions before retrieval content reaches a model.

### 20.4 Example 1 — Basic: Keep a local secret out of Git

A `.gitignore` file should include:

```text
.env
.env.*
!.env.example
.venv/
__pycache__/
*.pyc
```

An `.env.example` file may show variable names and placeholder values, but never real credentials.

### 20.5 Example 2 — Intermediate: Validate a file path

Do not allow an API caller to provide an arbitrary filesystem path and then read it without checks.

```python
from pathlib import Path


def resolve_document_path(
    documents_root: Path,
    requested_name: str,
) -> Path:
    root = documents_root.resolve()
    candidate = (root / requested_name).resolve()

    if root not in candidate.parents:
        raise ValueError("Requested path is outside the document directory.")

    if not candidate.is_file():
        raise FileNotFoundError("Document was not found.")

    return candidate
```

This is one defensive check, not a complete file-upload security design. A real service should also restrict file types, size, content parsing, access rights, and storage location.

### 20.6 Example 3 — Advanced: Enforce authorization before retrieval

Conceptual pseudocode:

```python
def answer_for_user(user, question):
    allowed_document_ids = permission_service.allowed_documents(
        user_id=user.id
    )

    retrieved = retriever.search(
        question=question,
        allowed_document_ids=allowed_document_ids,
    )

    return answer_service.generate(
        question=question,
        evidence=retrieved,
    )
```

The retriever receives the allowed document set. The model is not asked to decide whether the user is authorized.

---

## 21. Responsible AI and Human Oversight

A technically functional AI system may still be inappropriate for its intended use.

Responsible engineering asks:

- Who benefits from the system?
- Who may be harmed by errors?
- What happens when the system is wrong?
- Can users understand the output?
- Can a person challenge or override it?
- Is the data representative of intended use?
- Is the system being used outside its tested scope?

### 21.1 Validity, reliability, and limitations

A model's evaluation results apply to the evaluated data and setup. They do not automatically generalize to:

- a different population;
- a new site;
- a new device type;
- a changed data collection process;
- a different language;
- a new model or prompt version.

Document the intended use and known limitations.

### 21.2 Human review

Human review is especially important when the system may affect:

- safety;
- health;
- finances;
- employment;
- access to services;
- legal or disciplinary outcomes;
- important operational decisions.

A review step must be meaningful. A human should have enough information, authority, and time to question the system—not merely approve every result automatically.

### 21.3 Example 1 — Basic: Communicate a limitation

Weak message:

> The machine is safe.

Better message:

> The prototype did not flag this record for inspection. This is a model output based on the supplied features, not a safety certification. Follow the organization's approved inspection procedure.

The second message avoids turning a prediction into a guarantee.

### 21.4 Example 2 — Intermediate: Create a small risk register

| Risk | Possible impact | Mitigation | Evidence |
|---|---|---|---|
| Missing or invalid sensor value | Incorrect prediction | Input validation and error response | Validation tests |
| Data leakage | Inflated evaluation | Split before fitting preprocessing | Training code review |
| Model artifact mismatch | Runtime failure or changed output | Manifest and compatibility checks | Startup tests |
| Sensitive data in logs | Privacy exposure | Log metadata, not full records | Log review |
| LLM unsupported answer | Misleading guidance | Grounding, citation checks, human review | Evaluation cases |

### 21.5 Example 3 — Advanced: Make a go/no-go decision

A project team should be able to say:

- **Go for a classroom demonstration:** the prototype works on synthetic data and its limitations are clear.
- **Do not deploy for real operational decisions:** the dataset is synthetic, domain validation is absent, and the model has not been approved for safety use.

A decision not to deploy can be the correct engineering outcome. The purpose of evaluation is not to justify deployment at any cost.

---

## 22. Documentation Is Part of the Product

A project is not maintainable if only its original authors know how to run it.

### 22.1 README structure

A useful project README should include:

1. project name and purpose;
2. problem statement and intended users;
3. features and non-goals;
4. architecture diagram;
5. repository structure;
6. prerequisites;
7. installation instructions;
8. configuration and environment variables;
9. data preparation instructions;
10. model training or index-building command;
11. how to run the application;
12. API endpoint examples;
13. how to run tests;
14. evaluation results;
15. limitations and responsible-use notes;
16. troubleshooting guidance.

### 22.2 Supporting documents

Depending on the project, include:

| Document | Purpose |
|---|---|
| `architecture.md` | Components, interfaces, and data flow |
| `data_card.md` | Dataset origin, fields, limitations, and permitted use |
| `model_card.md` | Model purpose, evaluation, intended use, and limitations |
| `api.md` | Endpoint contract and example requests |
| `runbook.md` | Startup, shutdown, troubleshooting, and recovery |
| `decisions/` | Important architecture decisions and trade-offs |
| `evaluation_report.md` | Metrics, test setup, failures, and interpretation |

### 22.3 Example 1 — Basic: Write a useful project summary

A good opening paragraph answers:

- What does the application do?
- Who is it for?
- What input does it accept?
- What output does it produce?
- Is it a prototype or a deployed service?

Avoid describing only the technology stack. “Built with Python, FastAPI, and scikit-learn” does not explain the problem the project solves.

### 22.4 Example 2 — Intermediate: Document a reproducible workflow

```markdown
## Run locally

1. Create a virtual environment.
2. Install dependencies from `requirements.txt`.
3. Place the approved dataset in the documented data directory.
4. Run the training command.
5. Confirm that the model and manifest were created.
6. Start the API.
7. Open the API documentation page.
8. Run the test suite.
```

Replace generic descriptions with the exact commands used by your project.

### 22.5 Example 3 — Advanced: Document an architecture decision

A short Architecture Decision Record (ADR) can contain:

```markdown
# ADR-001: Use a scikit-learn Pipeline for preprocessing and prediction

## Status
Accepted

## Context
The model uses numeric and categorical input features.
Training and inference must apply the same transformations.

## Decision
Use a scikit-learn Pipeline containing a ColumnTransformer
and the selected classifier.

## Consequences
- Preprocessing is fitted on training data.
- The complete pipeline can be persisted.
- Inference uses the same transformation steps.
- The artifact requires compatible library versions.
```

An ADR explains why a decision was made, not only what code was written.

---

## 23. Engineering Review and Technical Defense

The technical defense is an opportunity to demonstrate that the team understands its system and can justify its decisions.

A strong defense is not a sales pitch. It is an evidence-based engineering explanation. Every team member should understand the overall architecture and be able to explain the components and decisions for which they were responsible.

### 23.1 Suggested demonstration sequence

1. **Problem:** Explain the user and problem.
2. **Scope:** State what the system does and does not do.
3. **Architecture:** Show the major components and data flow.
4. **Data:** Explain source, schema, validation, and limitations.
5. **AI component:** Explain why the selected model or AI approach is appropriate.
6. **Evaluation:** Show the baseline, metrics, test setup, and failure analysis.
7. **API/application:** Demonstrate a valid request and an invalid request.
8. **Reproducibility:** Show setup instructions, dependencies, and container or CI evidence.
9. **Testing:** Run the test suite and explain what it covers.
10. **Responsible use:** Explain risks, safeguards, and human oversight.
11. **Reflection:** Identify what you would improve next.

### 23.2 Engineering review questions

**Problem and scope**

- What specific problem does the project solve?
- Who is the intended user?
- What is outside the scope?
- Why is an AI approach justified?

**Data pipeline**

- Where did the data come from?
- What does each important field mean?
- How did you handle missing and invalid values?
- How did you avoid leakage?
- What are the dataset limitations?

**AI/ML component**

- What baseline did you use?
- Why did you select this model?
- Which preprocessing steps are fitted?
- Which metric matters most and why?
- What kinds of errors does the model make?
- What happens when an input category is unfamiliar?

**LLM/RAG component, if used**

- Why was an LLM or RAG appropriate?
- How are prompts versioned?
- How are structured outputs validated?
- How are retrieved sources selected and cited?
- What happens when evidence is missing?
- How are API costs, latency, and privacy handled?

**API and software engineering**

- What are the main endpoints?
- How are requests validated?
- What errors can a client receive?
- How is the model or index loaded?
- How are dependencies and configuration managed?
- Which tests run without external services?

**Reproducibility and operations**

- Can another engineer run the project from the README?
- Which Python and package versions were used?
- How is the model or index version identified?
- What does CI check?
- How would you diagnose a failed request?

**Responsible use**

- What is the most important limitation?
- Who reviews consequential outputs?
- What data should never be logged or sent to an external provider?
- Under what conditions should the system not be used?

### 23.3 Example 1 — Basic: Defend a metric

Weak answer:

> We used accuracy because it is common.

Stronger answer:

> We report accuracy for an overall summary, but we also report precision and recall for the inspection class. A missed inspection may have a different consequence from an unnecessary inspection, so we interpret these errors separately.

The stronger answer connects a metric to the problem.

### 23.4 Example 2 — Intermediate: Defend an architecture choice

Question:

> Why did you use a Pipeline instead of manually scaling the training and API inputs?

A defensible answer:

> The pipeline keeps the fitted preprocessing steps and estimator together. It reduces the risk that inference applies a different transformation from training. It also allows us to persist and test the complete prediction workflow as one artifact.

### 23.5 Example 3 — Advanced: Defend a limitation honestly

Question:

> Your model performs well on the supplied dataset. Can it now be used to make real maintenance decisions?

A defensible answer:

> No. The current dataset is synthetic and intended for teaching. The evaluation demonstrates the implementation workflow, not real-world validity. A real deployment would require authorized operational data, domain review, representative evaluation, monitoring, and an approved human decision process.

Being able to explain why a system should not yet be deployed is part of engineering competence.

---

## 24. Responsible Use of AI Coding Assistants

AI coding assistants can accelerate development, but they can also generate incorrect assumptions, insecure code, outdated API usage, or tests that merely confirm the generated implementation.

The developer remains responsible for the project.

### 24.1 Useful tasks for an AI coding assistant

You may ask an assistant to:

- explain an unfamiliar library function;
- draft a first version of a data-validation function;
- suggest edge cases for a Pydantic schema;
- generate test ideas from a written requirement;
- review a Dockerfile for obvious issues;
- explain a failing traceback;
- help structure documentation;
- compare two implementation approaches.

### 24.2 A responsible workflow

1. State the requirement and constraints.
2. Ask for a small, reviewable change.
3. Inspect the generated diff.
4. Verify API usage against official documentation.
5. Check error handling and security.
6. Run formatting, type checks, and tests where applicable.
7. Add tests that would fail if the implementation were wrong.
8. Understand the code before committing it.
9. Record important design decisions.
10. Never provide secrets or unauthorized private data.

### 24.3 Example 1 — Basic: Ask for an explanation

Useful request:

> Explain why `OneHotEncoder(handle_unknown="ignore")` is used in this preprocessing pipeline. Give one example of an unseen category and explain the trade-off.

This helps you understand an existing decision.

### 24.4 Example 2 — Intermediate: Ask for tests before implementation

Useful request:

> Here is the request schema and its acceptance criteria. Suggest tests for valid input, missing fields, negative values, unexpected fields, and boundary values. Do not change the application code yet.

Tests derived from requirements can expose missing cases before implementation.

### 24.5 Example 3 — Advanced: Review generated code critically

Before accepting an AI-generated change, ask:

- Does it preserve the project's architecture?
- Does it introduce a new dependency?
- Does it use the correct library version?
- Does it handle failure paths?
- Does it leak sensitive data?
- Are the tests independent of the implementation?
- Can I explain every important line?

Do not ask an AI assistant to invent evaluation results, fabricate a successful deployment, or claim that an untested system is production-ready.

---

## 25. Integrated Capstone Example: Equipment Inspection Decision-Support API

This section connects the course concepts through one continuous teaching example.

The example uses the synthetic equipment-inspection dataset introduced in earlier machine-learning and software-engineering work. Its purpose is to demonstrate integration—not to establish a real maintenance model.

### 25.1 Problem statement

A fictional maintenance team wants a prototype that accepts structured equipment readings and returns an inspection flag.

The system will:

- validate incoming readings;
- use a fitted preprocessing-and-classification pipeline;
- return a prediction and estimated probability;
- identify the model version;
- require human review;
- expose a documented API;
- support offline tests;
- record the training and evaluation setup.

It will not:

- control equipment;
- certify that equipment is safe;
- replace maintenance procedures;
- make autonomous shutdown decisions;
- claim real-world performance from synthetic data.

### 25.2 Dataset contract

The teaching dataset contains these fields:

| Field | Meaning |
|---|---|
| `record_id` | Unique record identifier |
| `site` | Categorical site label |
| `machine_type` | Categorical machine type |
| `temperature_c` | Temperature reading in Celsius |
| `vibration_mm_s` | Vibration reading |
| `runtime_hours` | Accumulated runtime |
| `days_since_service` | Days since the recorded service event |
| `needs_inspection` | Binary teaching target |

The dataset is synthetic. Its labels are not real maintenance evidence.

### 25.3 Architecture

```text
                         TRAINING
                         --------

equipment_inspections.csv
          |
          v
data.py: schema and quality checks
          |
          v
train.py: split + preprocessing + classifier
          |
          v
evaluation report
          |
          v
model.joblib + manifest.json
          |
          | trusted release artifact
          v
                         INFERENCE
                         ---------

Client --> FastAPI --> InspectionRequest
                            |
                            v
                     InspectionService
                            |
                            v
                   Saved sklearn Pipeline
                            |
                            v
                     PredictionResponse
                            |
                            v
                     Client / Reviewer
```

### 25.4 Suggested project structure

```text
equipment-ai-project/
├── app/
│   ├── __init__.py
│   ├── api.py
│   ├── data.py
│   ├── schemas.py
│   └── service.py
├── scripts/
│   └── train.py
├── data/
│   └── equipment_inspections.csv
├── artifacts/
│   ├── model.joblib
│   └── manifest.json
├── tests/
│   ├── test_data.py
│   ├── test_service.py
│   └── test_api.py
├── .github/
│   └── workflows/
│       └── tests.yml
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

### 25.5 Implement data loading and validation

**`app/data.py`**

```python
from pathlib import Path

import pandas as pd

FEATURE_COLUMNS = [
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]
TARGET_COLUMN = "needs_inspection"

REQUIRED_COLUMNS = {
    "record_id",
    *FEATURE_COLUMNS,
    TARGET_COLUMN,
}


def load_training_data(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)

    if frame.empty:
        raise ValueError("Training data is empty.")

    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if frame["record_id"].isna().any():
        raise ValueError("record_id contains missing values.")

    if frame["record_id"].duplicated().any():
        raise ValueError("record_id must be unique.")

    if frame[TARGET_COLUMN].isna().any():
        raise ValueError("Target values cannot be missing.")

    allowed_labels = {0, 1, False, True}
    if not set(frame[TARGET_COLUMN].unique()).issubset(allowed_labels):
        raise ValueError("Target must contain only binary labels.")

    return frame
```

**Explanation**

- The data-loading function has one responsibility.
- The identifier is checked but not included in the feature list.
- The target must follow the expected binary contract.
- The function fails clearly instead of silently changing the data.

A real project should add domain-specific checks for units, plausible ranges, and source-system quality.

### 25.6 Train and evaluate a complete pipeline

**`scripts/train.py`**

```python
import json
import platform
from pathlib import Path

import joblib
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.data import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    load_training_data,
)


def build_pipeline() -> Pipeline:
    numeric_columns = [
        "temperature_c",
        "vibration_mm_s",
        "runtime_hours",
        "days_since_service",
    ]
    categorical_columns = ["site", "machine_type"]

    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessing = ColumnTransformer(
        transformers=[
            ("numeric", numeric, numeric_columns),
            ("categorical", categorical, categorical_columns),
        ]
    )

    return Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_path = project_root / "data" / "equipment_inspections.csv"
    artifact_dir = project_root / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    frame = load_training_data(data_path)
    X = frame[FEATURE_COLUMNS]
    y = frame[TARGET_COLUMN].astype(int)

    if y.nunique() != 2:
        raise ValueError("Training requires both target classes.")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)
    probabilities = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(
            precision_score(y_test, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y_test, predictions, zero_division=0)
        ),
        "f1": float(
            f1_score(y_test, predictions, zero_division=0)
        ),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
    }

    model_path = artifact_dir / "model.joblib"
    manifest_path = artifact_dir / "manifest.json"

    joblib.dump(pipeline, model_path)

    manifest = {
        "model_version": "inspection-baseline-1",
        "model_file": model_path.name,
        "python_version": platform.python_version(),
        "feature_columns": FEATURE_COLUMNS,
        "target_column": TARGET_COLUMN,
        "random_state": 42,
        "test_size": 0.20,
        "metrics": metrics,
    }

    manifest_path.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(metrics, indent=2))
    print(f"Saved model to: {model_path}")
    print(f"Saved manifest to: {manifest_path}")


if __name__ == "__main__":
    main()
```

**What this example demonstrates**

1. The dataset is validated before training.
2. The identifier is excluded from the feature matrix.
3. The split is created before fitting preprocessing.
4. The numeric and categorical transformations are part of the pipeline.
5. The test set is used for evaluation after fitting.
6. The model and a basic manifest are saved separately.

This example is a baseline workflow. A more complete project should add cross-validation, data hashing, dependency versions, model comparison, error analysis, and a reviewed model-release process. The sample dataset has both target classes in the held-out split; a general training script should check that both classes are present before calculating ROC-AUC.

### 25.7 Define the API schemas

**`app/schemas.py`**

```python
from pydantic import BaseModel, ConfigDict, Field


class InspectionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    site: str = Field(min_length=1, max_length=80)
    machine_type: str = Field(min_length=1, max_length=80)
    temperature_c: float
    vibration_mm_s: float = Field(ge=0)
    runtime_hours: float = Field(ge=0)
    days_since_service: int = Field(ge=0)


class PredictionResponse(BaseModel):
    prediction: int = Field(ge=0, le=1)
    estimated_probability: float = Field(ge=0, le=1)
    model_version: str
    review_required: bool
    notice: str
```

The request schema is an API contract. It should match the model's feature contract, including units and field meanings.

### 25.8 Implement the application service

**`app/service.py`**

```python
import pandas as pd


class InspectionService:
    def __init__(self, pipeline, model_version: str):
        self.pipeline = pipeline
        self.model_version = model_version

    def predict(self, request):
        frame = pd.DataFrame([request.model_dump()])

        prediction = int(self.pipeline.predict(frame)[0])
        classes = list(self.pipeline.classes_)

        if 1 not in classes:
            raise RuntimeError(
                "The loaded model does not contain class 1."
            )

        probabilities = self.pipeline.predict_proba(frame)[0]
        positive_index = classes.index(1)
        probability = float(probabilities[positive_index])

        return {
            "prediction": prediction,
            "estimated_probability": probability,
            "model_version": self.model_version,
            "review_required": True,
            "notice": (
                "Synthetic teaching prototype; human review is required."
            ),
        }
```

The service:

- converts the validated request into a one-row DataFrame;
- uses the saved pipeline for prediction;
- selects the probability associated with class `1`;
- returns the model version;
- makes the human-review requirement explicit.

The probability is a model output. It should not be described as calibrated confidence unless calibration has been evaluated.

### 25.9 Create the FastAPI application

**`app/api.py`**

```python
import logging

from fastapi import FastAPI, HTTPException

from app.schemas import InspectionRequest, PredictionResponse

logger = logging.getLogger(__name__)


def create_app(service) -> FastAPI:
    app = FastAPI(
        title="Equipment Inspection API",
        version="1.0.0",
    )

    @app.get("/health")
    def health():
        return {"status": "alive"}

    @app.get("/ready")
    def ready():
        return {
            "status": "ready",
            "model_version": service.model_version,
        }

    @app.post(
        "/predict",
        response_model=PredictionResponse,
    )
    def predict(request: InspectionRequest):
        try:
            return service.predict(request)
        except Exception as exc:
            logger.exception("Prediction failed")
            raise HTTPException(
                status_code=503,
                detail="Prediction is temporarily unavailable.",
            ) from exc

    return app
```

The application factory accepts a service rather than loading a model directly inside the route. This makes the API easier to test.

### 25.10 Load a trusted artifact at startup

**`app/main.py`**

```python
import json
import os
from pathlib import Path

import joblib

from app.api import create_app
from app.service import InspectionService


project_root = Path(__file__).resolve().parents[1]
model_path = Path(
    os.getenv(
        "MODEL_PATH",
        str(project_root / "artifacts" / "model.joblib"),
    )
)
manifest_path = model_path.with_name("manifest.json")

if not model_path.is_file():
    raise RuntimeError("Model artifact is missing.")

if not manifest_path.is_file():
    raise RuntimeError("Model manifest is missing.")

manifest = json.loads(
    manifest_path.read_text(encoding="utf-8")
)

# Only load an artifact from a trusted, verified source.
pipeline = joblib.load(model_path)

service = InspectionService(
    pipeline=pipeline,
    model_version=manifest["model_version"],
)

app = create_app(service)
```

A real release process should verify artifact provenance and compatibility before loading. Do not expose an endpoint that accepts arbitrary serialized model files.

### 25.11 Test the API without a real model artifact

**`tests/test_api.py`**

```python
from fastapi.testclient import TestClient

from app.api import create_app
from app.service import InspectionService


class FakePipeline:
    classes_ = [0, 1]

    def predict(self, frame):
        return [1]

    def predict_proba(self, frame):
        return [[0.20, 0.80]]


def build_client():
    service = InspectionService(
        pipeline=FakePipeline(),
        model_version="test-model",
    )
    return TestClient(create_app(service))


def valid_payload():
    return {
        "site": "north",
        "machine_type": "pump",
        "temperature_c": 65.0,
        "vibration_mm_s": 2.5,
        "runtime_hours": 900.0,
        "days_since_service": 35,
    }


def test_health_endpoint():
    client = build_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_prediction_endpoint():
    client = build_client()

    response = client.post(
        "/predict",
        json=valid_payload(),
    )

    assert response.status_code == 200
    assert response.json()["prediction"] == 1
    assert response.json()["model_version"] == "test-model"
    assert response.json()["review_required"] is True


def test_missing_field_is_rejected():
    client = build_client()
    payload = valid_payload()
    payload.pop("machine_type")

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_unknown_field_is_rejected():
    client = build_client()
    payload = valid_payload()
    payload["unexpected"] = "value"

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
```

The fake pipeline makes the API tests fast and independent of a trained artifact. The tests verify the HTTP contract, not the classifier's real predictive quality.

### 25.12 Run the application

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Train the model:

```bash
python -m scripts.train
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

Run tests:

```bash
python -m pytest -q
```

The training command requires the documented dataset file. The API command requires a compatible model artifact and manifest created by the training workflow.

### 25.13 What the integrated example demonstrates

| Course concept | Where it appears |
|---|---|
| Python modules and functions | `app/` and `scripts/` |
| Pandas | Data loading and inference DataFrame |
| Data validation | `app/data.py` |
| Train/test split | `scripts/train.py` |
| Preprocessing pipeline | `ColumnTransformer` and `Pipeline` |
| Model evaluation | Classification metrics |
| Model persistence | `joblib` artifact |
| Reproducibility | Manifest and fixed split seed |
| Pydantic | Request and response schemas |
| FastAPI | Health, readiness, and prediction endpoints |
| Dependency injection | `create_app(service)` |
| pytest | Offline API tests |
| Docker and CI | Packaging and automated checks |
| Responsible AI | Human-review requirement and synthetic-data limitation |

This example is intentionally small enough to understand. It is not a production-ready predictive-maintenance product.

---

## 26. Common Integration Failures and How to Diagnose Them

| Failure | Likely cause | Diagnostic step | Better practice |
|---|---|---|---|
| Training works but API fails | Missing artifact or incompatible dependencies | Check startup logs and manifest | Validate artifact at startup |
| API accepts data but model crashes | Feature names or types differ | Inspect request and training schemas | Share one feature contract |
| Evaluation score is suspiciously high | Leakage or duplicate records | Audit split and features | Split before fitting transformations |
| Predictions change after deployment | Different preprocessing or package versions | Compare manifests and environments | Persist pipeline and environment metadata |
| Container starts but endpoint fails | Missing model, configuration, or runtime dependency | Inspect container logs and readiness | Test the built image |
| LLM output cannot be parsed | Unstructured or incomplete response | Inspect response status and schema errors | Use structured output and validation |
| RAG answer cites the wrong source | Retrieval or citation validation failure | Inspect retrieved chunk IDs and text | Validate citations and evaluate grounding |
| Tests require a paid API key | External calls are embedded in unit tests | Identify the network dependency | Inject fake clients |
| README commands do not work | Instructions were not tested | Follow them in a clean environment | Test the documented setup |
| Model claims exceed evidence | Synthetic or narrow evaluation data | Compare claims with dataset scope | Document limitations and intended use |

### 26.1 Debug by tracing the pipeline

When an output is wrong, do not immediately change the model.

Trace the system in order:

1. Was the correct input received?
2. Did validation interpret it correctly?
3. Did preprocessing produce the expected representation?
4. Was the intended model or index loaded?
5. Did the AI component produce the expected intermediate output?
6. Did business logic change or misinterpret the result?
7. Did the API serialize the correct response?
8. Did the user interface explain the output correctly?

This sequence helps isolate the failure instead of changing multiple components at once.

---

## 27. Common Project Mistakes

1. **Starting with technology instead of a problem.**  
   Select a technique only after defining the user and task.

2. **Making the scope too large.**  
   A small complete system is stronger than many unfinished features.

3. **Treating a notebook as the final application.**  
   Move reusable logic into modules and expose a clear interface.

4. **Skipping a baseline.**  
   Without a baseline, improvement is difficult to justify.

5. **Using the test set during development.**  
   Repeated tuning on the test set weakens the final evaluation.

6. **Fitting preprocessing before splitting.**  
   This can leak information from evaluation data.

7. **Duplicating preprocessing logic.**  
   Use a reusable pipeline or shared transformation component.

8. **Ignoring the API contract.**  
   A model input schema and API request schema must agree.

9. **Returning raw model objects.**  
   Return a documented, validated response.

10. **Testing only the happy path.**  
    Invalid requests and dependency failures matter.

11. **Making unit tests call paid APIs.**  
    Use fake clients and separate controlled integration tests.

12. **Committing secrets or private data.**  
    Check the repository, notebook outputs, logs, and screenshots.

13. **Assuming Docker guarantees reproducibility.**  
    Dependencies, data, artifacts, configuration, and external services still need versioning.

14. **Loading untrusted serialized artifacts.**  
    Verify provenance and use an appropriate persistence format.

15. **Reporting only one aggregate metric.**  
    Explain error types and relevant data slices.

16. **Treating a fluent LLM response as correct.**  
    Validate structure, evidence, and task quality.

17. **Treating RAG as hallucination-free.**  
    Retrieval and citation checks reduce some risks but do not guarantee correctness.

18. **Writing documentation at the last minute.**  
    Documentation should evolve with the project.

19. **Using AI-generated code without understanding it.**  
    Review, test, and explain the code before accepting it.

20. **Claiming production readiness without evidence.**  
    State exactly what was tested and what remains unverified.

---

## 28. Practical End-to-End Engineering Checklist

Use this checklist during project integration and engineering review.

### Problem and scope

- [ ] The problem and intended user are clear.
- [ ] The system's intended use is documented.
- [ ] Non-goals and out-of-scope uses are stated.
- [ ] Requirements have observable acceptance criteria.
- [ ] The chosen AI approach is justified.

### Data pipeline

- [ ] Data sources and permissions are documented.
- [ ] Input schema and field meanings are documented.
- [ ] Missing, invalid, and duplicate records are handled deliberately.
- [ ] Data lineage or version is recorded.
- [ ] Leakage risks have been reviewed.
- [ ] Training and inference feature contracts match.

### AI/ML component

- [ ] A baseline is reported.
- [ ] The model choice is justified.
- [ ] Preprocessing is part of the reusable pipeline.
- [ ] Evaluation uses an appropriate split or validation strategy.
- [ ] Relevant metrics and error types are reported.
- [ ] Limitations are documented.
- [ ] Model version and artifact provenance are recorded.

### LLM/RAG component, if applicable

- [ ] Prompts and schemas are versioned.
- [ ] API keys are protected.
- [ ] Timeouts and errors are handled.
- [ ] Structured outputs are validated.
- [ ] Retrieved evidence and citations are checked.
- [ ] Unanswerable questions are tested.
- [ ] Token usage, latency, and cost are considered.
- [ ] Privacy and access controls are enforced.

### API and application

- [ ] Request and response schemas are documented.
- [ ] Invalid requests are rejected.
- [ ] Error responses are predictable.
- [ ] Health and readiness behavior are defined.
- [ ] Application logic is separated from HTTP routes.
- [ ] Model or index version is visible where appropriate.

### Tests and reproducibility

- [ ] Unit tests cover deterministic logic.
- [ ] API tests cover valid and invalid requests.
- [ ] Offline tests do not require paid APIs.
- [ ] Dependencies and Python version are documented.
- [ ] Configuration is externalized.
- [ ] Data and model/index versions are recorded.
- [ ] Docker build and runtime are tested if included.
- [ ] CI runs the relevant checks.

### Security and responsible use

- [ ] No secrets are committed.
- [ ] Sensitive data is minimized and protected.
- [ ] Serialized artifacts come from trusted sources.
- [ ] Access control is enforced in application code.
- [ ] Logs avoid unnecessary private content.
- [ ] Human review is defined for consequential outputs.
- [ ] Intended use and limitations are communicated.

### Documentation and defense

- [ ] README setup instructions work in a clean environment.
- [ ] Architecture diagram matches the implementation.
- [ ] Evaluation report explains the results.
- [ ] Known limitations and failure cases are documented.
- [ ] Team members can explain the main design decisions.
- [ ] Demonstration evidence supports the project's claims.

---

## 29. Self-Check Questions

Try to answer these questions without looking back at the lecture.

### Project framing and architecture

1. What makes an AI project an end-to-end engineering system?
2. Why is a working model notebook not automatically a complete application?
3. What should a problem statement identify?
4. What is the difference between a functional and a non-functional requirement?
5. Why should acceptance criteria be testable?
6. Why should a project define non-goals?
7. When is deterministic programming preferable to machine learning?
8. When is RAG more appropriate than a prompt-only application?
9. Why should a project avoid adding every AI technique by default?
10. What is a trust boundary in an AI application?

### Data and model integration

11. What is a data contract?
12. What information is useful for data lineage?
13. What is data leakage?
14. Why should preprocessing be fitted only on training data?
15. Why should identifiers be reviewed before they are used as model features?
16. What is the purpose of a baseline?
17. Why is a scikit-learn Pipeline useful?
18. Why should a model artifact have a manifest?
19. What information should be recorded about a training dataset?
20. Why is loading an untrusted `joblib` file dangerous?

### Evaluation and APIs

21. Why is model evaluation different from application evaluation?
22. When might recall be more important than accuracy?
23. What is slice-based evaluation?
24. Why should a RAG system evaluate retrieval and generation separately?
25. What is the purpose of a Pydantic request schema?
26. What is the difference between `/health` and `/ready`?
27. Why should API routes avoid containing all business logic?
28. What does dependency injection make easier?
29. Why should API errors be documented?
30. Why should a prediction response identify the model version?

### Testing, reproducibility, and operations

31. What is the difference between a unit test and an end-to-end test?
32. Why should ordinary unit tests avoid paid external API calls?
33. What does reproducibility mean in an AI project?
34. Why is `pip freeze` not always an ideal dependency specification?
35. What should be recorded for an LLM or RAG application?
36. What does CI automate?
37. Why does a Docker image not guarantee that an application is correct?
38. What is the difference between service health and model quality?
39. Which information should not appear in logs?
40. Why should a README be tested in a clean environment?

### Responsible use and technical defense

41. Why is human review important for consequential decisions?
42. What is the difference between a model prediction and a safety guarantee?
43. Why should document permissions be enforced before RAG generation?
44. What should you verify before accepting AI-generated code?
45. What evidence should a team present during a technical defense?
46. Why can a decision not to deploy be a valid engineering outcome?
47. What is an architecture decision record?
48. How would you diagnose a model that works in training but fails behind an API?
49. How would you explain a limitation without undermining the value of a prototype?
50. What does it mean to defend an engineering decision with evidence?

---

## 30. Key Terminology

| Term | Definition |
|---|---|
| End-to-end system | A connected solution covering the user problem, data, AI component, application, evaluation, and operation |
| Problem statement | A concise description of the problem, user, input, expected output, and intended benefit |
| Functional requirement | A behavior the system must provide |
| Non-functional requirement | A quality or constraint such as performance, security, reliability, or maintainability |
| Acceptance criterion | A testable condition used to decide whether a requirement is met |
| Architecture | The structure of system components and their relationships |
| Data contract | An agreement describing the expected structure and meaning of data |
| Data lineage | Information about data origin and transformations |
| Data leakage | Unavailable or evaluation information influencing model training |
| Baseline | A simple reference approach used to judge improvement |
| Pipeline | A sequence of transformations and an estimator treated as one reusable workflow |
| Model artifact | A saved model or fitted pipeline used for inference |
| Model manifest | Metadata describing a model artifact and its creation |
| Inference | Applying a trained model to new input |
| API contract | The documented request, response, and error behavior of an API |
| Dependency injection | Supplying a component's dependencies from outside rather than constructing them internally |
| Unit test | A test of a small component in isolation |
| Integration test | A test that verifies multiple components work together |
| End-to-end test | A test of a complete user or system workflow |
| Reproducibility | The ability to recreate a documented workflow under stated conditions |
| CI | Continuous Integration; automated checks triggered by code changes |
| Observability | The ability to understand system behavior through logs, metrics, and traces |
| Drift | A change in input data or relationships that may affect model behavior |
| Human in the loop | A workflow where a person reviews, approves, or overrides AI output |
| Model card | Documentation describing a model's purpose, evaluation, and limitations |
| Data card | Documentation describing a dataset's origin, content, use, and limitations |
| ADR | Architecture Decision Record; a short document explaining an important technical decision |
| Technical defense | An evidence-based explanation and justification of the project's design and results |

---

## 31. Official Documentation and Further Learning

The project should use the current documentation for the versions and services it actually depends on. APIs, SDKs, model identifiers, and framework behavior can change.

### Python and data engineering

- [Python documentation](https://docs.python.org/3/)
- [Pandas documentation](https://pandas.pydata.org/docs/)
- [NumPy documentation](https://numpy.org/doc/)

### Machine learning

- [scikit-learn user guide](https://scikit-learn.org/stable/user_guide.html)
- [scikit-learn Pipeline and composite estimators](https://scikit-learn.org/stable/modules/compose.html)
- [scikit-learn model persistence](https://scikit-learn.org/stable/model_persistence.html)
- [scikit-learn model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html)

The model-persistence guide explains that formats based on pickle, including joblib, can execute arbitrary code when loaded. It also discusses compatibility and safer alternatives. Only load trusted artifacts.

### API development and validation

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [HTTPX documentation](https://www.python-httpx.org/)

### Testing and software quality

- [pytest documentation](https://docs.pytest.org/)
- [Python logging documentation](https://docs.python.org/3/library/logging.html)
- [Python packaging user guide](https://packaging.python.org/)

### Containers and CI

- [Docker build best practices](https://docs.docker.com/build/building/best-practices/)
- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- [Docker multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
- [GitHub Actions: Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)

### Responsible AI

- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [NIST AI RMF Playbook](https://airc.nist.gov/airmf-resources/playbook/)

The NIST framework is a resource for thinking about AI risks across system context, measurement, and management. A student project does not need to claim formal compliance to benefit from documenting risks and safeguards.

### LLM and RAG engineering

- [OpenAI API documentation](https://developers.openai.com/api/docs/)
- [OpenAI text generation](https://developers.openai.com/api/docs/guides/text)
- [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
- [OpenAI embeddings](https://developers.openai.com/api/docs/guides/embeddings)
- [OpenAI retrieval](https://developers.openai.com/api/docs/guides/retrieval)
- [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [Official OpenAI Python SDK](https://github.com/openai/openai-python)

### What to read first

For a traditional ML API project, start with scikit-learn pipelines and model persistence, FastAPI testing, Docker best practices, and the GitHub Actions Python guide.

For an LLM/RAG project, also review the provider's current API documentation, structured outputs, embeddings, retrieval, evaluation, rate limits, and data controls.

---

## 32. Final Takeaway

> **The quality of an AI project is not measured only by the model it contains. It is measured by how well the complete system solves a defined problem, how reliably it behaves, how honestly it is evaluated, how safely it is used, and how clearly another engineer can understand and reproduce it.**

A strong AI engineer can explain:

- what problem the system solves;
- why a particular AI approach was selected;
- where the data comes from;
- how the model or retrieval system was evaluated;
- how the application validates and handles requests;
- how the system is tested and reproduced;
- what can go wrong;
- what the system must not be used for;
- which decisions require human responsibility.

The final project is an opportunity to demonstrate the full engineering journey—from Python code and data preparation to an AI-enabled application that can be tested, reviewed, explained, and responsibly maintained.

**The final standard is not “the demo worked once.” The final standard is “we understand what we built, can show evidence that it works within its stated limits, and can explain how another engineer can run and review it.”**


---

## 33. Bridge to Week 18 — Final Examination

Week 18 is the final examination. It brings the course back to the central theme: **Programming for AI as an engineering discipline**.

The capstone has shown how the course topics connect in a complete system. As you review the course, be prepared to explain both individual concepts and how they work together.

| Course foundation | Questions to be able to answer |
|---|---|
| Python programming | Can you write, debug, and organize readable Python code? |
| Data structures and numerical computing | Can you select appropriate structures and use NumPy/Pandas effectively? |
| Data ingestion and preprocessing | Can you validate, clean, transform, and inspect data? |
| Machine learning | Can you define features and targets, train a pipeline, and evaluate it correctly? |
| AI software engineering | Can you organize a project, manage dependencies, configure it, and test it? |
| APIs and deployment | Can you expose a validated service and explain how it is packaged? |
| LLM application engineering | Can you design prompts, validate structured outputs, and handle API failures? |
| Embeddings and RAG | Can you explain chunking, semantic retrieval, grounding, citations, and evaluation? |
| End-to-end engineering | Can you justify architecture, reproducibility, documentation, and responsible-use decisions? |

The most important preparation strategy is to understand the *reason* behind each engineering practice.

For example:

- Do not only memorize that preprocessing belongs in a pipeline; understand how it prevents training/inference mismatch and leakage.
- Do not only memorize API status codes; understand how they communicate different failure conditions to a client.
- Do not only memorize RAG metrics; understand what retrieval quality measures and what it cannot prove about generated answers.
- Do not only memorize Docker commands; understand which parts of the runtime environment the image captures and which external dependencies remain.
- Do not only memorize a model metric; understand how the metric relates to the consequences of different errors.

The final examination and project defense assess the same underlying ability from different angles: **can you explain, implement, evaluate, and responsibly engineer an AI-enabled software system?**
