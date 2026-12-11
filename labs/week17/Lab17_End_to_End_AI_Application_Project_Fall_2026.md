# AI-216 -- Programming for Artificial Intelligence

## Lab 17: End-to-End AI Application Project

------------------------------------------------------------------------

### Week #: 17

### Topic: Complete AI Systems, Data Pipelines, Evaluation, APIs, Reproducibility, Documentation & Technical Defense

------------------------------------------------------------------------

## 1. Objective

The objective of this lab is to bring together the programming, data,
machine-learning, API, LLM, RAG, testing, and deployment concepts
developed throughout AI-216.

You will design and implement a small but complete AI application. The
goal is not simply to train a model or make one API endpoint work. You
must demonstrate how the parts of an AI system connect:

-   a clearly defined problem and intended user;
-   a validated data pipeline and explicit data contract;
-   an AI component selected for a justified reason;
-   an evaluation process that explains both strengths and limitations;
-   an application interface, such as a FastAPI service;
-   tests that cover important components and failure cases;
-   reproducible setup and execution;
-   documentation that allows another developer to understand and run
    the project;
-   a demonstration and evidence-based defense of engineering decisions.

The supplied starter project scaffolds the lecture's **Equipment
Inspection Decision-Support API** as a teaching pathway. You may use it
as your project or adapt the same engineering requirements to an
instructor-approved problem and dataset.

------------------------------------------------------------------------

## 2. Background

A notebook that trains a model is not, by itself, a complete AI
application. A complete system must move information reliably from input
to output and make its behavior understandable to users and developers.

For example, an API may accept a request but fail because its fields do
not match the training features. A model may achieve a reasonable test
score but be unsuitable for the intended decision. A service may work
locally but fail in a clean environment because dependencies or model
artifacts are missing.

This lab focuses on integration and engineering judgment. You will
connect the work from earlier weeks:

-   Python modules, functions, data structures, and clean code;
-   Pandas-based data validation and preparation;
-   scikit-learn preprocessing and model workflows;
-   evaluation metrics and validation;
-   project structure, configuration, logging, and tests;
-   Pydantic and FastAPI;
-   Docker and CI concepts;
-   foundation-model APIs and RAG, when they genuinely add value.

### Application scenario: Equipment Inspection Decision Support

The default teaching scenario is a fictional maintenance team that wants
a prototype API to receive equipment readings and return an inspection
flag for human review.

The supplied dataset includes:

  Field                  Meaning
  ---------------------- ---------------------------------------
  `record_id`            Unique record identifier
  `site`                 Categorical site label
  `machine_type`         Categorical machine type
  `temperature_c`        Temperature reading in Celsius
  `vibration_mm_s`       Vibration reading
  `runtime_hours`        Accumulated runtime
  `days_since_service`   Days since the recorded service event
  `needs_inspection`     Binary teaching target

The `record_id` is useful for traceability and validation, but it must
not be used as a predictive feature.

**Important limitation:** the supplied records and labels are synthetic
teaching data. They are not real maintenance evidence. The application
must not be used to certify equipment as safe, control machinery,
replace maintenance procedures, or make autonomous shutdown decisions.
Its prediction is a demonstration output that requires qualified human
review.

### What you will build

For the default pathway, your project will contain:

1.  a data loader and validation layer;
2.  a training workflow with a baseline and a candidate model;
3.  an evaluation report and model manifest;
4.  a saved preprocessing-and-model pipeline;
5.  a prediction service;
6.  a FastAPI application with `/health`, `/ready`, and `/predict`;
7.  offline unit and API tests;
8.  reproducible setup instructions and a Dockerfile;
9.  a CI test workflow;
10. project documentation and a short technical demonstration.

### Project pathway choices

**Path A --- Supplied capstone pathway (recommended)**

Use the included synthetic equipment-inspection dataset and complete the
starter project. This pathway gives every student a consistent system to
integrate and demonstrate.

**Path B --- Approved project of your own**

You may use a project from an earlier lab or a different AI problem if
the instructor approves its scope and data. It must still demonstrate
the same engineering outcomes: problem definition, data contract, AI
component, evaluation, application/API, tests, reproducibility,
documentation, and a technical defense. Do not force an LLM or RAG
component into a problem that does not need one.

### Suggested system flow

``` text
TRAINING
CSV / approved data
       |
       v
Data validation and contract
       |
       v
Train/test split
       |
       v
Preprocessing + baseline + candidate model
       |
       v
Evaluation report
       |
       v
Model artifact + manifest

INFERENCE
Client request
       |
       v
Pydantic validation
       |
       v
FastAPI route
       |
       v
Application service
       |
       v
Saved AI component
       |
       v
Structured response + human-review notice
```

------------------------------------------------------------------------

## 3. Tools & Libraries

The default pathway uses:

-   Python 3.11 or a compatible Python 3.x environment
-   VS Code or another Python editor
-   Git and GitHub
-   `pandas`
-   `scikit-learn`
-   `joblib`
-   `FastAPI`
-   `Pydantic`
-   `uvicorn`
-   `pytest`
-   `httpx` for FastAPI test support
-   Docker Desktop or Docker Engine, if available
-   GitHub Actions for continuous integration

Install the starter dependencies:

``` bash
python -m venv .venv
```

Activate the environment.

**Windows PowerShell**

``` powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

``` bash
source .venv/bin/activate
```

Install the project dependencies:

``` bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-dev.txt
```

The default ML pathway does not require a paid API key or a live
external AI API. If you add an LLM or hosted embedding service, protect
credentials with environment variables, document expected usage/cost,
and keep live network calls out of ordinary unit tests.

------------------------------------------------------------------------

## 4. Tasks

### Task 1: Define the Problem, User, Scope, and Acceptance Criteria (Basic)

**Problem Statement**

Before writing model or API code, define what the application is
intended to do. A vague project title such as "AI for maintenance" is
not a sufficient problem definition.

For the supplied pathway, assume a fictional maintenance team wants a
prototype that accepts structured readings and returns an inspection
flag for a human reviewer.

Create `docs/project_brief.md` using the supplied template.

Your brief must identify:

1.  the problem being addressed;
2.  the intended user;
3.  the decision or workflow that the application supports;
4.  the input data and expected output;
5.  the AI approach you selected and why;
6.  at least three functional requirements;
7.  at least three non-functional requirements;
8.  explicit non-goals and limitations;
9.  measurable acceptance criteria.

Example acceptance criteria should be testable, not vague:

  -----------------------------------------------------------------------
  Requirement                         Example acceptance criterion
  ----------------------------------- -----------------------------------
  Data validation                     The training workflow rejects a
                                      dataset missing a required feature
                                      column.

  API validation                      A request missing `machine_type`
                                      receives HTTP 422.

  Prediction response                 A valid request returns a binary
                                      prediction, probability-like model
                                      output, model version, and review
                                      notice.

  Reproducibility                     Another developer can follow the
                                      README to install dependencies,
                                      train the model, run tests, and
                                      start the API.

  Documentation                       The README explains intended use,
                                      evaluation, limitations, and API
                                      examples.
  -----------------------------------------------------------------------

Also explain why your project uses a deterministic rule, classical ML,
an LLM, RAG, or a justified hybrid. Do not choose a more complicated AI
approach merely because it is available.

**Deliverable**

-   `docs/project_brief.md`
-   A short explanation of your chosen AI approach and its non-goals.

**Focus Concepts**

-   Problem framing
-   Functional and non-functional requirements
-   Scope control
-   Acceptance criteria
-   Choosing an appropriate AI technique

------------------------------------------------------------------------

### Task 2: Build and Validate the Data Pipeline (Basic)

**Problem Statement**

A model should not be trained on data whose structure and quality have
not been checked. Your data layer must fail clearly when the input
violates the project's data contract.

For Path A, inspect `data/equipment_inspections.csv` and complete
`app/data.py`.

Implement a function that:

1.  loads the CSV using Pandas;
2.  rejects an empty dataset;
3.  checks all required columns;
4.  checks that `record_id` is present and unique;
5.  rejects missing target values, while recording feature missingness;
6.  verifies that the target contains only the expected binary labels;
7.  checks that present numeric feature values are valid and finite, and
    rejects negative values for non-negative measurements;
8.  preserves missing feature values so the fitted preprocessing
    Pipeline can impute them without data leakage;
9.  returns a validated DataFrame.

Use the feature list defined in the starter. Do not include `record_id`
in the model feature matrix.

For Path B, document your source, schema, units, target (if supervised),
missing-value policy, validation rules, and any privacy constraints.
Implement equivalent validation for your own dataset.

**Questions to answer in your documentation**

-   Which columns are identifiers, features, and targets?
-   What does each numeric field measure, and in what unit?
-   What should happen when a required column is missing?
-   How will you detect duplicate records?
-   Which feature values may be missing, and how will you handle them?
-   Why should imputation be fitted only on the training partition?
-   Which checks are specific to your problem domain?

**Deliverable**

-   A working data-validation module.
-   `docs/data_contract.md` describing the schema and validation rules.
-   Tests for valid data, expected feature missingness, and at least
    three invalid-data cases.

**Focus Concepts**

-   Pandas
-   Data contracts
-   Data quality checks
-   Feature/target separation
-   Fail-fast validation

------------------------------------------------------------------------

### Task 3: Train an AI Component and Record Reproducibility (Intermediate)

**Problem Statement**

Build a training workflow that can be run by another developer. Training
and inference must use the same preprocessing and feature contract.

For Path A, complete `app/modeling.py` and `scripts/train.py`.

Your workflow must:

1.  load the validated dataset;
2.  separate features and target;
3.  create a train/test split before fitting preprocessing;
4.  use a fixed random seed and stratification where appropriate;
5.  create a simple baseline, such as `DummyClassifier`;
6.  create a candidate preprocessing-and-model pipeline;
7.  fit only on the training partition;
8.  evaluate on the held-out test partition;
9.  save the fitted candidate pipeline;
10. save a JSON manifest describing the model and training setup.

The supplied dataset contains missing feature values. Preserve them
during data validation and handle them inside the scikit-learn
`Pipeline`, using an imputer fitted on the training partition. Do not
fit an imputer on the full dataset before splitting. The starter expects
a `Pipeline` containing a `ColumnTransformer`. Use an appropriate
numeric preprocessing path and categorical encoding. Ensure unknown
categories at inference do not crash the encoder.

Your manifest should record at least:

-   model version;
-   artifact filename;
-   Python and scikit-learn versions;
-   feature columns and target column;
-   random seed and test fraction;
-   training dataset SHA-256 hash;
-   evaluation metrics.

You may add dependency versions, data-source details, and training
timestamp. Never serialize an API key or other secret into the manifest.

**Important:** the held-out test set is for evaluation. Do not
repeatedly tune the model against it and then report it as an untouched
final test.

Run the completed training workflow:

``` bash
python -m scripts.train
```

The default workflow should generate `artifacts/model.joblib`,
`artifacts/manifest.json`, and `reports/evaluation_report.json`.

**Deliverable**

-   A runnable training command.
-   A saved model artifact and manifest generated locally.
-   A short explanation of why the selected baseline and candidate are
    appropriate.

**Focus Concepts**

-   scikit-learn `Pipeline`
-   `ColumnTransformer`
-   Train/test split
-   Baseline comparison
-   Model persistence
-   Reproducibility metadata

------------------------------------------------------------------------

### Task 4: Evaluate the Model and the Complete Application (Intermediate)

**Problem Statement**

A single accuracy value is not enough to explain whether an AI component
is useful. Your evaluation must connect metrics to the problem and
inspect the behavior of the complete application.

Create `docs/evaluation_report.md`.

For Path A, report at least:

1.  the baseline metrics;
2.  the candidate model metrics;
3.  accuracy, precision, recall, and F1;
4.  ROC-AUC when both classes are present in the evaluation partition;
5.  a confusion matrix;
6.  the number of evaluation records;
7.  the split strategy and random seed;
8.  a brief analysis of false positives and false negatives;
9.  at least one limitation of the dataset or evaluation.

If you compare results by `site` or `machine_type`, report group sizes
and avoid drawing conclusions from very small groups. Do not invent a
performance threshold. Explain which errors matter most for the intended
workflow and why.

Evaluate the application as well as the model. Include scenarios such
as:

-   a valid prediction request;
-   a missing required field;
-   an unexpected field;
-   a negative value where the schema forbids it;
-   a missing or incompatible model artifact;
-   a prediction-service failure.

For Path B, use metrics appropriate to the chosen approach. An LLM/RAG
project should include representative questions, evidence or citation
checks, abstention behavior, and error analysis---not just a few
attractive example answers.

**Deliverable**

-   `docs/evaluation_report.md`
-   A baseline-versus-candidate comparison.
-   A written interpretation of errors and limitations.

**Focus Concepts**

-   Classification metrics
-   Confusion matrix
-   Baseline comparison
-   Error analysis
-   Model evaluation versus application evaluation

------------------------------------------------------------------------

### Task 5: Build the Inference Service and API (Intermediate)

**Problem Statement**

A trained model is useful to an application only when the application
can accept valid inputs, invoke the correct component, and return a
stable response.

For Path A, complete the API-related starter modules.

Implement:

1.  a Pydantic request schema that validates the six model features;
2.  a response schema with prediction, estimated probability, model
    version, review flag, and notice;
3.  an `InspectionService` that prepares the request as a DataFrame and
    calls the saved pipeline;
4.  an application factory that accepts the service as a dependency;
5.  the following endpoints:

  -----------------------------------------------------------------------
  Endpoint                            Purpose
  ----------------------------------- -----------------------------------
  `GET /health`                       Confirms that the process is alive.

  `GET /ready`                        Confirms that the prediction
                                      service and model are available.

  `POST /predict`                     Validates a request and returns a
                                      structured prediction response.
  -----------------------------------------------------------------------

Use HTTP 422 for invalid request data. Use an appropriate
service-unavailable response when the prediction component is
unavailable. Do not expose stack traces, filesystem paths, secrets, or
internal exception details to API callers.

The response must identify the model version and clearly communicate
that the output requires human review. The supplied data is synthetic;
do not imply that the result is a real equipment-safety assessment.

For Path B, implement an equivalent interface appropriate to your
project and document its request/response contract.

Start the completed API locally:

``` bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to inspect the interactive API
documentation.

**Deliverable**

-   Working service and API modules.
-   `examples/sample_request.json`.
-   A short API usage example in the README.

**Focus Concepts**

-   Pydantic schemas
-   FastAPI
-   Service-layer separation
-   Dependency injection
-   HTTP status codes
-   Training/inference feature consistency

------------------------------------------------------------------------

### Task 6: Test the System at Multiple Levels (Advanced)

**Problem Statement**

A successful manual demo does not prove that the system behaves
correctly in other cases. Add automated tests that check components
independently and verify the API contract.

For Path A, complete and extend the tests in `tests/`.

Your test suite must cover:

1.  valid data loading;
2.  missing required data columns;
3.  duplicate identifiers or invalid target labels;
4.  model pipeline fitting and prediction shape;
5.  service response fields and probability range;
6.  `/health` and `/ready`;
7.  a valid `/predict` request;
8.  missing, unexpected, and invalid request fields;
9.  prediction behavior when the service is unavailable.

Use a fake pipeline for service and API tests. The API tests should not
require a previously trained model artifact. This keeps the tests fast
and makes them independent of a live model server.

For Path B, use fake clients or deterministic test doubles for any
hosted LLM or embedding provider. Ordinary unit tests must not require a
paid API key or make uncontrolled external requests.

Run:

``` bash
python -m pytest -q
```

Add tests for at least two edge cases that are important to your
project.

**Deliverable**

-   Passing automated tests.
-   A short description of the test layers and any untested risks.

**Focus Concepts**

-   Unit tests
-   Integration tests
-   API contract tests
-   Test doubles and dependency injection
-   Edge-case handling

------------------------------------------------------------------------

### Task 7: Make the Application Reproducible and Package It (Advanced)

**Problem Statement**

Another developer should be able to understand the required environment
and run the project without relying on undocumented steps from your
laptop.

For Path A:

1.  keep runtime and development dependencies clearly separated;
2.  document the Python version and setup commands;
3.  record the dataset hash, model version, feature contract, split
    seed, and relevant package versions;
4.  ensure generated model artifacts are not accidentally committed;
5.  complete the supplied Dockerfile;
6.  review `.dockerignore` and `.gitignore`;
7.  add or complete the GitHub Actions workflow so tests run on pushes
    and pull requests.

Build the Docker image if Docker is available:

``` bash
docker build -t ai216-lab17:local .
```

Train the model locally before running the container. The model artifact
is intentionally not included in the starter package. Mount the
generated artifact directory read-only when running the container.

**macOS / Linux**

``` bash
docker run --rm -p 8000:8000 \
  -v "$(pwd)/artifacts:/app/artifacts:ro" \
  ai216-lab17:local
```

**Windows PowerShell**

``` powershell
docker run --rm -p 8000:8000 `
  -v "${PWD}/artifacts:/app/artifacts:ro" `
  ai216-lab17:local
```

If Docker is not available in your environment, complete the Dockerfile
and document the limitation. Do not claim that an image was built or
tested if it was not.

For Path B, provide equivalent reproducibility evidence for your chosen
application. If it uses external APIs, document configuration and secret
handling without committing credentials.

**Deliverable**

-   Runtime and development dependency files.
-   Dockerfile and `.dockerignore`.
-   GitHub Actions test workflow.
-   Reproducibility information in the README and manifest.
-   Evidence of commands actually run.

**Focus Concepts**

-   Dependency management
-   Artifact provenance
-   Environment reproducibility
-   Docker
-   Continuous integration
-   Secret and generated-file hygiene

------------------------------------------------------------------------

### Task 8: Document, Demonstrate, and Defend Your Engineering Decisions (Advanced)

**Problem Statement**

A complete project must be understandable by another developer and
defensible to a technical reviewer. Prepare the following documents:

-   `README.md` --- project purpose, setup, training, tests, API usage,
    evaluation summary, limitations, and links to supporting documents;
-   `docs/architecture.md` --- components, interfaces, training flow,
    inference flow, and failure paths;
-   `docs/evaluation_report.md` --- metrics, setup, errors, and
    interpretation;
-   `docs/model_card.md` --- intended use, data, evaluation,
    limitations, and human oversight;
-   `docs/decisions/` --- at least one short architecture decision
    record explaining a meaningful trade-off;
-   `docs/demo_script.md` --- the order in which you will demonstrate
    the system.

Prepare a concise demonstration using this sequence:

1.  State the problem, intended user, and non-goals.
2.  Show the data contract and validation.
3.  Explain the selected AI approach and training workflow.
4.  Present evaluation evidence and limitations.
5.  Demonstrate a valid API request.
6.  Demonstrate at least one invalid request or failure case.
7.  Show automated tests and reproducible setup.
8.  Explain one important engineering trade-off and one known
    limitation.

Every team member should understand the overall architecture and be able
to explain the components and decisions for which they were responsible.
A strong defense is evidence-based; do not claim production readiness or
real-world validity without supporting evidence.

**Deliverable**

-   Complete project documentation.
-   A working demonstration.
-   A concise defense of architecture, evaluation, reliability, and
    limitations.

**Focus Concepts**

-   Technical documentation
-   Architecture decisions
-   Responsible AI
-   Engineering communication
-   Evidence-based technical defense

------------------------------------------------------------------------

### Optional Challenge: Add a Justified LLM or RAG Component

Extend the project only if a language-model or retrieval component
solves a real requirement that the existing system does not address.

Possible extensions:

-   retrieve relevant maintenance procedure excerpts for a human
    reviewer;
-   summarize a structured inspection report;
-   explain a prediction using only approved, traceable evidence;
-   add a natural-language interface that converts a user request into a
    validated structured query.

If you add RAG, preserve source metadata and citations, test retrieval
separately from generation, and ensure the application can abstain when
evidence is insufficient. If you add an LLM, validate structured output
and handle provider errors, latency, and cost. Keep external calls
behind an interface so tests can use a fake client.

Do not allow generated text to override the deterministic model output
or replace a qualified human decision. Do not combine ML, LLM, and RAG
merely to make the architecture look more advanced.

------------------------------------------------------------------------

## 5. GitHub Submission Checklist

Before submitting, ensure that:

-   [ ] Your project is pushed to the course repository under
    `labs/week17/` (or the location assigned by the instructor).
-   [ ] The repository contains a clear `README.md`.
-   [ ] The problem statement, intended user, scope, and non-goals are
    documented.
-   [ ] The data contract and validation rules are documented.
-   [ ] Training and inference use a consistent feature contract.
-   [ ] The AI component is compared with a baseline or otherwise
    justified.
-   [ ] Evaluation results and limitations are reported honestly.
-   [ ] The API contract and example request are documented.
-   [ ] Tests cover important success and failure paths.
-   [ ] Dependency and reproducibility information is recorded.
-   [ ] Docker and CI files are included, with only verified execution
    claims.
-   [ ] `.env`, API keys, private data, local virtual environments,
    caches, and unnecessary model artifacts are not committed.
-   [ ] The project includes architecture, evaluation, and model-card
    documentation.
-   [ ] Meaningful commit messages are used.
-   [ ] Each team member can explain the system and defend engineering
    decisions.

A suggested repository structure is:

``` text
labs/week17/
├── README.md
├── app/
├── scripts/
├── data/
├── artifacts/
├── reports/
├── docs/
│   ├── project_brief.md
│   ├── data_contract.md
│   ├── architecture.md
│   ├── evaluation_report.md
│   ├── model_card.md
│   ├── demo_script.md
│   └── decisions/
├── tests/
├── examples/
├── .github/
│   └── workflows/
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
└── requirements-dev.txt
```

Do not commit generated model artifacts unless the instructor explicitly
requests them and the repository policy permits it. Document how to
generate or obtain the artifact from a trusted source.

------------------------------------------------------------------------

## 6. LinkedIn / Written Reflection (Required)

Write a **3--5 line reflection** covering:

-   Which integration task required the most engineering judgment?
-   What did evaluation reveal that a successful demo alone could not
    show?
-   Which design decision would you change if the project had to support
    real users?
-   What limitation should a user understand before relying on the
    application?

Students who prefer privacy may submit a written reflection instead of a
public LinkedIn post.

------------------------------------------------------------------------

## 7. Expected Learning Outcomes

After completing this lab, students should be able to:

-   define a focused AI application problem and measurable acceptance
    criteria;
-   validate data using an explicit data contract;
-   select and integrate an appropriate AI component;
-   train and evaluate a reproducible model workflow;
-   distinguish model quality from complete-application quality;
-   expose AI functionality through a documented API;
-   test components and failure paths without depending on live paid
    services;
-   package an application with reproducible dependencies and CI checks;
-   document architecture, evaluation, intended use, and limitations;
-   demonstrate a complete AI application and defend engineering
    decisions with evidence.

------------------------------------------------------------------------
