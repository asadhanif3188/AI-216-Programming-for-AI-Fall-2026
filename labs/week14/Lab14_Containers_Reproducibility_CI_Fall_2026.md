# AI-216 – Programming for Artificial Intelligence

## Lab 14: Containers, Reproducibility & Introduction to CI

---

### Week #: 14  
### Topic: Docker, Containerizing a FastAPI Model Service & GitHub Actions

---

## 1. Objective

The objective of this lab is to help students move a working AI inference service from a developer-specific Python environment into a **containerized and more reproducible runtime environment**.

Students will extend the equipment-inspection FastAPI service developed in Week 13 by:

- separating runtime dependencies from development dependencies;
- preparing a Docker build context;
- writing a Dockerfile;
- building and running a Docker image;
- checking API availability, ports, logs, and container lifecycle;
- applying basic container security and reproducibility practices.

An optional advanced task introduces **Continuous Integration (CI)** with GitHub Actions so that Python tests—and optionally a Docker image build—run automatically when code is pushed.

> **Central idea:** A project should not depend on undocumented software installed on one developer's computer. Its runtime requirements should be described, packaged, and checked.

---

## 2. Background

In Week 13, you developed a FastAPI service that loads a serialized scikit-learn pipeline and exposes `/health` and `/predict` endpoints.

The service can work on your computer but fail on another machine if the Python version, installed packages, model artifact, file paths, or configuration are different.

This lab introduces two engineering practices:

### Containers

A container packages an application with its runtime environment and required files. Docker uses a **Dockerfile** to build an image. A container is created from that image.

You will package the Week 13 service with:

- a Python runtime;
- runtime Python dependencies;
- the FastAPI application;
- the trained model artifact and metadata;
- a command that starts Uvicorn.

### Continuous Integration

Continuous Integration automatically runs defined checks when code changes are pushed or submitted through a pull request.

In the optional CI task, GitHub Actions will:

1. check out the repository;
2. set up Python;
3. install development dependencies;
4. run the project's tests;
5. optionally build the Docker image after tests pass.

### Important prerequisite

This lab builds on the **completed Week 13 FastAPI project**. The provided starter project retains the Week 13 TODOs. Complete those implementation tasks first.

Before building the image, run the training script and make sure these generated files exist:

```text
artifacts/
├── equipment_pipeline.joblib
└── model_metadata.json
```

The generated artifact files are ignored by Git. They should be created locally or by the CI build job; do not commit them as ordinary source files.

### Dataset note

The equipment-inspection dataset is synthetic teaching data carried forward from earlier labs. It is not real maintenance evidence and must not be used to make real-world maintenance, safety, or operational decisions.

---

## 3. Tools & Libraries

- Python 3.10+ (use the Python version documented for the project)
- Docker Engine or Docker Desktop
- Docker CLI
- VS Code or another code editor
- FastAPI and Uvicorn
- scikit-learn and joblib
- `pip` and `pytest`
- Git and GitHub
- GitHub Actions (optional advanced task)

**Docker requirement:** You need access to a working Docker Engine to build and run the container. Installing only the Docker CLI is not sufficient. If your computer cannot run Docker, use an instructor-approved lab environment.

No image registry account is required. **Do not publish the image to Docker Hub or another registry for this lab.**

---

## 4. Tasks

### Task 1: Verify the Week 13 API and Model Artifact (Basic)

**Problem Statement**

Before packaging an application, you must verify that the application works in its current environment. A container should package a working application—not hide an unfinished implementation.

Use your completed Week 13 equipment-inspection API project.

**Your Tasks**

1. Create and activate a project virtual environment if you have not already done so.
2. Install the project's current dependencies. In the supplied Lab 14 starter, use `requirements-dev.txt`. If you are using your own Week 13 project and have not yet created that file, use its existing requirements file for this initial check; you will separate the files in Task 2.
3. Run the Week 13 automated tests.
4. Execute `train_model.py` to generate the fitted model pipeline and metadata.
5. Confirm that both expected files exist in `artifacts/`.
6. Start the FastAPI application locally.
7. Check the `/health` endpoint and open `/docs`.
8. Send one valid prediction request using the example payload from `examples/sample_prediction.json`.

**Expected Deliverables**

- Evidence that the Week 13 tests pass.
- A short environment record containing your Python and key package versions.
- Confirmation that the model artifact and metadata were generated.
- A successful local health check.

**Focus Concepts**

- Pre-container validation
- Python environment inspection
- Model serialization
- Training vs. inference
- API readiness

**Important:** If the Week 13 TODOs are incomplete, fix them before continuing. A failed preflight check should be investigated rather than ignored.

---

### Task 2: Separate Runtime and Development Dependencies (Basic)

**Problem Statement**

A deployed prediction service needs its runtime packages. It does not normally need the test runner and every development tool used by the developer.

**Your Tasks**

1. Review the existing `requirements.txt`.
2. Keep only packages needed to run the FastAPI prediction service in `requirements.txt`.
3. Create `requirements-dev.txt`.
4. Make `requirements-dev.txt` include the runtime requirements and add the packages needed for tests, including `pytest` and `httpx`.
5. Install the development requirements in a clean virtual environment.
6. Confirm that the application tests can still be executed.
7. Explain why the Docker image should install runtime dependencies rather than development dependencies.

**Expected Deliverables**

- Updated `requirements.txt`.
- New `requirements-dev.txt`.
- A short explanation of the difference between runtime and development dependencies.

**Focus Concepts**

- Dependency isolation
- Runtime vs. development dependencies
- Reproducible environments
- Smaller and more focused runtime images

---

### Task 3: Prepare the Docker Build Context (Intermediate)

**Problem Statement**

Docker can only use files that are available in its build context. Copying every local file into an image can make builds slower and may expose files that do not belong in the runtime image.

**Your Tasks**

1. Review the starter `.dockerignore`.
2. Exclude local development files such as:
   - `.git/`
   - `.venv/`
   - Python cache directories
   - pytest cache and coverage output
   - local `.env` files
   - log files
3. Consider whether `tests/`, `data/`, `examples/`, notebooks, and local archives are needed by the runtime service.
4. Exclude files that are not required by the runtime image.
5. Make sure `app/`, `requirements.txt`, and `artifacts/` remain available to the Docker build.
6. Explain why `artifacts/` must not be excluded in this lab.

**Expected Deliverables**

- Completed `.dockerignore`.
- A short note identifying which project files are copied into the runtime image and which are excluded.

**Focus Concepts**

- Docker build context
- `.dockerignore`
- Image contents
- Model artifact availability
- Secret protection

**Important:** The generated model files are ignored by Git, but they are still available to a local Docker build when present in the project directory. Do not add `artifacts/` to `.dockerignore`.

---

### Task 4: Create a Dockerfile for the FastAPI Service (Intermediate)

**Problem Statement**

You must describe how Docker should construct an image that can run your Week 13 API without depending on the host machine's project virtual environment.

**Your Tasks**

Complete the provided `Dockerfile`.

Your Dockerfile should:

1. Use the Python base image discussed in the Week 14 lecture.
2. Set `/app` as the working directory.
3. Set appropriate Python environment variables for container execution.
4. Copy `requirements.txt` before application source code.
5. Install runtime dependencies.
6. Copy the `app/` directory.
7. Copy the generated `artifacts/` directory.
8. Document the API port.
9. Start the FastAPI application with Uvicorn.
10. Ensure Uvicorn listens on `0.0.0.0` inside the container.

**Advanced Requirement**

Create a dedicated non-root user and configure the container to run the API as that user. Check that the user can read the application files and model artifact.

**Expected Deliverables**

- Completed `Dockerfile`.
- A short explanation of at least five Dockerfile instructions used in your image.
- A note explaining the difference between `RUN` and `CMD`.

**Focus Concepts**

- Dockerfile
- Base images
- Working directory
- Dependency installation
- Image layers and caching
- Runtime command
- Non-root execution

---

### Task 5: Build and Inspect the Docker Image (Intermediate)

**Problem Statement**

A Dockerfile is only a set of build instructions. You must build an image and inspect the result.

**Your Tasks**

1. Confirm that the model artifact and metadata exist.
2. Open a terminal in the project root.
3. Build an image with a meaningful name and tag.
4. Inspect the list of local images.
5. Inspect the image metadata using `docker image inspect equipment-api:week14`.
6. Record the image name and tag.
7. If the build fails, identify the failing instruction and investigate the build output.

**Command to begin with**

```bash
docker build -t equipment-api:week14 .
```

**Expected Deliverables**

- Successful local image build.
- Image name and tag.
- A screenshot or copied terminal output showing the image in the local image list.
- One paragraph describing the build process.

**Focus Concepts**

- `docker build`
- Image tags
- Build context
- Docker build output
- Image inspection

---

### Task 6: Run and Test the Containerized API (Advanced)

**Problem Statement**

A successfully built image does not automatically mean the service is reachable. You must start a container, publish its port, and verify the application from the host machine.

**Your Tasks**

1. Start a container in detached mode from your image.
2. Map host port `8000` to container port `8000`.
3. Open the `/health` endpoint.
4. Open the interactive `/docs` page.
5. Send a valid prediction request.
6. Inspect the container logs with `docker logs`.
7. Stop and remove the container using `docker stop` and `docker rm`.
8. Start the same image using a different host port, such as `9000`, while keeping the container port unchanged.
9. Verify that the service is reachable through the new host port.

**Commands to explore**

```bash
docker run -d --name equipment-api -p 8000:8000 equipment-api:week14
```

In another terminal, check the service and logs. When finished, stop and remove the container. Then test a different host port, for example:

```bash
docker run --rm --name equipment-api-alt -p 9000:8000 equipment-api:week14
```

In another terminal, check:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

Use `docker ps`, `docker logs`, `docker stop`, and `docker rm` to inspect and manage the container. If port `8000` is already occupied, use another host port.

**Expected Deliverables**

- A successful health response from the container.
- Evidence that the prediction endpoint responds.
- Container log output.
- A short explanation of `HOST_PORT:CONTAINER_PORT`.
- Evidence that you stopped and removed the test container.

**Focus Concepts**

- `docker run`
- Port publishing
- `EXPOSE` vs. `-p`
- Container lifecycle
- Logs and troubleshooting
- Image reuse

---

### Task 7 (Optional Advanced): Create a GitHub Actions Test Workflow

**Problem Statement**

Running tests manually is useful, but developers can forget to run them. CI automates selected checks whenever code changes.

**Your Tasks**

1. Create the directory `.github/workflows/`.
2. Create a workflow file named `ci.yml`.
3. Configure it to run on pushes and pull requests.
4. Use a GitHub-hosted Ubuntu runner.
5. Check out the repository.
6. Set up the project's Python version.
7. Install dependencies from `requirements-dev.txt`.
8. Run the test suite with `python -m pytest -v`.
9. Commit and push the workflow.
10. Open the repository's **Actions** tab and inspect the workflow result.
11. If it fails, read the failed job and step logs and investigate the cause.

**Expected Deliverables**

- `.github/workflows/ci.yml`.
- A successful GitHub Actions run, or a documented explanation of the failure and the steps taken to investigate it.
- A short explanation of workflow, runner, job, and step.

**Focus Concepts**

- Continuous Integration
- GitHub Actions
- YAML workflow structure
- Events and triggers
- Runners, jobs, and steps
- Automated testing

**Important:** The CI workflow is optional in the core lab. If the Week 13 implementation is incomplete, the tests are expected to fail. Complete the application before treating a failing workflow as a CI configuration problem.

---

### Task 8 (Optional Challenge): Build the Docker Image in CI

**Problem Statement**

Extend your workflow so that the Docker image is built automatically—but only after the Python test job succeeds.

**Your Tasks**

1. Add a second job named `container-build`.
2. Configure it to depend on the test job.
3. Remember that separate GitHub Actions jobs normally use separate fresh runners.
4. Check out the repository again in the build job.
5. Set up Python and install runtime dependencies.
6. Run `python train_model.py` to generate the model artifact.
7. Build the Docker image.
8. Use the commit SHA as the image tag.
9. Confirm that the workflow builds the image successfully.
10. Do not publish the image to Docker Hub or another registry.

**Expected Deliverables**

- Updated workflow with a test job and a dependent container-build job.
- A successful CI image-build result, or a documented diagnosis of any failure.
- A short explanation of why the model artifact must be generated before the Docker build.

**Focus Concepts**

- Job dependencies
- `needs`
- Fresh CI runners
- Generated build inputs
- Commit-specific image tags
- Automated container builds

---

## 5. GitHub Submission Checklist

Before submitting, ensure:

- [ ] Your project is pushed to: `labs/week14/`
- [ ] Your Week 13 FastAPI implementation is complete.
- [ ] `requirements.txt` contains runtime dependencies.
- [ ] `requirements-dev.txt` contains test/development dependencies.
- [ ] A completed `Dockerfile` is included.
- [ ] A completed `.dockerignore` is included.
- [ ] Your README explains how to build and run the image.
- [ ] Your README documents the API endpoints and port mapping.
- [ ] Your README records the image name and tag used.
- [ ] Optional: `.github/workflows/ci.yml` is included.
- [ ] Optional: the GitHub Actions run is linked or documented.
- [ ] Meaningful commit messages are used.
- [ ] No `.env` file, API key, password, or other secret is committed.
- [ ] Generated `.joblib` model files and local environment folders are not committed.
- [ ] The README briefly explains design decisions and challenges faced.

---

## 6. LinkedIn / Written Reflection (Required)

Write a **3–5 line reflection** covering:

- What problem does Docker solve for your FastAPI application?
- Which part of containerization or dependency isolation was most challenging?
- Why is it useful to automate tests with CI?
- How do containers and CI contribute to reliable AI engineering?

(Students who prefer privacy may submit a written reflection instead.)

---

## 7. Expected Learning Outcomes

After completing this lab, students should be able to:

- Explain why environment differences can break an application.
- Separate runtime and development dependencies.
- Prepare a Docker build context using `.dockerignore`.
- Write a Dockerfile for a FastAPI model-inference service.
- Build a Docker image and run a container.
- Verify API endpoints through a published container port.
- Inspect container logs and manage the container lifecycle.
- Apply basic practices such as non-root execution and secret exclusion.
- (Optional) Create a GitHub Actions workflow that runs Python tests.
- (Optional) Build a Docker image automatically after tests pass.

---

## Lab 14 Key Message

> **A working AI service should be more than a program that runs on one computer. Package its environment, document how it starts, and automate checks that help detect problems early.**

---
