# AI-216 – Programming for Artificial Intelligence

## Lab 13: Model Inference & APIs

**Semester:** Fall 2026  
**Week #:** 13  
**Topic:** Training vs. Inference, Model Serialization, HTTP, REST, JSON, FastAPI & Pydantic

---

## 1. Objective

The objective of this lab is to help students move from a trained machine-learning workflow to a **prediction service that other applications can use**.

Students will work with a fitted scikit-learn pipeline and learn to:

- separate model training from model inference;
- save and load a complete model pipeline;
- record model metadata and feature information;
- define validated API input and output using Pydantic;
- build a FastAPI application;
- implement `/health` and `/predict` endpoints;
- test successful and invalid API requests.

This lab reinforces the idea that **a model becomes an application component when it can be accessed through a reliable, documented, and testable interface**.

---

## 2. Background

In previous weeks, you learned how to build and evaluate machine-learning workflows and how to organize Python projects using modules, dependencies, configuration, logging, and tests.

A fitted model is not automatically available to a dashboard, mobile application, or another backend service. We need a way for another application to send new input data and receive a prediction.

A simplified model-serving workflow is:

```text
Training data
    ↓
Fit preprocessing + model
    ↓
Evaluate the fitted workflow
    ↓
Save the complete pipeline
    ↓
Load the saved artifact in an API service
    ↓
Receive a JSON request
    ↓
Validate input with Pydantic
    ↓
Run inference
    ↓
Return a JSON prediction response
```

In this lab, you will build an **Equipment Inspection Prediction API**. The service will receive information about a machine and return a model prediction indicating whether the machine requires inspection.

The supplied equipment dataset is synthetic teaching data carried forward from earlier labs. It is intended for programming practice only; it is not real maintenance evidence and must not be used for real-world maintenance or safety decisions.

### What you will practice

- Model training vs. inference
- Model serialization with `joblib`
- Model metadata and feature contracts
- HTTP methods and status codes
- JSON request and response bodies
- Pydantic request and response models
- FastAPI routes and automatic documentation
- Health checks and prediction endpoints
- API testing with `pytest` and `TestClient`

---

## 3. Tools & Libraries

- Python 3.10 or later
- VS Code or another Python IDE
- Git and GitHub (mandatory for submission)
- NumPy
- Pandas
- scikit-learn
- joblib
- FastAPI
- Pydantic v2
- Uvicorn
- pytest
- HTTPX

Install the dependencies from the supplied `requirements.txt`:

```bash
python -m venv .venv
```

Activate the virtual environment.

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

Install the packages:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Check the important package versions:

```bash
python -c "import sklearn, fastapi, pydantic; print('scikit-learn:', sklearn.__version__); print('FastAPI:', fastapi.__version__); print('Pydantic:', pydantic.__version__)"
```

The starter project includes a `README.md` with the setup commands and project structure. It also includes TODO markers and tests that act as executable specifications. The tests are expected to fail until the corresponding parts are implemented.

### Dataset

The project includes two CSV files:

| File | Purpose |
|---|---|
| `data/equipment_inspections.csv` | Labeled records used to train and evaluate the model |
| `data/new_equipment_readings.csv` | Unlabeled records for optional inference/batch-prediction practice |

The labeled dataset contains the target column `needs_inspection`. The API must not ask clients to provide this target because it is the value the model is expected to predict.

The field `record_id` is an identifier and must not be used as a model feature.

---

## 4. Tasks

### Task 1: Dataset Audit and Prediction Contract (Basic)

**Problem Statement**

Before creating an API, you must understand the data that the model expects.

Use Pandas to load:

```text
data/equipment_inspections.csv
```

Inspect the dataset and report:

1. Number of rows and columns
2. Column names and data types
3. Missing-value counts
4. Target distribution for `needs_inspection`
5. Categorical and numerical feature columns
6. Why `record_id` should be excluded from model features

Define the prediction input contract using these six features:

| Field | Expected type | Meaning |
|---|---|---|
| `site` | string | Site or location identifier |
| `machine_type` | string | Equipment category |
| `temperature_c` | number | Temperature in Celsius |
| `vibration_mm_s` | number | Vibration measurement |
| `runtime_hours` | number | Accumulated runtime in hours |
| `days_since_service` | integer | Days since the previous service |

The target is:

- `0` — no inspection required
- `1` — inspection required

**Your tasks**

1. Load the CSV with Pandas.
2. Display its shape, column names, data types, and missing-value counts.
3. Display the target class counts.
4. Separate the target from the input features.
5. Exclude `record_id` from the feature matrix.
6. Write the request fields and their meanings in your project README.

**Focus Concepts**

- Data inspection
- Features vs. target
- Identifier columns
- Prediction-time feature availability
- API input contract

---

### Task 2: Build and Train a Complete ML Pipeline (Intermediate)

**Problem Statement**

A prediction API should use a fitted model. It should not train a new model every time a client sends a request.

Implement the training workflow in:

```text
app/training.py
```

Your pipeline must handle both numerical and categorical columns.

**Required design**

1. Use a numerical preprocessing pipeline with:
   - median imputation;
   - standard scaling.
2. Use a categorical preprocessing pipeline with:
   - most-frequent imputation;
   - one-hot encoding.
3. Use `handle_unknown="ignore"` in `OneHotEncoder`.
4. Combine the transformations with `ColumnTransformer`.
5. Combine preprocessing and `LogisticRegression` in one scikit-learn `Pipeline`.
6. Split the labeled dataset into training and test portions using:
   - `test_size=0.20`;
   - `random_state=42`;
   - `stratify=y`.
7. Fit the complete pipeline using only the training partition.
8. Calculate the test F1 score as an initial evaluation record.

Do not fit the imputer, scaler, or encoder on the complete dataset before the split. They must be fitted inside the pipeline using training data only.

**Focus Concepts**

- Training vs. inference
- `Pipeline`
- `ColumnTransformer`
- `SimpleImputer`
- `StandardScaler`
- `OneHotEncoder`
- `LogisticRegression`
- Stratified train/test split
- Leakage-safe preprocessing

---

### Task 3: Serialize the Model and Save Metadata (Intermediate)

**Problem Statement**

After training, the fitted pipeline must be saved so that a separate application process can load it later.

Implement `train_and_save()` in:

```text
app/training.py
```

Save the complete fitted pipeline to:

```text
artifacts/equipment_pipeline.joblib
```

Use `joblib.dump()` to save the pipeline.

Also create:

```text
artifacts/model_metadata.json
```

The metadata should include at least:

- `model_name`
- `model_version`
- `target`
- `features`
- `sklearn_version`
- `created_at_utc`
- `training_rows`
- `test_rows`
- `test_f1`
- `training_data`

Use JSON-compatible values. For example, convert NumPy numeric values to ordinary Python `int` or `float` values before writing metadata.

**Your tasks**

1. Create the `artifacts/` directory if it does not exist.
2. Save the fitted pipeline.
3. Write the metadata JSON file.
4. Load the saved artifact in a small verification step.
5. Confirm that the loaded pipeline can predict for a correctly shaped input row.

**Important security note**

Only load model artifacts from a trusted source. `joblib` uses pickle-based serialization, and loading an untrusted artifact can execute arbitrary code. Do not download an unknown `.joblib` file and load it simply because its filename looks familiar.

**Focus Concepts**

- Serialization and deserialization
- `joblib.dump()` and `joblib.load()`
- Model metadata
- Artifact paths
- Trusted model provenance
- Reproducibility

---

### Task 4: Define Pydantic Request and Response Models (Intermediate)

**Problem Statement**

An API receives data from external clients. You must not assume that every request contains valid fields or values.

Implement the Pydantic models in:

```text
app/schemas.py
```

Create the following models:

**A. `EquipmentReading`**

It must contain:

- `site`
- `machine_type`
- `temperature_c`
- `vibration_mm_s`
- `runtime_hours`
- `days_since_service`

Add suitable constraints using `Field`, such as:

- non-empty strings for `site` and `machine_type`;
- a reasonable teaching range for `temperature_c`;
- non-negative `vibration_mm_s`;
- non-negative `runtime_hours`;
- non-negative `days_since_service`.

Use `ConfigDict(extra="forbid")` so that unexpected fields are rejected.

**B. `PredictionResponse`**

It must contain:

- `prediction` — either `0` or `1`;
- `label` — either `"no_inspection"` or `"needs_inspection"`;
- `probability_needs_inspection` — a number between `0` and `1`;
- `model_version` — a string.

**C. `HealthResponse`**

It must contain:

- `status`;
- `model_loaded`;
- `model_version` (optional when unavailable).

**Your tasks**

1. Define the three Pydantic models.
2. Create one valid `EquipmentReading` object.
3. Try an invalid temperature value and observe the validation error.
4. Try adding an unexpected field and confirm that it is rejected.
5. Convert a valid model instance to a dictionary using `model_dump()`.

The numerical limits are teaching assumptions. A real service must use valid ranges justified by the equipment and sensor specifications.

**Focus Concepts**

- Pydantic `BaseModel`
- Type annotations
- `Field`
- `ConfigDict`
- Input validation
- Response schemas
- `model_dump()`

---

### Task 5: Create the FastAPI Application and `/health` Endpoint (Intermediate)

**Problem Statement**

Create a FastAPI application that loads the model once when the application starts.

Implement the application lifecycle in:

```text
app/main.py
```

Use FastAPI's lifespan mechanism to:

1. Load the model artifact and metadata at application startup.
2. Store them in `app.state`.
3. Keep the loaded model available for subsequent requests.
4. Release the references during application shutdown.

Do not call `joblib.load()` for every prediction request.

Now implement:

```http
GET /health
```

The health endpoint should:

- return a successful response when the model is loaded;
- include `status`, `model_loaded`, and `model_version`;
- return HTTP `503 Service Unavailable` if the model is not available.

**Focus Concepts**

- FastAPI application instance
- Lifespan
- Application state
- HTTP GET
- Health/readiness checks
- HTTP status codes
- Model loading at startup

---

### Task 6: Implement the `/predict` Endpoint (Advanced)

**Problem Statement**

The central task is to expose the fitted model through an HTTP endpoint.

Implement:

```http
POST /predict
```

The endpoint must accept an `EquipmentReading` request body and return a `PredictionResponse`.

**Required behavior**

1. Check whether the model is loaded. If not, return HTTP `503`.
2. Convert the validated request into a one-row Pandas DataFrame.
3. Arrange the columns in the exact order recorded in the model metadata.
4. Call the fitted pipeline's `predict()` method.
5. Call `predict_proba()` to obtain the positive-class probability.
6. Map the class to a readable label:
   - `0` → `"no_inspection"`
   - `1` → `"needs_inspection"`
7. Include the model version in the response.
8. Return a structured response that matches `PredictionResponse`.
9. Log unexpected inference failures on the server and return a safe HTTP `500` response without exposing an internal traceback to the client.

**Important**

- Do not call `.fit()` inside `/predict`.
- Do not reload the artifact inside `/predict`.
- Do not include `record_id` or `needs_inspection` in the request.
- Use the same fitted preprocessing pipeline that was saved during training.
- Do not describe the returned probability as a guarantee.

**Example request**

```json
{
  "site": "north",
  "machine_type": "pump",
  "temperature_c": 72.5,
  "vibration_mm_s": 2.4,
  "runtime_hours": 12500.0,
  "days_since_service": 90
}
```

**Example response shape**

```json
{
  "prediction": 1,
  "label": "needs_inspection",
  "probability_needs_inspection": 0.82,
  "model_version": "2026.1"
}
```

The probability above is only an illustrative example. Your local model will produce its own result.

**Focus Concepts**

- HTTP POST
- Pydantic request body
- Pandas feature row
- Model inference
- `predict()` and `predict_proba()`
- Response models
- Error handling
- Model versioning

---

### Task 7: Test the Prediction API (Advanced)

**Problem Statement**

A working route is not enough. You must verify that the service behaves correctly for both valid and invalid requests.

Use:

```python
from fastapi.testclient import TestClient
```

Write tests in:

```text
tests/
```

At minimum, test the following cases:

1. `GET /health` returns HTTP `200` when the model is loaded.
2. `GET /health` returns the model version.
3. A valid `POST /predict` request returns HTTP `200`.
4. The prediction is either `0` or `1`.
5. The label matches one of the allowed labels.
6. The probability is between `0` and `1`.
7. The response includes the model version.
8. An invalid numeric field is rejected with HTTP `422`.
9. A missing required field is rejected with HTTP `422`.
10. An unexpected field is rejected with HTTP `422`.
11. A request missing a required field is rejected with HTTP `422`.
12. The service returns HTTP `503` if the model artifact is unavailable.

Do not assert that a particular input must always produce a particular class. The objective is to test the API contract and response validity, not to turn a synthetic model into a prediction competition.

Run the tests:

```bash
python -m pytest -v
```

**Focus Concepts**

- `pytest`
- FastAPI `TestClient`
- API integration tests
- Validation errors
- HTTP status assertions
- Response schema testing
- Model availability

---

### Task 8: Run the Service and Test It as a Client (Advanced)

**Problem Statement**

Now run your application as a local HTTP service and interact with it as an external client.

From the project root, first train and save the model:

```bash
python train_model.py
```

Then start the API:

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Use Swagger UI to:

1. Inspect the `/health` endpoint.
2. Execute a health check.
3. Inspect the `/predict` request schema.
4. Submit a valid prediction request.
5. Submit an invalid request and inspect the validation response.
6. Record the HTTP status code and response structure.

Also test the API with `curl` or a Python HTTP client.

**Your README must document:**

- how to install dependencies;
- how to train and save the model;
- how to run the API;
- the `/health` endpoint;
- the `/predict` request fields;
- an example response;
- how to run the test suite.

**Focus Concepts**

- Uvicorn
- Local API server
- Swagger UI
- HTTP client
- API documentation
- Developer handoff

---

### Task 9 (Optional Challenge): Batch Prediction Endpoint

**Problem Statement**

A monitoring application may need to submit several readings together rather than sending one HTTP request per reading.

Create an optional endpoint:

```http
POST /predict/batch
```

It should:

1. Accept a list of `EquipmentReading` objects.
2. Reject an empty list.
3. Apply the same fitted pipeline to all rows.
4. Return one prediction result for each input record.
5. Preserve the order of the submitted records.
6. Add a reasonable maximum batch size.
7. Include automated tests for valid and invalid batch requests.

You may use:

```text
data/new_equipment_readings.csv
```

to inspect a small set of unlabeled inference records. Remember that the CSV includes `record_id`, which is not a model feature. It also contains missing feature values and categories not seen during training. Decide whether your batch endpoint should reject incomplete records or extend the request schema to accept `null` for fields that the fitted pipeline can impute. Do not send non-standard JSON `NaN` values.

**Focus Concepts**

- Batch inference
- List validation
- DataFrame construction
- Vectorized prediction
- Response lists
- API testing

---

## 5. GitHub Submission Checklist

Before submitting, ensure:

- Code is pushed to:

  ```text
  labs/week13/
  ```

- Your repository includes:
  - `README.md`
  - `requirements.txt`
  - `app/`
  - `train_model.py`
  - `tests/`
  - `data/` or clear instructions for obtaining the supplied data
  - `artifacts/` directory (the model artifact may be regenerated using the training script)
- Meaningful commit messages are used.
- The README explains:
  - the model's input features and target;
  - the purpose of model serialization;
  - how to train the model;
  - how to start the API;
  - how to call `/health` and `/predict`;
  - how to run the tests;
  - one challenge you faced and how you addressed it.
- No credentials, API keys, or private configuration values are committed.
- The project can be set up and run by another developer by following your README.

Do not commit your virtual environment. Follow the supplied `.gitignore` for generated files.

---

## 6. LinkedIn / Written Reflection (Required)

Write a **3–5 line reflection** covering:

- Why separating training from inference is important
- One challenge you faced while building the API
- How Pydantic validation improved your service
- How a prediction API connects a machine-learning model to a larger AI application

Students who prefer privacy may submit a written reflection instead of posting publicly.

---

## 7. Expected Learning Outcomes

After completing this lab, students should be able to:

- Distinguish model training from model inference
- Save and load a complete fitted scikit-learn pipeline
- Record model metadata and feature information
- Design validated request and response schemas using Pydantic
- Build a FastAPI application with `/health` and `/predict`
- Use HTTP and JSON to communicate with a prediction service
- Test valid and invalid API requests using `pytest` and `TestClient`
- Explain basic security, compatibility, and responsible-use considerations for model-serving systems

---
