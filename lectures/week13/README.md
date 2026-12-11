# AI-216: Programming for Artificial Intelligence

## Week 13 Lecture Handout — Model Inference & APIs

**Semester:** Fall 2026  
**Week:** 13  
**Theme:** Turn a trained machine-learning workflow into a prediction service that other applications can call

---

## 1. Why Week 13 Matters

In Week 10, we learned how to build a machine-learning workflow with scikit-learn. In Week 11, we learned how to evaluate that workflow and gather evidence about its performance. In Week 12, we organized AI code into maintainable Python projects with configuration, logging, dependencies, and tests.

A trained model is still only a Python object until another application can use it reliably.

Imagine that an equipment-monitoring application collects a new reading. The application should not need to know how the model was trained, which scikit-learn estimator was selected, or how missing values were imputed. It should be able to send a well-defined request and receive a clear prediction.

```text
Training workflow
    ↓
Fit preprocessing + model
    ↓
Evaluate the workflow
    ↓
Save a trusted model artifact
    ↓
                 Deployment boundary
    ↓
Load the artifact in a prediction service
    ↓
Receive an HTTP request containing JSON
    ↓
Validate the request with Pydantic
    ↓
Create the feature row
    ↓
Run model inference
    ↓
Return a structured JSON response
```

This is the transition from **model development** to **model serving**.

A model API is not simply a Python function with a URL attached to it. It has a contract with its clients. That contract must define:

- which inputs are accepted;
- what types and value ranges are allowed;
- which model version is serving predictions;
- what the response contains;
- how invalid requests and unavailable models are reported;
- how the service can be checked and tested.

This week introduces the foundations of that contract using HTTP, JSON, FastAPI, and Pydantic.

> **AI engineering question:** How can another application request a prediction without knowing the internal details of our training code?

### Connection to the course

| Earlier / upcoming week | Connection |
|---|---|
| Week 10 — Machine Learning Workflows | We already know how to fit a complete preprocessing-and-model pipeline. |
| Week 11 — Model Evaluation & Validation | We should serve a model only after examining its evaluation evidence and limitations. |
| Week 12 — AI Software Engineering | We use structured projects, dependencies, configuration, logging, type hints, and tests. |
| **Week 13 — Model Inference & APIs** | We serialize the fitted workflow and expose prediction functionality through HTTP. |
| Week 14 — Containers, Reproducibility & Intro to CI | We will package the service and its dependencies into a reproducible container. |

---

## 2. Week 13 Learning Outcomes

By the end of this lecture, you should be able to:

1. Explain the difference between model training and model inference.
2. Describe the role of a prediction service in an AI application.
3. Save and load a trained scikit-learn pipeline using model serialization.
4. Explain why the complete preprocessing-and-model pipeline should be persisted.
5. Identify the security and compatibility risks of loading serialized model artifacts.
6. Explain the basic client-server request/response cycle in HTTP.
7. Recognize common HTTP methods, status codes, headers, and request bodies.
8. Explain how REST-style endpoints organize API operations.
9. Read and construct JSON objects used for API requests and responses.
10. Define request and response schemas using Pydantic models.
11. Apply basic type and value constraints to incoming prediction data.
12. Create FastAPI path operations using Python functions and decorators.
13. Implement a `/health` endpoint and a `/predict` endpoint.
14. Use FastAPI's automatic API documentation to inspect and test endpoints.
15. Write introductory API tests using `pytest` and FastAPI's `TestClient`.
16. Explain common model-serving failures, security concerns, and responsible-use considerations.

### Scope of this lecture

This is an introductory model-serving lecture. We will build a small prediction API, but we will **not** attempt to cover every production deployment concern.

| We study in Week 13 | We leave for later study |
|---|---|
| Training vs. inference | Full cloud deployment |
| Model serialization | Model registries and automated promotion |
| HTTP and REST foundations | Advanced networking and gateway configuration |
| JSON request/response bodies | Streaming and real-time event systems |
| FastAPI and Pydantic | Advanced authentication and authorization systems |
| `/health` and `/predict` | Distributed inference and autoscaling |
| Basic API testing | Full load, stress, and chaos testing |
| Service structure | Docker and CI in Week 14 |

---

## 3. Environment and Tools

We will use the libraries introduced in earlier weeks and add FastAPI.

Install the packages in the course virtual environment:

```bash
python -m pip install numpy pandas scikit-learn joblib "fastapi[standard]" pytest httpx
```

If your system uses `python3`, substitute it for `python`.

Check the important package versions:

```bash
python -c "import sklearn, fastapi, pydantic; print('scikit-learn:', sklearn.__version__); print('FastAPI:', fastapi.__version__); print('Pydantic:', pydantic.__version__)"
```

The examples use the **Pydantic v2** API, including `model_dump()`. Do not mix Pydantic v1 examples that use older methods such as `.dict()` into the same project.

### What each tool does

| Tool | Role in our application |
|---|---|
| Python | Implements training and API logic |
| NumPy | Supports numerical operations |
| Pandas | Builds a named feature row for the model |
| scikit-learn | Provides the fitted preprocessing and prediction pipeline |
| joblib | Saves and loads the fitted Python model pipeline |
| FastAPI | Defines HTTP routes and runs the API application |
| Pydantic | Validates and describes request/response data |
| Uvicorn | Runs the ASGI application server |
| pytest | Runs automated tests |
| HTTPX | Provides the HTTP client used by FastAPI's `TestClient` |

The `[standard]` extra for FastAPI includes a convenient set of standard dependencies, including a server. We still list `httpx` explicitly because the testing examples use it.

---

# Part I — From Training to Inference

## 4. Training and Inference Are Different Activities

A machine-learning workflow has two important phases.

### 4.1 Training

During training, the algorithm learns from examples whose target values are known.

```text
Training data (features + known targets)
                ↓
       Preprocessing is fitted
                ↓
         Estimator is fitted
                ↓
       Evaluation is performed
                ↓
       A fitted workflow is saved
```

Training may involve:

- selecting the target and features;
- splitting data into training and evaluation sets;
- learning imputation values;
- learning category encodings;
- fitting model parameters;
- evaluating the resulting workflow;
- recording model and dependency information.

Training is usually performed offline, in a scheduled job, notebook, or controlled training environment. It does not need to happen every time a user asks for a prediction.

### 4.2 Inference

Inference means applying an already fitted model to new observations whose target values are not known.

```text
New observation
      ↓
Input validation
      ↓
Previously fitted preprocessing
      ↓
Previously fitted model
      ↓
Prediction
```

Inference should use the same learned transformations that were fitted during training. It should not calculate new imputation values or refit the model for each request.

### 4.3 Basic Example — Fit, Then Predict

```python
import numpy as np
from sklearn.linear_model import LogisticRegression

# Training examples: two numeric features per sample.
X_train = np.array([
    [20.0, 1.0],
    [25.0, 1.5],
    [60.0, 4.5],
    [70.0, 5.0],
])

y_train = np.array([0, 0, 1, 1])

model = LogisticRegression()
model.fit(X_train, y_train)

# A new observation has no known target.
X_new = np.array([[55.0, 4.0]])

prediction = model.predict(X_new)

print("Predicted class:", prediction[0])
```

**Explanation:**

- `fit()` learns model parameters from labeled training examples.
- `X_new` contains a new observation with the same two input features.
- `predict()` applies the fitted model; it does not train the model again.
- The new observation does not need a target value.

This is a small demonstration of the training/inference distinction. It is not a validated maintenance model.

### 4.4 Intermediate Example — Keep Training and Prediction Code Separate

A training function can create and fit a model:

```python
from sklearn.tree import DecisionTreeClassifier


def train_model(X_train, y_train):
    model = DecisionTreeClassifier(
        max_depth=3,
        random_state=42,
    )
    model.fit(X_train, y_train)
    return model
```

A separate prediction function can receive an already fitted model:

```python
def run_inference(model, X_new):
    return model.predict(X_new)
```

The second function does not need access to the training labels. It needs only:

- a fitted model;
- input data with the expected feature structure.

This separation makes it easier to test and deploy each responsibility independently.

### 4.5 Advanced Example — Why Inference Must Reuse Fitted Preprocessing

Suppose a training pipeline replaces missing temperatures with the **training-set median** and scales numeric columns. If the API calculates a new median from each incoming request, the same reading could be transformed differently depending on which other records arrive with it.

The correct approach is to persist the complete pipeline:

```python
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

workflow = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000)),
])

workflow.fit(X_train, y_train)

# The same fitted imputer, scaler, and model are used at inference.
predictions = workflow.predict(X_new)
```

The pipeline remembers the imputation and scaling parameters learned during `.fit()`. At inference time, it applies those learned values rather than fitting new transformations.

**Key idea:** A production prediction must use the same fitted preprocessing logic that was evaluated during model development.

---

## 5. What Is a Prediction Service?

A **prediction service** is a software component that makes a fitted model available to other applications.

For example, a monitoring dashboard may send equipment readings to a prediction service. The service validates the request, runs the model, and returns a prediction.

```text
Monitoring Dashboard
        |
        | HTTP request (JSON)
        v
+---------------------------+
| FastAPI Prediction Service|
|                           |
|  1. Validate input        |
|  2. Prepare feature row   |
|  3. Run fitted pipeline   |
|  4. Format response       |
+---------------------------+
        |
        | HTTP response (JSON)
        v
Monitoring Dashboard
```

### 5.1 Basic Example — A Python Function Is Not Yet an API

```python
def predict_inspection(model, reading):
    return model.predict([reading])[0]
```

This function can be called by other Python code in the same process. It does not automatically provide:

- a network address;
- an HTTP method;
- a JSON request format;
- input validation for remote clients;
- a standard response status code.

### 5.2 Intermediate Example — A Service Adds a Communication Boundary

A service defines an external contract:

```text
Request:
  site
  machine_type
  temperature_c
  vibration_mm_s
  runtime_hours
  days_since_service

Response:
  prediction
  label
  probability_needs_inspection
  model_version
```

The client does not need to know whether the server uses logistic regression, a random forest, or a different estimator. The client depends on the input and output contract—not the model's internal Python class.

### 5.3 Advanced Example — Separate Responsibilities

A maintainable prediction service keeps responsibilities distinct:

| Component | Responsibility |
|---|---|
| Training script | Fits and evaluates the workflow |
| Model artifact | Stores the fitted workflow |
| Metadata file | Records model identity and training information |
| Pydantic request model | Defines and validates accepted input |
| Prediction function | Converts valid input into model predictions |
| FastAPI route | Connects an HTTP request to application logic |
| Response model | Defines the public output contract |
| Tests | Verify expected service behavior |

Avoid putting the entire training process, data cleaning, model fitting, and HTTP handling into one large route function.

---

# Part II — Model Serialization and Artifacts

## 6. What Is Model Serialization?

**Serialization** converts an in-memory object into a representation that can be stored and later reconstructed. **Deserialization** loads that representation back into an object.

For a trained model:

```text
Fitted Python object
        |
        | serialize
        v
Model artifact on disk
        |
        | deserialize
        v
Fitted Python object in a later process
```

This lets us train a model once and use the fitted result in a separate inference process.

Common serialization choices include:

- `joblib`;
- Python's `pickle`;
- `cloudpickle`;
- `skops.io`;
- ONNX for supported models and workflows.

These formats have different compatibility, portability, and security properties. This lecture uses `joblib` for a familiar scikit-learn workflow, but it is not the best choice for every deployment.

### 6.1 Basic Example — Save and Load a Fitted Estimator

```python
import joblib
from sklearn.tree import DecisionTreeClassifier

X_train = [[1.0], [2.0], [7.0], [8.0]]
y_train = [0, 0, 1, 1]

model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

joblib.dump(model, "model.joblib")

loaded_model = joblib.load("model.joblib")

print(loaded_model.predict([[1.5], [7.5]]))
```

`joblib.dump()` writes the fitted object to a file. `joblib.load()` reconstructs the object so it can be used for inference.

### 6.2 Intermediate Example — Save the Complete Pipeline

A model is often more than the final estimator. It may depend on imputers, encoders, scalers, feature selectors, and other transformations.

```python
import joblib

# Assume `workflow` is a fitted scikit-learn Pipeline.
joblib.dump(
    workflow,
    "equipment_inspection_pipeline.joblib",
)

loaded_workflow = joblib.load(
    "equipment_inspection_pipeline.joblib"
)

predictions = loaded_workflow.predict(X_new)
```

Persisting the complete pipeline helps preserve the transformations used during training. Saving only the final estimator can cause the inference service to preprocess new records differently from the training workflow.

### 6.3 Advanced Example — Record Metadata Alongside the Artifact

A model file alone does not explain how or why the model was created.

A separate JSON metadata file can record useful information:

```python
import json
import sklearn
from datetime import datetime, timezone

metadata = {
    "model_name": "equipment-inspection-classifier",
    "model_version": "2026.1",
    "target": "needs_inspection",
    "features": [
        "site",
        "machine_type",
        "temperature_c",
        "vibration_mm_s",
        "runtime_hours",
        "days_since_service",
    ],
    "sklearn_version": sklearn.__version__,
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
    "training_data": "synthetic teaching dataset",
}

with open("model_metadata.json", "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=2)
```

A useful metadata record may also include:

- a reference to the training-data snapshot;
- the source-code revision or training script version;
- Python and dependency versions;
- validation metrics and the evaluation split strategy;
- feature names and their expected meaning;
- the model's intended use and known limitations.

Do not put credentials, private keys, or unnecessary personal data into model metadata.

### 6.4 Security Warning — Never Load an Untrusted Pickle-Based Artifact

<badge>Important security rule</badge>

`joblib` uses Python's pickle-based serialization mechanism. Loading a malicious or untrusted pickle-based file can execute arbitrary code.

Therefore:

- load artifacts only from a trusted and verified source;
- control who can replace model files;
- do not download a random model file and load it simply because its filename looks correct;
- protect artifact storage and deployment permissions;
- record model provenance and dependency versions.

The same warning applies to ordinary `pickle` and other pickle-based formats such as `cloudpickle`.

### 6.5 Compatibility Is Part of Reproducibility

A serialized scikit-learn model is not a universal, permanently portable file. Loading a model with different versions of scikit-learn or its dependencies may be unsupported and can produce errors or unexpected behavior.

For a reliable deployment, record and reproduce the environment used to train the model.

| Record | Why it matters |
|---|---|
| Python version | Python runtime compatibility |
| scikit-learn version | Estimator and pipeline implementation |
| NumPy / SciPy versions | Numerical dependencies |
| pandas version | Data handling and feature construction |
| joblib version | Serialization implementation |
| Training code revision | Reconstructing the workflow |
| Training-data reference | Reproducing the experiment |
| Evaluation results | Comparing a rebuilt model with prior evidence |

**Engineering principle:** A model artifact should be treated as a versioned software dependency, not as an anonymous file.

---

## 7. Model Artifact, Metadata, and Feature Contract

A model artifact must be accompanied by enough information to use it correctly.

### 7.1 Basic Example — Know the Expected Feature Names

```python
expected_features = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
    "site",
    "machine_type",
]

print("Expected feature count:", len(expected_features))
```

A client cannot safely send arbitrary columns. The inference service must receive the fields that the model expects.

### 7.2 Intermediate Example — Keep the Feature Schema Explicit

```python
import pandas as pd

reading = {
    "site": "north",
    "machine_type": "pump",
    "temperature_c": 72.5,
    "vibration_mm_s": 2.4,
    "runtime_hours": 12500.0,
    "days_since_service": 90,
}

feature_row = pd.DataFrame(
    [reading],
    columns=expected_features,
)

print(feature_row)
```

A one-row DataFrame preserves column names. This is useful when the fitted pipeline uses named columns through a `ColumnTransformer`.

### 7.3 Advanced Example — Validate Feature Compatibility Before Serving

A robust startup procedure can compare the service's declared feature list with the metadata stored alongside the artifact.

```python
metadata_features = metadata["features"]

if metadata_features != expected_features:
    raise RuntimeError(
        "The API feature contract does not match the model metadata."
    )
```

This simple check does not prove that every feature has the correct units or meaning. It does detect an important class of accidental schema mismatch.

For example, a service must not silently interpret:

- Fahrenheit as Celsius;
- minutes as hours;
- vibration in one unit as another;
- a maintenance date as a numeric duration.

**Key idea:** A matching column name is necessary, but correct meaning and units are also essential.

---

# Part III — HTTP, REST, and JSON

## 8. Understanding HTTP

**HTTP (Hypertext Transfer Protocol)** is a communication protocol used by clients and servers.

A client sends a request. A server processes it and sends a response.

```text
Client                                  Server
  |                                       |
  | -------- HTTP request --------------> |
  |                                       |
  |       Process the request             |
  |                                       |
  | <------- HTTP response -------------- |
  |                                       |
```

The client might be:

- a web browser;
- a mobile application;
- a monitoring dashboard;
- another Python program;
- an IoT device;
- a separate backend service.

### 8.1 The Main Parts of an HTTP Request

An HTTP request commonly contains:

1. **Method** — the operation being requested.
2. **URL/path** — the destination resource or endpoint.
3. **Headers** — metadata about the request.
4. **Body** — optional data sent to the server.

Example:

```http
POST /predict HTTP/1.1
Host: localhost:8000
Content-Type: application/json
Accept: application/json

{
  "site": "north",
  "machine_type": "pump",
  "temperature_c": 72.5,
  "vibration_mm_s": 2.4,
  "runtime_hours": 12500.0,
  "days_since_service": 90
}
```

This request asks the server to run a prediction using the JSON body.

### 8.2 The Main Parts of an HTTP Response

A response commonly contains:

1. **Status code** — whether the request succeeded or failed.
2. **Headers** — metadata about the response.
3. **Body** — the returned data, when a body is present.

Example:

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "prediction": 1,
  "label": "needs_inspection",
  "probability_needs_inspection": 0.82,
  "model_version": "2026.1"
}
```

The values above are illustrative. They are not a real model result.

### 8.3 Basic Example — Identify Request and Response Fields

| Part | Example | Meaning |
|---|---|---|
| Method | `POST` | Send data for an operation |
| Path | `/predict` | Prediction endpoint |
| Header | `Content-Type: application/json` | Request body is JSON |
| Body | `{"temperature_c": 72.5}` | Data sent by the client |
| Status | `200 OK` | Request completed successfully |
| Response body | `{"prediction": 1}` | Result returned by the service |

### 8.4 Intermediate Example — A Client Sends a Prediction Request

When the API is running locally, a client can send a request using `curl`:

```bash
curl -X POST "http://127.0.0.1:8000/predict" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{
    "site": "north",
    "machine_type": "pump",
    "temperature_c": 72.5,
    "vibration_mm_s": 2.4,
    "runtime_hours": 12500.0,
    "days_since_service": 90
  }'
```

The `-X POST` option selects the HTTP method. The `Content-Type` header describes the request body. The `-d` option supplies the JSON data.

On Windows PowerShell, `curl` may be an alias; use `curl.exe` if necessary.

### 8.5 Advanced Example — The Same API Can Serve Different Clients

The service does not need to know whether the request came from a browser, mobile application, or Python program.

```text
Web dashboard ──────┐
Mobile application ─┼── HTTP + JSON ──> Prediction API
Python client ──────┤
IoT gateway ────────┘
```

The clients can use different programming languages, but they must follow the same API contract.

**Key idea:** HTTP provides the communication mechanism; the API contract defines what the communication means.

---

## 9. HTTP Methods

An HTTP method communicates the kind of operation a client wants to perform.

| Method | Common purpose | Example |
|---|---|---|
| `GET` | Retrieve information | Check service health |
| `POST` | Submit data or request an operation | Request a model prediction |
| `PUT` | Replace a resource | Replace a configuration resource |
| `PATCH` | Partially update a resource | Change one configuration field |
| `DELETE` | Remove a resource | Delete a stored record |

For this lecture:

- `GET /health` checks whether the prediction service is ready.
- `POST /predict` sends a reading and requests a prediction.

### 9.1 Basic Example — GET for a Health Check

```http
GET /health HTTP/1.1
Host: localhost:8000
Accept: application/json
```

A health check normally does not need a request body.

### 9.2 Intermediate Example — POST for Inference

```http
POST /predict HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "temperature_c": 72.5,
  "vibration_mm_s": 2.4
}
```

The client sends information that the service needs to process. In our complete example, more fields are required because the model expects a larger feature set.

### 9.3 Advanced Example — Do Not Use a Method Only Because It Is Familiar

A prediction endpoint is commonly implemented as `POST` because the client sends a structured input body and requests a computation.

A health endpoint is commonly implemented as `GET` because it retrieves current service status.

HTTP methods also have properties such as **safety** and **idempotency**:

- A safe method is intended not to change server state.
- An idempotent method has the same intended effect when the same request is repeated.

`GET` is defined as safe and idempotent. `PUT` and `DELETE` are idempotent by definition, while `POST` is not generally idempotent. A prediction request should normally avoid changing persistent business state; if the service also records or creates prediction resources, that behavior should be documented separately.

---

## 10. HTTP Status Codes

The status code tells the client how the server handled the request.

Status codes are grouped into five classes:

| Range | Class | Meaning |
|---|---|---|
| `1xx` | Informational | The request process is continuing |
| `2xx` | Success | The request was successfully received and handled |
| `3xx` | Redirection | Further action is needed |
| `4xx` | Client error | The request or client action is invalid |
| `5xx` | Server error | The server failed to complete a valid request |

### 10.1 Basic Example — Successful Request

`200 OK` means the request was successfully handled.

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"status": "ok"}
```

### 10.2 Intermediate Example — Common API Errors

| Code | Name | Example in a prediction service |
|---|---|---|
| `400` | Bad Request | A request cannot be processed because it is malformed or invalid under the API's rules |
| `401` | Unauthorized | Authentication is missing or invalid |
| `403` | Forbidden | The client is authenticated but not allowed to perform the operation |
| `404` | Not Found | The requested path does not exist |
| `405` | Method Not Allowed | The path exists but does not support the requested method |
| `409` | Conflict | The request conflicts with the current resource state |
| `422` | Unprocessable Content | The request body does not satisfy the declared input schema |
| `429` | Too Many Requests | The client exceeded a rate limit |
| `500` | Internal Server Error | An unexpected server-side failure occurred |
| `503` | Service Unavailable | The service is temporarily unable to handle the request |

FastAPI normally returns `422` when request data fails Pydantic validation.

### 10.3 Advanced Example — Choose a Status Code That Helps the Client

Consider these cases:

```text
Client sends temperature_c = "very hot"
    → Input type is invalid
    → 422 Unprocessable Content

Client requests /unknown
    → No such route
    → 404 Not Found

API process is running, but no model is available
    → Prediction cannot be served yet
    → 503 Service Unavailable

Valid request reaches the model, but an unexpected server failure occurs
    → 500 Internal Server Error
```

A status code is part of the API contract. Do not return `200 OK` for every situation and hide failures inside a JSON field.

---

## 11. What Is a REST-Style API?

REST stands for **Representational State Transfer**. It is an architectural style for designing networked applications.

For an introductory API, remember these practical ideas:

- use clear URL paths;
- use HTTP methods consistently;
- exchange resource representations, often JSON;
- keep the service **stateless**: each request carries the information needed to process it, rather than relying on hidden client session state;
- return meaningful status codes;
- document the contract.

A path identifies the target of an operation. An HTTP method describes the operation.

### 11.1 Basic Example — A Clear Endpoint

```text
GET /health
```

The client asks for service health.

### 11.2 Intermediate Example — Prediction Endpoint

```text
POST /predict
```

The client submits feature values and requests a prediction.

The path and method together describe the operation. The request body describes the observation.

### 11.3 Advanced Example — Keep the Public Contract Stable

Imagine that the model changes from logistic regression to a random forest.

The client should not need to change if the public request and response contracts remain compatible.

```text
Version 1 client
      |
      | same JSON input
      v
Prediction API
      |
      +-- Model implementation A
      |
      +-- Model implementation B (later)
      |
      | same documented response shape
      v
Version 1 client
```

A stable API hides internal implementation details while preserving externally visible behavior.

For a larger application, API versioning may be introduced, for example `/v1/predict`. Versioning is a design decision: it should be used when the service needs to support incompatible contract changes, not added without a reason.

---

## 12. JSON: The Data Format Used by Our API

**JSON (JavaScript Object Notation)** is a text-based format for representing structured data. It is widely used for communication between APIs and clients.

JSON supports these value types:

| JSON type | Example |
|---|---|
| String | `"north"` |
| Number | `72.5` |
| Boolean | `true` |
| Null | `null` |
| Object | `{"site": "north"}` |
| Array | `[10, 20, 30]` |

JSON does not have a dedicated date, tuple, set, or `NaN` type. Applications must agree on how to represent values that do not map directly to JSON types.

### 12.1 Basic Example — A JSON Object

```json
{
  "site": "north",
  "temperature_c": 72.5,
  "runtime_hours": 12500,
  "is_active": true,
  "notes": null
}
```

The outer braces represent an object. Each property has a quoted string key and a JSON value.

### 12.2 Intermediate Example — A JSON Array of Records

```json
[
  {
    "site": "north",
    "temperature_c": 72.5
  },
  {
    "site": "south",
    "temperature_c": 68.1
  }
]
```

An array contains an ordered sequence of values. A batch prediction endpoint could accept an array of records, although our first implementation will accept one record per request.

### 12.3 Advanced Example — Python Data Is Not Automatically JSON

Python supports values that JSON does not represent directly.

```python
import json

record = {
    "site": "north",
    "temperature_c": 72.5,
    "runtime_hours": 12500,
}

json_text = json.dumps(record, indent=2)
print(json_text)

restored = json.loads(json_text)
print(restored["site"])
```

- `json.dumps()` converts a compatible Python object into JSON text.
- `json.loads()` parses JSON text into Python values.

A Pandas DataFrame, NumPy array, Python set, or arbitrary model object is not automatically a valid JSON value. Convert data into an appropriate dictionary, list, or scalar representation first.

### 12.4 Common JSON Mistakes

Invalid JSON:

```text
{
  'site': 'north',
  'temperature_c': 72.5,
}
```

Problems:

- JSON strings and property names use double quotes.
- A trailing comma is not allowed in standard JSON.
- `None` is not a JSON value; use `null`.
- `True` and `False` are not JSON values; use `true` and `false`.

Correct JSON:

```json
{
  "site": "north",
  "temperature_c": 72.5,
  "is_active": true,
  "notes": null
}
```

**Key idea:** JSON is a data format, not Python dictionary syntax.

---

# Part IV — Pydantic and FastAPI

## 13. What Is Pydantic?

Pydantic is a Python library for defining data models and validating data against declared types and constraints.

In an API, clients send data from outside our Python program. We should not assume that every request contains valid values.

Pydantic models help define:

- required fields;
- field types;
- default values;
- constraints such as minimum and maximum values;
- the expected shape of nested data;
- a schema that can be used by API documentation.

A Pydantic model is a Python class that inherits from `BaseModel`.

### 13.1 Basic Example — Define a Request Model

```python
from pydantic import BaseModel


class StudentInput(BaseModel):
    name: str
    age: int
    marks: float
```

A valid input contains all three fields with values that Pydantic can validate and convert to the declared types.

### 13.2 Intermediate Example — Validate Values With `Field`

```python
from pydantic import BaseModel, Field


class EquipmentInput(BaseModel):
    site: str = Field(min_length=1, max_length=40)
    temperature_c: float = Field(ge=-50, le=200)
    vibration_mm_s: float = Field(ge=0, le=100)
    runtime_hours: float = Field(ge=0)
```

The constraints express basic input rules:

- `min_length` and `max_length` constrain string length;
- `ge` means greater than or equal to;
- `le` means less than or equal to.

These limits are illustrative. Real limits must come from the equipment specification and the intended use—not from arbitrary guesses.

### 13.3 Advanced Example — Reject Unexpected Fields

```python
from pydantic import BaseModel, ConfigDict, Field


class EquipmentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    site: str = Field(min_length=1, max_length=40)
    temperature_c: float = Field(ge=-50, le=200)
```

With `extra="forbid"`, an unexpected field is rejected instead of silently accepted.

This can reveal client mistakes such as sending `temperature` when the contract requires `temperature_c`.

### 13.4 Pydantic Validation Is Not the Same as Domain Truth

Pydantic can check whether a value has an acceptable structure and satisfies declared constraints. It cannot prove that the value is truthful or physically correct.

For example:

- `temperature_c=70.0` may be a valid number but still be a faulty sensor reading;
- `site="north"` may be a valid string but may not identify a real site;
- `runtime_hours=1200` may satisfy a non-negative constraint but use the wrong unit.

Input validation is an important boundary, but it does not replace data quality controls or domain expertise.

---

## 14. Pydantic Models: Validation and Serialization

A Pydantic model turns input data into a structured Python object.

### 14.1 Basic Example — Create and Access a Model

```python
from pydantic import BaseModel


class SensorInput(BaseModel):
    sensor_id: str
    temperature_c: float


payload = SensorInput(
    sensor_id="sensor-17",
    temperature_c=71.5,
)

print(payload.sensor_id)
print(payload.temperature_c)
```

After successful construction, the fields can be accessed as normal Python attributes.

### 14.2 Intermediate Example — Convert a Model to a Dictionary

Pydantic v2 provides `model_dump()`:

```python
data = payload.model_dump()

print(data)
```

This is useful when we need to pass validated data to Pandas or another application component.

For a JSON string, use:

```python
json_text = payload.model_dump_json()
print(json_text)
```

`model_dump()` returns Python data. `model_dump_json()` returns JSON text.

### 14.3 Advanced Example — Handle Invalid Data

```python
from pydantic import BaseModel, Field, ValidationError


class TemperatureInput(BaseModel):
    temperature_c: float = Field(ge=-50, le=200)


try:
    reading = TemperatureInput(temperature_c="very hot")
except ValidationError as error:
    print(error)
```

Pydantic raises a `ValidationError` when it cannot create a valid model instance.

FastAPI uses this validation behavior for request data. Instead of writing manual checks for every field inside each route, we can define the schema once and let FastAPI validate incoming requests against it.

---

## 15. What Is FastAPI?

FastAPI is a Python framework for building APIs.

It lets us define an API using ordinary Python functions, type annotations, and decorators.

A minimal application has:

1. a `FastAPI` application instance;
2. a path operation decorator such as `@app.get("/")`;
3. a Python function that handles the request;
4. a returned value that FastAPI converts into an HTTP response.

### 15.1 Basic Example — A Minimal API

Create a file named `main.py`:

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Hello from AI-216"}
```

The decorator `@app.get("/")` tells FastAPI that the function should handle a `GET` request to the root path.

### 15.2 Run the Development Server

From the directory containing `main.py`, run:

```bash
uvicorn main:app --reload
```

Meaning:

- `uvicorn` starts the ASGI server;
- `main` is the Python module name (the file `main.py`);
- `app` is the FastAPI application object inside that module;
- `--reload` restarts the development server when source files change.

The application will normally be available at:

```text
http://127.0.0.1:8000
```

Use `--reload` for local development, not as a production deployment setting.

### 15.3 Intermediate Example — Add a Second Route

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "AI-216 prediction service"}


@app.get("/about")
def about():
    return {
        "course": "AI-216",
        "topic": "Model Inference & APIs",
    }
```

The two routes have different paths. Each route has a function responsible for its own response.

### 15.4 Advanced Example — Path and Query Parameters

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/models/{model_name}")
def read_model(model_name: str, version: str = "latest"):
    return {
        "model_name": model_name,
        "version": version,
    }
```

Example request:

```text
GET /models/equipment-classifier?version=2026.1
```

- `model_name` is a path parameter because it appears inside `{...}` in the route.
- `version` is a query parameter because it appears after `?` in the URL.
- The default value is used when the query parameter is omitted.

**Key idea:** FastAPI connects Python function parameters to information in an HTTP request.

---

## 16. FastAPI and Automatic API Documentation

FastAPI uses type annotations and Pydantic models to generate an OpenAPI description of the API.

When the local server is running, open:

| URL | Purpose |
|---|---|
| `http://127.0.0.1:8000/docs` | Interactive Swagger UI documentation |
| `http://127.0.0.1:8000/redoc` | Alternative ReDoc documentation |
| `http://127.0.0.1:8000/openapi.json` | Machine-readable OpenAPI schema |

### 16.1 Basic Example — Inspect the Root Route

For the minimal API, `/docs` shows the available `GET /` operation.

### 16.2 Intermediate Example — Test a Route in Swagger UI

In `/docs`:

1. Expand the route.
2. Select **Try it out**.
3. Provide any required parameters.
4. Select **Execute**.
5. Inspect the request URL, response status, and response body.

### 16.3 Advanced Example — Documentation Is Generated From the Contract

When a route declares a Pydantic request model and response model, FastAPI can use those declarations to document:

- required fields;
- field types and constraints;
- request-body structure;
- response structure;
- available operations and status codes.

This makes API documentation less likely to drift away from the actual code.

---

# Part V — Building the Model API

## 17. Design the API Contract Before Writing the Routes

Before implementing the service, define what the client sends and what the service returns.

For our equipment-inspection example, the model uses these features:

| Field | Type | Meaning |
|---|---|---|
| `site` | string | Site or location identifier |
| `machine_type` | string | Equipment category |
| `temperature_c` | number | Temperature in Celsius |
| `vibration_mm_s` | number | Vibration measurement |
| `runtime_hours` | number | Accumulated runtime in hours |
| `days_since_service` | integer | Days since the previous service |

The target is:

- `0` — no inspection required;
- `1` — inspection required.

The target is used during training. It is **not** included in the prediction request because its value is unknown at inference time.

### 17.1 Basic Example — Request Contract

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

### 17.2 Intermediate Example — Response Contract

```json
{
  "prediction": 1,
  "label": "needs_inspection",
  "probability_needs_inspection": 0.82,
  "model_version": "2026.1"
}
```

This is an illustrative response. A probability estimate is not automatically a calibrated probability or a guarantee of the real-world outcome.

### 17.3 Advanced Example — Keep the Target Out of the Request

An incorrect request design would ask the client to send `needs_inspection` along with the features. That value is the answer the model is supposed to predict.

The request schema must contain only information available when the prediction is made.

---

## 18. Define the Request and Response Schemas

Create a file named `app/schemas.py`.

### 18.1 Basic Example — Define the Prediction Input

```python
from pydantic import BaseModel


class EquipmentReading(BaseModel):
    site: str
    machine_type: str
    temperature_c: float
    vibration_mm_s: float
    runtime_hours: float
    days_since_service: int
```

This defines the expected shape, but it does not yet express value limits or reject additional fields.

### 18.2 Intermediate Example — Add Field Constraints

```python
from pydantic import BaseModel, ConfigDict, Field


class EquipmentReading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    site: str = Field(min_length=1, max_length=40)
    machine_type: str = Field(min_length=1, max_length=40)
    temperature_c: float = Field(ge=-50, le=200)
    vibration_mm_s: float = Field(ge=0, le=100)
    runtime_hours: float = Field(ge=0)
    days_since_service: int = Field(ge=0)
```

The constraints are teaching examples. In a real system, engineering specifications and sensor limits should determine the valid ranges.

The `extra="forbid"` setting rejects fields that are not part of the contract.

### 18.3 Advanced Example — Define Explicit Response Models

```python
from typing import Literal
from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    prediction: Literal[0, 1]
    label: Literal["no_inspection", "needs_inspection"]
    probability_needs_inspection: float = Field(ge=0, le=1)
    model_version: str


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_loaded: bool
    model_version: str | None = None
```

A response model describes what the API promises to return. It also helps FastAPI validate and document the response.

Separate request and response models are useful because the data accepted from a client is not necessarily the same as the data we want to expose.

---

## 19. Build a Training Script That Saves the Fitted Pipeline

For a self-contained lecture demonstration, we will generate a synthetic equipment dataset. The data is for teaching the software workflow only. It is not real maintenance evidence and must not be used to make safety decisions.

Create this project structure:

```text
equipment_api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   └── training.py
├── artifacts/
│   └── (generated model files)
├── tests/
│   └── test_api.py
├── train_model.py
└── requirements.txt
```

Create an empty `app/__init__.py` file so Python can recognize the package.

### 19.1 Basic Example — Generate a Small Labeled Dataset

```python
import numpy as np
import pandas as pd


def make_training_data(n=600, seed=42):
    rng = np.random.default_rng(seed)

    site = rng.choice(
        ["north", "south", "workshop"],
        size=n,
    )
    machine_type = rng.choice(
        ["compressor", "fan", "pump"],
        size=n,
        p=[0.35, 0.35, 0.30],
    )

    temperature_c = rng.normal(65, 10, size=n)
    vibration_mm_s = rng.gamma(2, 0.8, size=n)
    runtime_hours = rng.uniform(0, 25000, size=n)
    days_since_service = rng.integers(0, 365, size=n)

    temperature_excess = np.maximum(temperature_c - 75, 0)

    logit = (
        -3
        + 0.09 * temperature_excess
        + 0.65 * vibration_mm_s
        + 0.00004 * runtime_hours
        + 0.006 * days_since_service
        + 0.5 * (machine_type == "compressor")
    )

    probability = 1 / (1 + np.exp(-logit))
    needs_inspection = rng.binomial(1, probability)

    return pd.DataFrame({
        "site": site,
        "machine_type": machine_type,
        "temperature_c": temperature_c,
        "vibration_mm_s": vibration_mm_s,
        "runtime_hours": runtime_hours,
        "days_since_service": days_since_service,
        "needs_inspection": needs_inspection,
    })
```

This function creates six input features and one target column. The label is generated from a synthetic mathematical rule so that the example has a learnable pattern.

### 19.2 Intermediate Example — Add a Few Missing Values

Real datasets often contain missing fields. Our preprocessing pipeline should handle them consistently.

```python
def add_missing_values(data, seed=7):
    rng = np.random.default_rng(seed)
    result = data.copy()

    for column, count in {
        "site": 6,
        "machine_type": 5,
        "temperature_c": 12,
        "vibration_mm_s": 10,
        "days_since_service": 8,
    }.items():
        positions = rng.choice(
            len(result),
            size=count,
            replace=False,
        )
        result.loc[positions, column] = np.nan

    return result
```

This is a controlled teaching example. In a real project, missingness should be inspected and understood rather than introduced artificially.

### 19.3 Advanced Example — Fit Preprocessing and the Estimator Together

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NUMERIC_FEATURES = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
]

CATEGORICAL_FEATURES = [
    "site",
    "machine_type",
]


def build_workflow():
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
    ])

    return Pipeline([
        ("preprocess", preprocessor),
        ("model", LogisticRegression(max_iter=2000)),
    ])
```

Important decisions:

- Numeric and categorical fields use different preprocessing.
- Missing values are imputed inside the pipeline.
- Categories are one-hot encoded.
- `handle_unknown="ignore"` allows an unseen category to be handled without an encoder error.
- The final estimator is part of the same pipeline.

---

## 20. Save the Model Artifact and Metadata

Create `train_model.py`. This script performs training and writes the files needed by the API.

### 20.1 Complete Training Script

```python
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import sklearn
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

from app.training import (
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    add_missing_values,
    build_workflow,
    make_training_data,
)


PROJECT_ROOT = Path(__file__).resolve().parent
ARTIFACT_DIR = PROJECT_ROOT / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "equipment_pipeline.joblib"
METADATA_PATH = ARTIFACT_DIR / "model_metadata.json"


def train_and_save():
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    data = make_training_data()
    data = add_missing_values(data)

    feature_names = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    X = data[feature_names]
    y = data["needs_inspection"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    workflow = build_workflow()
    workflow.fit(X_train, y_train)

    test_predictions = workflow.predict(X_test)
    test_f1 = f1_score(
        y_test,
        test_predictions,
        zero_division=0,
    )

    joblib.dump(workflow, MODEL_PATH)

    metadata = {
        "model_name": "equipment-inspection-classifier",
        "model_version": "2026.1",
        "target": "needs_inspection",
        "features": feature_names,
        "sklearn_version": sklearn.__version__,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "training_data": "synthetic teaching dataset",
        "test_rows": int(len(X_test)),
        "test_f1": float(test_f1),
    }

    METADATA_PATH.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    return metadata


if __name__ == "__main__":
    result = train_and_save()
    print("Training complete.")
    print("Model version:", result["model_version"])
    print("Test F1:", round(result["test_f1"], 3))
    print("Artifacts saved in:", ARTIFACT_DIR)
```

The imports above assume that the data-generation and pipeline functions are placed in `app/training.py`. Move the three functions from Section 19 into that file, along with their imports and feature-name constants.

### 20.2 Why the Test Set Is Still Important

The training script reports an illustrative test F1 score to demonstrate how evaluation information can be recorded with an artifact.

The test set must not be repeatedly used to tune the model. Week 11 covered the correct evaluation process in more detail.

A model version should not be considered production-ready merely because the training script completes or because one score looks attractive.

### 20.3 Run the Training Script

From the project root:

```bash
python train_model.py
```

After successful execution, the `artifacts/` directory should contain:

```text
artifacts/
├── equipment_pipeline.joblib
└── model_metadata.json
```

The model file contains the fitted scikit-learn pipeline. The metadata file records information about the model and the training run.

---

## 21. Implement the `/health` Endpoint

A health endpoint gives a client or monitoring system a simple way to check the service.

For this lecture, `/health` is a **readiness-style** check: it reports success only when the model artifact has been loaded and the service can accept prediction requests.

### 21.1 Basic Example — A Simple Health Response

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}
```

This confirms that the route can respond. It does not prove that a model has been loaded.

### 21.2 Intermediate Example — Check Model Availability

```python
from fastapi import FastAPI, HTTPException, Request

app = FastAPI()


@app.get("/health")
def health(request: Request):
    if request.app.state.model is None:
        raise HTTPException(
            status_code=503,
            detail="Model is not ready",
        )

    return {
        "status": "ok",
        "model_loaded": True,
    }
```

`request.app.state` provides a place to keep application-level state, such as the loaded model. The complete implementation below initializes that state during application startup.

### 21.3 Advanced Example — Return Model Identity

A useful health response can include the model version:

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_version": "2026.1"
}
```

The version helps operators identify which model artifact is serving requests. Do not expose sensitive filesystem paths, credentials, or internal stack traces in a health response.

---

## 22. Implement the `/predict` Endpoint

The prediction endpoint accepts a validated reading and returns a prediction.

The route should not retrain the model. It should use the fitted pipeline loaded by the application.

### 22.1 Basic Example — Return a Fixed Demonstration Response

```python
from fastapi import FastAPI

app = FastAPI()


@app.post("/predict")
def predict():
    return {
        "prediction": 1,
        "label": "needs_inspection",
    }
```

This demonstrates the route shape only. It does not run a model and must not be mistaken for a working prediction service.

### 22.2 Intermediate Example — Accept a Pydantic Request

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class Reading(BaseModel):
    temperature_c: float
    vibration_mm_s: float


@app.post("/predict")
def predict(reading: Reading):
    return {
        "received_temperature": reading.temperature_c,
        "received_vibration": reading.vibration_mm_s,
    }
```

FastAPI reads the request body, validates it against `Reading`, and passes a structured Python object to the function.

### 22.3 Advanced Example — Convert the Request Into a Feature Row

```python
import pandas as pd


def to_feature_frame(reading):
    return pd.DataFrame([
        reading.model_dump()
    ])
```

The function creates a one-row DataFrame. Its columns must match the feature names and meanings expected by the fitted pipeline.

### 22.4 Why the Route Should Not Load the Model on Every Request

A poor design is:

```python
@app.post("/predict")
def predict(reading: EquipmentReading):
    model = joblib.load("artifacts/equipment_pipeline.joblib")
    feature_frame = pd.DataFrame([reading.model_dump()])
    prediction = int(model.predict(feature_frame)[0])
    return {"prediction": prediction}
```

This repeats file loading for every request. It adds unnecessary work and can increase latency.

A better design loads the model once when the application starts and reuses the fitted object for subsequent requests.

---

## 23. Complete FastAPI Application

Create `app/main.py`. This implementation uses:

- a startup lifespan to load the artifact once;
- Pydantic request and response models;
- a health endpoint;
- a prediction endpoint;
- structured logging;
- an HTTP error when the model is unavailable.

### 23.1 Complete `app/main.py`

```python
import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request

from app.schemas import (
    EquipmentReading,
    HealthResponse,
    PredictionResponse,
)


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = PROJECT_ROOT / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "equipment_pipeline.joblib"
METADATA_PATH = ARTIFACT_DIR / "model_metadata.json"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the model once when the API application starts."""

    if not MODEL_PATH.exists() or not METADATA_PATH.exists():
        logger.error("Model artifact or metadata file is missing.")
        app.state.model = None
        app.state.metadata = {}
    else:
        # Only load an artifact from a trusted, verified source.
        app.state.model = joblib.load(MODEL_PATH)
        app.state.metadata = json.loads(
            METADATA_PATH.read_text(encoding="utf-8")
        )
        logger.info(
            "Loaded model version %s",
            app.state.metadata.get("model_version", "unknown"),
        )

    yield

    # Release references when the application shuts down.
    app.state.model = None
    app.state.metadata = {}


app = FastAPI(
    title="Equipment Inspection Prediction API",
    description="A teaching API for model inference in AI-216.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
def health(request: Request):
    model = request.app.state.model
    metadata = request.app.state.metadata

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Prediction model is not available",
        )

    return HealthResponse(
        status="ok",
        model_loaded=True,
        model_version=metadata.get("model_version"),
    )


@app.post("/predict", response_model=PredictionResponse)
def predict(
    reading: EquipmentReading,
    request: Request,
):
    model = request.app.state.model
    metadata = request.app.state.metadata

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Prediction model is not available",
        )

    feature_names = metadata.get("features", [])
    input_data = reading.model_dump()

    if set(input_data) != set(feature_names):
        logger.error("API feature contract does not match model metadata.")
        raise HTTPException(
            status_code=500,
            detail="Model feature configuration is invalid",
        )

    feature_frame = pd.DataFrame(
        [input_data],
        columns=feature_names,
    )

    try:
        prediction = int(model.predict(feature_frame)[0])
        probabilities = model.predict_proba(feature_frame)[0]
        probability_positive = float(probabilities[1])
    except Exception:
        # Keep technical details in server logs, not in the public response.
        logger.exception("Model inference failed.")
        raise HTTPException(
            status_code=500,
            detail="Prediction could not be completed",
        )

    label = (
        "needs_inspection"
        if prediction == 1
        else "no_inspection"
    )

    return PredictionResponse(
        prediction=prediction,
        label=label,
        probability_needs_inspection=probability_positive,
        model_version=metadata.get("model_version", "unknown"),
    )
```

### 23.2 Understand the Important Parts

**Application lifespan**

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize resources
    yield
    # Release resources
```

The lifespan function manages startup and shutdown work. We load the model during startup rather than once per prediction request.

**Application state**

```python
app.state.model = joblib.load(MODEL_PATH)
```

The loaded model is stored on the application object so route functions can access it through the request.

**Request model**

```python
def predict(reading: EquipmentReading, request: Request):
    ...
```

FastAPI validates the incoming JSON body using `EquipmentReading` and supplies the `Request` object.

**DataFrame construction**

```python
feature_frame = pd.DataFrame(
    [input_data],
    columns=feature_names,
)
```

The fitted scikit-learn pipeline receives a one-row DataFrame with named columns.

**Response model**

```python
@app.post("/predict", response_model=PredictionResponse)
def predict(reading: EquipmentReading, request: Request):
    ...
```

The response model describes the output contract and supports validation and documentation.

**Error handling**

```python
raise HTTPException(status_code=503, detail="...")
```

The service returns a meaningful HTTP status when it cannot serve a prediction.

### 23.3 Why We Use `def` for This Prediction Route

FastAPI supports both `def` and `async def` path operations.

Our scikit-learn prediction call is synchronous. Writing `async def` does not automatically make a CPU-bound model prediction faster. Use `async def` when the route needs to await asynchronous operations. A normal `def` is appropriate for this introductory synchronous inference example.

For high-throughput systems, concurrency, worker processes, model memory use, and CPU/GPU scheduling need additional design. Those topics are beyond this week's scope.

---

## 24. Run and Call the Prediction API

First generate the model artifact:

```bash
python train_model.py
```

Then start the API from the project root:

```bash
uvicorn app.main:app --reload
```

The application should now be available at:

```text
http://127.0.0.1:8000
```

### 24.1 Basic Example — Check the Root or Documentation

Open:

```text
http://127.0.0.1:8000/docs
```

The interactive documentation should list:

- `GET /health`;
- `POST /predict`.

### 24.2 Intermediate Example — Call the Health Endpoint

```bash
curl "http://127.0.0.1:8000/health"
```

A successful response resembles:

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_version": "2026.1"
}
```

The actual model version comes from the metadata file generated by the training script.

### 24.3 Advanced Example — Request a Prediction

```bash
curl -X POST "http://127.0.0.1:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "site": "north",
    "machine_type": "pump",
    "temperature_c": 72.5,
    "vibration_mm_s": 2.4,
    "runtime_hours": 12500.0,
    "days_since_service": 90
  }'
```

The service should return a JSON response containing the class prediction, label, estimated positive-class probability, and model version.

The output depends on the fitted model. Do not copy an illustrative probability from this handout and claim that it is the output of your local model.

---

## 25. Understand Invalid Requests and API Errors

A reliable API should reject invalid input clearly.

### 25.1 Basic Example — Missing Required Field

If the request omits `temperature_c`, it does not satisfy the `EquipmentReading` schema.

FastAPI returns a validation error response, normally with status `422`.

### 25.2 Intermediate Example — Invalid Field Type

```json
{
  "site": "north",
  "machine_type": "pump",
  "temperature_c": "very hot",
  "vibration_mm_s": 2.4,
  "runtime_hours": 12500.0,
  "days_since_service": 90
}
```

The string `"very hot"` cannot be converted into the required numeric temperature. Pydantic rejects the request before the route calls the model.

### 25.3 Advanced Example — Value Outside the Declared Range

```json
{
  "site": "north",
  "machine_type": "pump",
  "temperature_c": 5000,
  "vibration_mm_s": 2.4,
  "runtime_hours": 12500.0,
  "days_since_service": 90
}
```

The example schema limits `temperature_c` to a maximum of `200`, so the request fails validation.

The exact limit is a teaching assumption. A real service must use limits justified by its sensor and domain specifications.

### 25.4 Unknown Categories

The training data contains known site and machine categories. The pipeline uses:

```python
OneHotEncoder(handle_unknown="ignore")
```

This prevents the encoder from failing merely because an inference request contains an unseen category.

However, accepting an unknown category does not prove that the prediction is reliable. The service may need to reject unsupported categories, flag them, or monitor them depending on the intended application.

---

# Part VI — Testing the API

## 26. Test FastAPI With `TestClient`

Manual testing in `/docs` is useful during development, but automated tests help protect the API contract.

FastAPI provides `TestClient`, which can be used with `pytest`.

### 26.1 Basic Example — Test a Successful Health Check

Create `tests/test_api.py`:

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
```

This test assumes the model artifact has already been created by `python train_model.py`.

The `with` block starts and stops the application lifespan, so the model is loaded before the request is made.

### 26.2 Intermediate Example — Test a Prediction Request

```python
from fastapi.testclient import TestClient

from app.main import app


def test_prediction():
    payload = {
        "site": "north",
        "machine_type": "pump",
        "temperature_c": 72.5,
        "vibration_mm_s": 2.4,
        "runtime_hours": 12500.0,
        "days_since_service": 90,
    }

    with TestClient(app) as client:
        response = client.post("/predict", json=payload)

    assert response.status_code == 200

    result = response.json()
    assert result["prediction"] in [0, 1]
    assert result["label"] in [
        "no_inspection",
        "needs_inspection",
    ]
    assert 0 <= result["probability_needs_inspection"] <= 1
    assert result["model_version"] == "2026.1"
```

The test verifies the shape and basic validity of the response. It does not assert that the model must predict a particular class for this reading.

### 26.3 Advanced Example — Test Invalid Input

```python
from fastapi.testclient import TestClient

from app.main import app


def test_invalid_temperature_is_rejected():
    payload = {
        "site": "north",
        "machine_type": "pump",
        "temperature_c": "very hot",
        "vibration_mm_s": 2.4,
        "runtime_hours": 12500.0,
        "days_since_service": 90,
    }

    with TestClient(app) as client:
        response = client.post("/predict", json=payload)

    assert response.status_code == 422
```

This test checks the API boundary. Invalid data should be rejected before model inference.

### 26.4 Run the Tests

From the project root:

```bash
python -m pytest -q
```

A test suite should check more than whether the server starts. Useful test categories include:

- health endpoint behavior;
- valid prediction request;
- missing fields;
- incorrect types;
- values outside allowed ranges;
- unexpected extra fields;
- unavailable model artifact;
- model response structure;
- unseen categories, if the API is designed to accept them.

---

## 27. A Practical Project Structure

The complete teaching project can be organized as follows:

```text
equipment_api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   └── training.py
├── artifacts/
│   ├── equipment_pipeline.joblib
│   └── model_metadata.json
├── tests/
│   └── test_api.py
├── train_model.py
├── requirements.txt
└── README.md
```

### Responsibility of Each File

| File | Responsibility |
|---|---|
| `app/main.py` | FastAPI application, startup lifecycle, `/health`, `/predict` |
| `app/schemas.py` | Pydantic request and response models |
| `app/training.py` | Teaching data generator and scikit-learn pipeline builder |
| `train_model.py` | Fit, evaluate, and save the model artifact |
| `artifacts/` | Generated fitted model and metadata |
| `tests/test_api.py` | API contract tests |
| `requirements.txt` | Project dependencies |
| `README.md` | Setup, training, running, and testing instructions |

### Example `requirements.txt`

```text
numpy
pandas
scikit-learn
joblib
fastapi[standard]
pytest
httpx
```

For a real deployment, use a controlled dependency file or lockfile with tested versions. Unbounded dependency ranges are convenient for a classroom installation example, but they do not guarantee a reproducible production environment.

### Run Sequence

```bash
# 1. Create and activate the virtual environment (Week 12).

# 2. Install dependencies.
python -m pip install -r requirements.txt

# 3. Train and save the model.
python train_model.py

# 4. Run the API.
uvicorn app.main:app --reload

# 5. Open interactive documentation.
# http://127.0.0.1:8000/docs

# 6. Run tests in a separate terminal.
python -m pytest -q
```

---

# Part VII — Engineering and Responsible Use

## 28. Common Model-Serving Mistakes

### 28.1 Retraining the Model for Every Request

**Problem:** A route calls `.fit()` whenever a client requests a prediction.

**Why it is wrong:** It is expensive, changes model behavior between requests, and confuses training with inference.

**Better approach:** Train separately, persist the fitted pipeline, and load it for inference.

### 28.2 Saving Only the Final Estimator

**Problem:** The API loads the classifier but omits the fitted imputer, scaler, or encoder.

**Why it is wrong:** New observations may be transformed differently from training data.

**Better approach:** Persist and load the complete fitted pipeline.

### 28.3 Loading the Artifact for Every Request

**Problem:** The route calls `joblib.load()` each time `/predict` is requested.

**Why it is wrong:** It adds unnecessary I/O and latency.

**Better approach:** Load the trusted artifact once during application startup and reuse it.

### 28.4 Loading an Artifact From an Untrusted Source

**Problem:** A model file is accepted from an unknown website or user upload and loaded directly.

**Why it is wrong:** Pickle-based deserialization can execute arbitrary code.

**Better approach:** Verify provenance, restrict write access, and use a serialization format appropriate to the security requirements.

### 28.5 Ignoring Dependency Versions

**Problem:** A model trained in one environment is loaded in a substantially different environment without compatibility checks.

**Why it is wrong:** Model persistence formats do not guarantee compatibility across arbitrary library versions.

**Better approach:** Record and reproduce the tested training environment.

### 28.6 Accepting Arbitrary Request Data

**Problem:** The route expects a dictionary but does not validate fields or values.

**Why it is wrong:** Missing, malformed, or unexpected values can break inference or produce misleading results.

**Better approach:** Define request models and constraints with Pydantic.

### 28.7 Returning Internal Exceptions to Clients

**Problem:** The API sends raw tracebacks, file paths, or internal exception details in its response.

**Why it is wrong:** Internal details may expose implementation information and make the public contract unstable.

**Better approach:** Log diagnostic details on the server and return a safe, useful error message to the client.

### 28.8 Treating a Probability as a Guarantee

**Problem:** The service returns `0.82` and describes it as an 82% guarantee that an event will occur.

**Why it is wrong:** A classifier's `predict_proba()` output is not automatically calibrated and is not a guarantee.

**Better approach:** Describe it as a model-estimated probability or score, evaluate calibration when needed, and explain the model's limitations.

### 28.9 Confusing API Availability With Model Readiness

**Problem:** A health route returns success even when the model artifact is missing.

**Why it is wrong:** The server process may be alive while prediction requests cannot be served.

**Better approach:** Define what the health check means. A readiness-style check should verify that required inference resources are available.

### 28.10 Assuming `async` Makes Model Inference Faster

**Problem:** A route is changed to `async def` and the team assumes CPU-bound model prediction is now non-blocking.

**Why it is wrong:** `async` does not automatically make synchronous CPU work faster.

**Better approach:** Use synchronous path functions for simple synchronous inference. Design worker and concurrency strategies separately when throughput requirements justify them.

---

## 29. Security and Responsible AI Considerations

A prediction API exposes model behavior to other software and possibly to external users. It therefore needs more than a working `.predict()` call.

### Protect the service

- Use HTTPS when the API is accessed over an untrusted network.
- Add authentication and authorization when the service is not intended to be public.
- Apply rate limits and request-size limits where appropriate.
- Validate every request at the API boundary.
- Do not expose credentials, filesystem paths, or stack traces.
- Do not load untrusted serialized model files.
- Restrict access to model artifacts and deployment configuration.

### Protect information

- Do not log API keys, passwords, tokens, or unnecessary personal data.
- Avoid storing complete request bodies unless there is a justified, protected need.
- Keep logs useful for debugging without collecting excessive sensitive information.
- Consider whether input features or predictions could reveal private information.

### Communicate model limitations

- A model prediction is not automatically a decision.
- A high score on a historical test set does not prove future reliability.
- Data drift can reduce performance after deployment.
- Unknown categories and out-of-distribution inputs may produce unreliable predictions.
- Human review may be required for high-impact or safety-related decisions.

### Treat the teaching dataset appropriately

The equipment dataset generated in this lecture is synthetic. It demonstrates the engineering path from training to inference; it does not represent actual machine behavior, validated maintenance thresholds, or a certified safety system.

**Responsible AI principle:** A prediction service should communicate what the model can support, what it cannot establish, and when a prediction should not be used as the sole basis for action.

---

## 30. A Practical Model API Checklist

Before sharing a model API with another developer, check the following.

### Model and artifact

- [ ] The model was trained and evaluated separately from inference.
- [ ] The complete fitted preprocessing-and-model pipeline is saved.
- [ ] The artifact comes from a trusted source.
- [ ] The model version and feature schema are recorded.
- [ ] Dependency versions and training provenance are documented.
- [ ] The model's intended use and limitations are stated.

### Request and response contract

- [ ] The request schema lists all required features.
- [ ] Units and field meanings are documented.
- [ ] Invalid values are rejected.
- [ ] Unexpected fields are handled intentionally.
- [ ] The response schema is explicit.
- [ ] The API does not expose the training target as an input.

### FastAPI application

- [ ] The model is loaded once during application startup.
- [ ] `/health` reports whether the service is ready.
- [ ] `/predict` validates input before inference.
- [ ] Appropriate HTTP status codes are returned.
- [ ] Internal exception details are not exposed to clients.
- [ ] API documentation is accessible and understandable.

### Testing and operation

- [ ] A valid prediction request is tested.
- [ ] Invalid request data is tested.
- [ ] Missing model artifacts are handled.
- [ ] The response shape is tested.
- [ ] Logs help diagnose failures without exposing secrets.
- [ ] The service is run with the intended dependency environment.

---

## 31. Thinking Like an AI Engineer

When building a prediction API, ask questions in several areas.

### Model lifecycle

- What code trained the model?
- What evaluation evidence supports its use?
- Which preprocessing steps were fitted?
- Where is the trusted artifact stored?
- How do we know which version is currently serving?

### Input contract

- Which features are available at prediction time?
- What are their types, units, and valid ranges?
- How should missing values be handled?
- What happens when an unknown category arrives?
- Can the service detect a feature-schema mismatch?

### API design

- Which HTTP method matches the operation?
- What request body should the client send?
- What response should the client expect?
- Which status code should represent each failure?
- Can another developer use the API without reading the training code?

### Reliability

- Is the model loaded before requests arrive?
- What happens if the artifact is missing?
- Are dependency versions compatible?
- Are tests checking both valid and invalid requests?
- Can an operator identify the model version and diagnose failures?

### Responsible use

- What decisions might people make from the prediction?
- Could a wrong prediction cause harm?
- What limitations should be visible to the client?
- Should a human review the result?
- What information should not be logged or exposed?

**Engineering principle:** A model is not ready to serve simply because it can make a prediction. It must be packaged, validated, exposed through a clear contract, tested, and operated responsibly.

---

## 32. Responsible Use of AI Coding Assistants

AI assistants can help you understand FastAPI routes, generate Pydantic schemas, write tests, and review API error handling. However, generated code must be checked.

Useful prompts include:

- "Explain how this FastAPI route receives and validates its request body. Do not rewrite the code."
- "Review this Pydantic schema for missing constraints and explain which constraints require domain knowledge."
- "Check whether this API loads the model once at startup or once per request."
- "Review this model-serving code for feature-order and feature-name mismatches."
- "Generate tests for missing fields, invalid types, out-of-range values, and unavailable model artifacts."
- "Explain the difference between a 422 validation error and a 500 server error in this route."
- "Review this response model and identify any information that should not be exposed to API clients."
- "Check whether the serialized artifact is loaded from a trusted location and whether dependency versions are recorded."

When using an AI tool:

1. Provide the relevant source files and dependency versions.
2. Ask for an explanation before accepting a large code rewrite.
3. Verify FastAPI and Pydantic APIs against their official documentation.
4. Run the application and tests locally.
5. Test invalid requests, not only successful requests.
6. Be able to explain the model lifecycle and API contract yourself.

Do not allow an AI assistant to invent model metrics, claim a synthetic dataset is real, or describe an uncalibrated model score as a guarantee.

---

## 33. Self-Check Questions

Answer these questions in your own words. For code and design questions, explain the reasoning rather than only naming a library function.

1. What is the difference between model training and model inference?
2. Why should a prediction API normally avoid calling `.fit()` for each request?
3. What is a prediction service?
4. What is serialization? What is deserialization?
5. Why is saving the complete scikit-learn pipeline often safer than saving only the final estimator?
6. What is the purpose of a model metadata file?
7. Why should a `joblib` artifact come from a trusted source?
8. Why can a model saved with one library version cause problems in a different environment?
9. What are the main parts of an HTTP request?
10. What are the main parts of an HTTP response?
11. What is the difference between an HTTP method and a URL path?
12. Why is `GET` suitable for a simple health check?
13. Why is `POST` commonly used for a prediction request?
14. What is the difference between a `200`, `404`, `422`, and `503` status code?
15. What does REST mean, and which practical design ideas are useful for a simple API?
16. What is JSON, and which data types does it support?
17. Why is JSON not the same as a Python dictionary literal?
18. What does a Pydantic `BaseModel` define?
19. What is the purpose of `Field(ge=0)`?
20. What does `ConfigDict(extra="forbid")` do?
21. What is the difference between `model_dump()` and `model_dump_json()`?
22. What does the `@app.get()` decorator do in FastAPI?
23. What does the `@app.post()` decorator do?
24. What is a path operation function?
25. What is Uvicorn's role when running a FastAPI application?
26. What information is available at `/docs`?
27. Why should the model be loaded once during application startup?
28. What is the purpose of `request.app.state` in our example?
29. Why do we use a Pydantic request model for `/predict`?
30. Why does the prediction route create a one-row Pandas DataFrame?
31. Why should the response model be defined separately from the request model?
32. What should `/health` check in a model-serving application?
33. Why is a `422` response appropriate for invalid request data?
34. Why should internal exception details normally remain in server logs?
35. What is the difference between API availability and model readiness?
36. Why does `async def` not automatically make CPU-bound inference faster?
37. How can a test verify that an invalid temperature is rejected?
38. Why should a probability returned by a classifier not be described as a guarantee?
39. What should an API do if it receives a category not observed during training?
40. Which additional controls might be needed before exposing a prediction API to external users?

---

## 34. Self-Study Learning Resources

Use official documentation to deepen your understanding and verify API details.

1. [FastAPI — First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/) — create an application, define routes, run the server, and inspect automatic documentation.
2. [FastAPI — Request Body](https://fastapi.tiangolo.com/tutorial/body/) — receive structured request data using Pydantic models.
3. [FastAPI — Response Model](https://fastapi.tiangolo.com/tutorial/response-model/) — validate, document, and filter API responses.
4. [FastAPI — Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) — raise HTTP errors and understand request validation errors.
5. [FastAPI — Testing](https://fastapi.tiangolo.com/tutorial/testing/) — use `TestClient` with `pytest`.
6. [Pydantic — Models](https://docs.pydantic.dev/latest/concepts/models/) — define data models, validate input, and serialize model instances.
7. [Pydantic — Fields](https://docs.pydantic.dev/latest/concepts/fields/) — defaults, field constraints, and metadata.
8. [scikit-learn — Model Persistence](https://scikit-learn.org/stable/model_persistence.html) — persistence options, security, and environment compatibility.
9. [MDN — HTTP Request Methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods) — method semantics and properties.
10. [MDN — HTTP Response Status Codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) — status code categories and meanings.

Documentation changes over time. Check the version installed in your environment and use the current official documentation when resolving version-specific questions.

---

## 35. Looking Ahead — Week 14: Containers, Reproducibility & Intro to CI

In Week 13, we created a Python application that loads a fitted model and exposes it through HTTP.

However, the service still depends on its runtime environment:

- Python version;
- installed packages;
- operating-system libraries;
- application source files;
- model artifacts;
- environment configuration.

A service that runs on one computer may fail on another if these dependencies are not reproduced.

In Week 14, we will study:

- why environment differences cause failures;
- containers and images;
- Docker fundamentals;
- Dockerfiles;
- dependency isolation;
- reproducible AI applications;
- an introduction to Continuous Integration;
- GitHub Actions.

We will use the FastAPI prediction service as a natural candidate for containerization.

```text
Week 13
Python model API
      ↓
Week 14
Package the API + dependencies + runtime configuration
      ↓
Reproducible container image
      ↓
Run and test the same service in another environment
```

---

## Week 13 Key Message

> **Training creates a fitted model. Inference uses that fitted model. An API makes inference available to other applications through a clear and testable contract.**

A dependable prediction service combines a trusted model artifact, consistent preprocessing, validated JSON input, meaningful HTTP responses, structured output, and automated tests.

The goal is not merely to make a model respond to a URL. The goal is to make its predictions accessible through software that other developers can understand, test, and use responsibly.
