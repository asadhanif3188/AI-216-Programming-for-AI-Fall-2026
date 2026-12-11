# AI-216: Programming for Artificial Intelligence

## Lab 12: AI Software Engineering — From ML Workflow to Maintainable Python Project

**Semester:** Fall 2026  
**Week:** 12  
**Topic:** Project structure, virtual environments, dependencies, configuration, logging, type hints, and automated testing

---

## 1. Objective

The objective of this lab is to help students transform a machine-learning workflow into a **maintainable, reproducible, and testable Python project**.

You will work with the equipment-inspection dataset used in the previous ML labs and organize the workflow using:

- Python modules and a package structure
- Virtual environments and dependency management
- `pyproject.toml` and editable installation
- Environment-based configuration
- Safe handling of secrets
- Structured logging
- Type hints and runtime input validation
- Automated tests with `pytest`

The central idea is that an AI project is more than a trained model. It also includes the code, environment, configuration, interfaces, and tests needed to run and maintain that model workflow.

---

## 2. Background

In the previous labs, you worked with tabular data, preprocessing pipelines, model training, and evaluation. A notebook or a single Python script can be enough while exploring an idea. However, a project becomes difficult to maintain when:

- data loading, feature preparation, training, and evaluation are mixed together;
- important file paths and settings are hard-coded;
- packages are installed globally without recording their versions;
- the application behaves differently on another computer;
- failures are reported only through informal print statements;
- reusable functions have unclear input and output expectations;
- code changes are not checked with automated tests.

In this lab, you will organize a small equipment-inspection ML workflow as a Python package.

### Dataset provided

The starter project includes `data/equipment_inspections.csv`, carried forward from the Week 10/11 equipment-inspection exercises.

| Property | Details |
|---|---|
| Number of records | 240 |
| Target column | `needs_inspection` |
| Target values | `0` and `1` |
| Identifier | `record_id` |
| Categorical features | `site`, `machine_type` |
| Numeric features | `temperature_c`, `vibration_mm_s`, `runtime_hours`, `days_since_service` |

The data contains missing values in some feature columns. Your preprocessing pipeline must handle them. `record_id` is an identifier and must not be used as a model feature.

**Important:** This is synthetic teaching data. It is not real maintenance evidence. Do not use its predictions to make actual maintenance, safety, or operational decisions.

### Starter project

The accompanying ZIP contains a project scaffold with:

- a `src/` package layout;
- `pyproject.toml`;
- `.gitignore` and `.env.example`;
- the dataset;
- starter modules with `TODO` markers;
- pytest files that describe expected behavior.

The starter tests are expected to fail until you implement the corresponding functions.

---

## 3. Tools & Libraries

- Python 3.10 or later
- VS Code or another Python IDE
- Terminal / command prompt
- Git and GitHub (mandatory for submission)
- `pandas`
- `scikit-learn`
- `joblib`
- `pytest`
- Python standard library: `venv`, `pathlib`, `os`, `logging`, and `dataclasses`

Install the packages through the project's dependency configuration rather than installing them globally.

---

## 4. Tasks

### Task 1: Inspect the ML Project and Understand Its Structure (Basic)

**Problem Statement**

You are given a starter project that contains a small equipment-inspection ML workflow. Before writing code, inspect the directory structure and identify the responsibility of each file.

**Your work**

1. Open the starter project in VS Code.
2. Inspect `pyproject.toml`, `.gitignore`, `.env.example`, `src/`, `tests/`, and `data/`.
3. Explain the purpose of the following directories/files in your own words:
   - `src/equipment_inspector/`
   - `tests/`
   - `data/`
   - `artifacts/`
   - `pyproject.toml`
   - `.gitignore`
4. Identify the module that should be responsible for:
   - application settings;
   - feature-column validation;
   - model pipeline construction;
   - logging configuration;
   - coordinating the training workflow.
5. Confirm that `record_id` is not included in the model feature list and that `needs_inspection` is the target.

**Deliverable**

Add a short “Project Structure” section to your project `README.md`. Explain the responsibility of each main module.

**Focus Concepts**

- Project organization
- Separation of concerns
- Python package structure
- Reusable AI application components

---

### Task 2: Create a Virtual Environment and Install Dependencies (Basic)

**Problem Statement**

A project should not depend on whichever packages happen to be installed globally on a developer's computer. Create an isolated environment and install the dependencies declared by the project.

**Your work**

1. Open a terminal in the starter project root.
2. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

3. Activate it using the command for your operating system.

   **Windows PowerShell**
   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   **Windows Command Prompt**
   ```bat
   .venv\Scripts\activate.bat
   ```

   **Linux/macOS**
   ```bash
   source .venv/bin/activate
   ```

4. Upgrade pip and install the project in editable mode with development dependencies:

   ```bash
   python -m pip install --upgrade pip
   python -m pip install -e ".[dev]"
   ```

5. Verify the active interpreter:

   ```bash
   python -c "import sys; print(sys.executable)"
   ```

6. Verify the installed packages:

   ```bash
   python -m pip show pandas scikit-learn pytest
   ```

7. Confirm that `.venv/` is excluded by `.gitignore`.

**Questions to answer in your README**

- Why should each project have its own virtual environment?
- What does `-e` mean in `pip install -e`?
- Why should `.venv/` normally not be pushed to GitHub?

**Focus Concepts**

- `venv`
- `pip`
- Editable installation
- Dependency isolation
- Reproducible setup

---

### Task 3: Implement the Feature Contract and Model Modules (Intermediate)

**Problem Statement**

The project should have a clear input contract and a reusable model-building function. Training code should not need to recreate the feature list or preprocessing steps in multiple places.

**Your work**

#### Part A — Feature contract

Open `src/equipment_inspector/features.py`.

1. Keep the feature names in `FEATURE_COLUMNS`.
2. Keep `needs_inspection` as `TARGET_COLUMN`.
3. Implement `validate_feature_columns(frame)`.
4. The function must raise a helpful `ValueError` if one or more required columns are missing.
5. Do not require `record_id` as a feature.

#### Part B — Model pipeline

Open `src/equipment_inspector/model.py`.

Build and return a scikit-learn `Pipeline` with the following design:

| Feature type | Required preprocessing |
|---|---|
| Numeric | Median imputation, then standard scaling |
| Categorical | Most-frequent imputation, then one-hot encoding |
| Final estimator | `LogisticRegression(max_iter=1000)` |

Use `ColumnTransformer` to combine the numeric and categorical transformations.

Configure the categorical encoder with:

```python
OneHotEncoder(handle_unknown="ignore")
```

This allows the pipeline to accept a category that was not present in its training data.

**Important:** Keep preprocessing inside the scikit-learn pipeline. Do not fit an imputer, scaler, or encoder on the complete dataset before splitting. This preserves the leakage-safe workflow studied in Week 11.

**Deliverable**

- Implement `validate_feature_columns()`.
- Implement `build_model()`.
- Run the feature and model tests in `tests/test_features.py` and `tests/test_model.py`.

**Focus Concepts**

- Feature contracts
- Modular code
- Type hints
- `Pipeline`
- `ColumnTransformer`
- Reusable preprocessing

---

### Task 4: Implement Configuration and Protect Secrets (Intermediate)

**Problem Statement**

The training workflow should not depend on hard-coded file paths, random seeds, or logging settings. These values should be configurable without editing the source code.

Open `src/equipment_inspector/config.py`.

**Your work**

1. Implement `Settings.from_env()`.
2. Read the following environment variables:

   | Variable | Default value |
   |---|---|
   | `DATA_PATH` | `data/equipment_inspections.csv` |
   | `MODEL_PATH` | `artifacts/equipment_model.joblib` |
   | `RANDOM_STATE` | `42` |
   | `LOG_LEVEL` | `INFO` |

3. Convert `RANDOM_STATE` to an integer.
4. Raise a clear `ValueError` if `RANDOM_STATE` is invalid.
5. Normalize `LOG_LEVEL` to uppercase and accept only:
   - `DEBUG`
   - `INFO`
   - `WARNING`
   - `ERROR`
   - `CRITICAL`
6. Return a `Settings` object containing `Path` objects for the file paths.
7. Review `.env.example` and `.gitignore`.

**Security requirements**

- Do not place real passwords, API keys, or tokens in source code.
- Do not commit a populated `.env` file.
- Do not print secrets while debugging.
- Remember that Python does not automatically load `.env` files. For this lab, set variables in your terminal or explain any optional loader you use.

**Focus Concepts**

- Environment variables
- `os.getenv()`
- Dataclasses
- Configuration validation
- Secret management
- `.gitignore`

---

### Task 5: Add Logging and Type Hints (Intermediate)

**Problem Statement**

A maintainable application should communicate what it is doing and make its function interfaces easier to understand.

**Your work**

#### Part A — Logging

Open `src/equipment_inspector/logging_config.py` and implement `configure_logging(level)`.

Configure a useful format containing:

- timestamp;
- log level;
- logger name;
- message.

Then add module-level loggers where appropriate:

```python
logger = logging.getLogger(__name__)
```

Use suitable log levels in your training workflow. For example:

- `INFO` for training start, completion, and artifact location;
- `WARNING` for a non-fatal unexpected condition;
- `ERROR` when an operation fails.

Do not log complete data records, credentials, or sensitive information.

#### Part B — Type hints

Review the public functions in `config.py`, `features.py`, `model.py`, and `train.py`.

1. Add or retain appropriate parameter and return annotations.
2. Use `Path`, `pd.DataFrame`, `Pipeline`, and `dict[str, float]` where suitable.
3. Ensure the annotations match what the functions actually return.
4. Remember that type hints do not automatically validate external data at runtime.

**Deliverable**

- Implement `configure_logging()`.
- Add consistent logging to the application.
- Ensure public function signatures communicate expected inputs and outputs.

**Focus Concepts**

- Python logging
- Logging levels
- Named loggers
- Type annotations
- Runtime validation

---

### Task 6: Write Automated Tests with pytest (Advanced)

**Problem Statement**

A project should be able to check important behavior automatically. The starter project includes tests that act as executable specifications.

**Your work**

Run the tests:

```bash
python -m pytest -v
```

Implement the required functions and make the tests pass.

#### Required test coverage

1. **Configuration tests**
   - Verify that environment variables are read correctly.
   - Verify that an invalid random seed is rejected.
   - Verify that an unsupported logging level is rejected.

2. **Feature-contract tests**
   - Verify that a complete feature frame is accepted.
   - Verify that a missing required feature column raises `ValueError`.
   - Verify that `record_id` is not a model feature.

3. **Model-interface tests**
   - Fit the pipeline on the supplied small test fixture.
   - Confirm that the number of predictions equals the number of input rows.
   - Confirm that the predictions contain only the expected binary labels.

4. **Boundary and robustness tests**
   - Review the test for an unseen category.
   - Explain why `handle_unknown="ignore"` matters when a future record contains a category not seen during training.

#### Extend the tests

Add at least:

- one parametrized test using `pytest.mark.parametrize`;
- one test that checks an expected exception with `pytest.raises`;
- one reusable fixture for test input data (you may extend `tests/conftest.py`).

**Deliverable**

- A passing test suite.
- A short explanation in the README of what each test module checks.

**Focus Concepts**

- Unit testing
- Assertions
- Fixtures
- Parametrization
- Exception testing
- Regression prevention

---

### Task 7: Integrate the End-to-End Training Workflow (Advanced)

**Problem Statement**

The modules should work together through one clear application entry point. Implement the training workflow in `src/equipment_inspector/train.py`.

**Your work**

Implement `train_model(settings)` so that it:

1. Reads the configured CSV using Pandas.
2. Validates the required feature columns.
3. Checks that the target column exists and contains no missing labels.
4. Uses `FEATURE_COLUMNS` for `X` and `TARGET_COLUMN` for `y`.
5. Excludes `record_id` from the feature matrix.
6. Splits the data into training and hold-out partitions using:
   - `test_size=0.20`;
   - `stratify=y`;
   - `random_state=settings.random_state`.
7. Builds the pipeline using `build_model()`.
8. Fits the pipeline on the training partition only.
9. Calculates the following hold-out metrics:
   - F1-score;
   - balanced accuracy.
10. Creates the parent directory for the configured model path if it does not exist.
11. Saves the fitted pipeline using `joblib`.
12. Logs the major workflow steps and the metric values.
13. Returns a dictionary containing the metrics as floating-point values.

Run the application from the project root:

```bash
python -m equipment_inspector.train
```

The default output artifact should be saved to:

```text
artifacts/equipment_model.joblib
```

**Evaluation reminder:** This task is about integrating a software workflow. It is not a model competition. Do not repeatedly tune the model against the hold-out partition. Use the validation and model-selection practices from Week 11 when a real comparison is required.

**Deliverable**

- A working training entry point.
- A saved model artifact in the configured location.
- Log messages showing the main workflow stages.
- The returned F1-score and balanced accuracy.

**Focus Concepts**

- Application entry points
- Separation of concerns
- Model pipeline integration
- Reproducible configuration
- Logging
- Model serialization

---

### Task 8: Document the Project for Another Developer (Advanced)

**Problem Statement**

A project is not reproducible if another developer cannot understand how to install, configure, test, and run it.

Update the project `README.md`.

Include:

1. Project purpose and dataset description.
2. Project structure and module responsibilities.
3. Python version requirement.
4. Virtual-environment creation and activation commands.
5. Dependency installation command.
6. Environment variables and their defaults.
7. Test command.
8. Training command.
9. Expected model artifact location.
10. A note explaining that the dataset is synthetic and predictions are not real maintenance advice.

**Final verification**

Imagine that another student has cloned your repository on a fresh machine. Check whether your README gives them enough information to:

- create the environment;
- install dependencies;
- run tests;
- execute the training workflow.

**Focus Concepts**

- Technical documentation
- Reproducibility
- Developer experience
- Project handover

---

### Task 9 (Optional Challenge): Add a Reusable Inference Function

**Problem Statement**

The training workflow saves a model, but a future application will need to load the artifact and generate predictions for new records.

Create `src/equipment_inspector/inference.py`.

Your function should:

1. Accept a fitted pipeline and a DataFrame of new records.
2. Validate the required feature columns.
3. Select only the required features in the expected order.
4. Return predictions for all input rows.
5. Include type hints and useful error handling.

Add a test that includes an unseen category such as `site="remote"` or `machine_type="chiller"`.

You may also test a serialization round trip by saving and loading a model trained by your own project. Only load model files from trusted sources: `joblib` uses pickle-based serialization, and loading an untrusted artifact can execute code.

**Focus Concepts**

- Inference interfaces
- Input contracts
- Model persistence
- Robustness testing
- Training/inference consistency

---

## 5. GitHub Submission Checklist

Before submitting, ensure that:

- Your code is pushed to:

  ```text
  labs/week12/
  ```

- The repository contains the project structure, including:
  - `pyproject.toml`
  - `.gitignore`
  - `.env.example`
  - `README.md`
  - `data/`
  - `src/equipment_inspector/`
  - `tests/`
- Meaningful commit messages are used.
- The README explains setup, configuration, tests, and training.
- The test suite runs successfully.
- The training workflow runs successfully.
- No `.venv/`, populated `.env`, secrets, log files, or generated model artifacts are committed.
- The dataset is clearly identified as synthetic teaching data.

Suggested repository structure:

```text
labs/
└── week12/
    ├── README.md
    ├── pyproject.toml
    ├── .gitignore
    ├── .env.example
    ├── data/
    │   └── equipment_inspections.csv
    ├── src/
    │   └── equipment_inspector/
    │       ├── __init__.py
    │       ├── config.py
    │       ├── features.py
    │       ├── logging_config.py
    │       ├── model.py
    │       └── train.py
    └── tests/
        ├── conftest.py
        ├── test_config.py
        ├── test_features.py
        └── test_model.py
```

---

## 6. LinkedIn / Written Reflection (Required)

Write a **3–5 line reflection** covering:

- Which software-engineering practice made your ML project more reproducible?
- One challenge you faced while separating code into modules or writing tests.
- How configuration, logging, or testing will help when this project becomes an API in Week 13.

Students who prefer privacy may submit a written reflection instead of posting publicly.

---

## 7. Expected Learning Outcomes

After completing this lab, students should be able to:

- Organize an ML workflow into a maintainable Python package.
- Create and use an isolated virtual environment.
- Declare runtime and development dependencies.
- Configure a project through environment variables.
- Keep secrets out of source control.
- Use logging to record application behavior.
- Add type hints and validate important input contracts.
- Write automated tests using pytest.
- Integrate modules into a reproducible model-training workflow.
- Document a project so another developer can install, test, and run it.

---

## Lab 12 Key Message

**A model is only one part of an AI application. A dependable project also needs organized code, explicit dependencies, safe configuration, useful logs, clear interfaces, automated tests, and reproducible instructions.**
