# AI-216: Programming for Artificial Intelligence

## Week 14 Lecture Handout — Containers, Reproducibility & Introduction to CI

**Semester:** Fall 2026  
**Week:** 14  
**Theme:** Package an AI service with its runtime environment, then automatically verify important project behavior

---

## 1. Why Week 14 Matters

In Week 12, we moved from notebook-oriented work toward maintainable Python projects. We introduced project structure, virtual environments, dependency management, configuration, logging, type hints, and automated tests.

In Week 13, we turned a trained machine-learning workflow into a prediction service. We saved a fitted pipeline, defined an API contract with Pydantic, and exposed `/health` and `/predict` endpoints through FastAPI.

A new problem appears as soon as another person tries to run that service:

- Which Python version should they install?
- Which versions of FastAPI, Pandas, and scikit-learn are required?
- Does the application need system libraries?
- Is the model artifact available at the expected path?
- Does the service listen on the correct network interface?
- Will the same setup work on a teammate's computer and on a CI server?

A project may work correctly on one machine and fail on another because the environments are different.

This week introduces two engineering practices that help address this problem:

1. **Containers** package an application with a defined runtime environment.
2. **Continuous Integration (CI)** automatically checks a project when code changes.

Our running example is the equipment-inspection prediction API from Week 13.

```text
Python project
     |
     | source code + dependencies + model artifact
     v
Dockerfile
     |
     | docker build
     v
Container image
     |
     | docker run
     v
Running FastAPI container
     |
     | HTTP request
     v
Prediction response

Code change
     |
     | push / pull request
     v
GitHub Actions workflow
     |
     +--> install dependencies
     +--> run tests
     +--> build container image
     |
     v
Visible pass / fail result
```

The important shift is from:

> "I can run this application on my computer."

to:

> **"I can describe, package, and automatically check the environment and steps required to run this application."**

### Connection to the course

| Week | What it contributes |
|---|---|
| Week 10 — Machine Learning Workflows | A fitted preprocessing-and-model pipeline |
| Week 11 — Model Evaluation & Validation | Evidence about model behavior and limitations |
| Week 12 — AI Software Engineering | Project structure, dependencies, configuration, logging, and tests |
| Week 13 — Model Inference & APIs | A FastAPI service that loads the model and accepts prediction requests |
| **Week 14 — Containers, Reproducibility & Intro to CI** | A containerized service and an automated workflow that tests and builds it |
| Week 15 — LLM Application Engineering | We will apply similar engineering practices to applications that call foundation-model APIs |

> **AI engineering question:** How can we make an AI application easier to run consistently—and detect problems before a change is accepted?

---

## 2. Week 14 Learning Outcomes

By the end of this lecture, you should be able to:

1. Explain why an application can work on one machine and fail on another.
2. Distinguish application code, dependencies, configuration, data, and model artifacts.
3. Explain what a container is and how it differs from a virtual machine.
4. Distinguish a container image from a running container.
5. Describe the roles of the Docker client, Docker daemon, image registry, and container runtime.
6. Explain the purpose of common Dockerfile instructions such as `FROM`, `WORKDIR`, `COPY`, `RUN`, `ENV`, `USER`, `EXPOSE`, and `CMD`.
7. Build an image from a Dockerfile and run a container from that image.
8. Explain the difference between an image port declaration and publishing a port to the host.
9. Use `.dockerignore` to control the Docker build context.
10. Explain why containers are useful for dependency isolation and reproducible application environments.
11. Identify important limitations of container-based reproducibility.
12. Apply introductory Dockerfile practices such as dependency-layer caching and non-root execution.
13. Explain the purpose of Continuous Integration and distinguish it from deployment.
14. Identify the main parts of a GitHub Actions workflow: events, runners, jobs, steps, and actions.
15. Create a basic GitHub Actions workflow that installs Python dependencies and runs `pytest`.
16. Extend a CI workflow to build a Docker image after tests pass.
17. Interpret basic CI failures and use workflow logs to investigate them.
18. Explain why a successful CI run does not, by itself, prove that an AI model is accurate, fair, or safe.

---

## 3. Environment, Tools, and Scope

### 3.1 Tools used in this lecture

| Tool | Purpose |
|---|---|
| Python | Runs the FastAPI application and training code |
| `pip` | Installs Python packages |
| Docker Engine | Builds images and runs containers |
| Docker Desktop | Provides a convenient Docker environment on Windows and macOS |
| Docker CLI | Sends commands to Docker |
| Dockerfile | Describes how to build an image |
| Docker Hub or another registry | Stores and distributes images |
| Git and GitHub | Track source changes and host the repository |
| GitHub Actions | Runs automated workflows |
| `pytest` | Executes the project's automated tests |
| FastAPI and Uvicorn | Provide the prediction API and ASGI server |

You need a working Docker installation to execute the Docker commands. Docker Desktop is one common option for Windows and macOS. Linux users may use Docker Engine or another compatible container runtime.

### 3.2 What we will and will not cover

| We study in Week 14 | We leave for later or advanced study |
|---|---|
| Environment differences | Complete infrastructure management |
| Container and image concepts | Kernel and container-runtime internals |
| Dockerfile fundamentals | Advanced BuildKit features |
| Build and run commands | Large-scale orchestration with Kubernetes |
| Port mapping and basic persistence | Advanced networking and storage systems |
| Reproducible dependency environments | Fully hermetic and bit-for-bit reproducible builds |
| GitHub Actions fundamentals | Complex reusable workflow design |
| Python tests and image build in CI | Automated production deployment |
| Basic image security practices | Full container supply-chain security programs |

This is an introductory engineering lecture. We will build a useful working example without pretending that a single Dockerfile or CI workflow is a complete production platform.

---

# Part I — Environment Differences and Reproducibility

## 4. Why Environment Differences Cause Failures

An application does not run in isolation from its environment. Its behavior can depend on:

- the Python interpreter version;
- installed Python packages;
- operating-system libraries;
- environment variables;
- file paths and permissions;
- available data and model artifacts;
- network settings;
- CPU architecture and hardware capabilities.

Consider two developers working on the same project.

```text
Developer A                         Developer B
-----------                         -----------
Python 3.13                         Python 3.11
scikit-learn 1.7                    scikit-learn 1.4
FastAPI 0.12x                       FastAPI 0.10x
model artifact available            model artifact missing
correct working directory           different working directory
        |                                    |
        v                                    v
Application starts                  Import or file error
```

The source code may be identical while the runtime conditions are not.

### 4.1 Basic Example — Inspect the Python Environment

```python
import platform
import sys

print("Python version:", sys.version)
print("Python executable:", sys.executable)
print("Operating system:", platform.platform())
```

The output helps identify which interpreter and operating system are running the code.

A common beginner mistake is installing a package with one Python interpreter and executing the project with another.

For example:

```bash
python -m pip install fastapi
python -c "import fastapi; print(fastapi.__version__)"
```

Using `python -m pip` connects the package installer to the selected Python interpreter.

### 4.2 Intermediate Example — Inspect Dependency Versions

```python
from importlib.metadata import PackageNotFoundError, version

packages = [
    "numpy",
    "pandas",
    "scikit-learn",
    "fastapi",
    "pydantic",
]

for package in packages:
    try:
        print(f"{package}: {version(package)}")
    except PackageNotFoundError:
        print(f"{package}: not installed")
```

Suppose the application was tested with one version of scikit-learn, but another machine installs a substantially different version.

The difference may affect:

- available parameters;
- default behavior;
- preprocessing behavior;
- serialization compatibility;
- warnings or errors.

Recording dependencies is therefore part of application engineering.

### 4.3 Advanced Example — A Model Artifact Depends on Its Environment

In Week 13, we saved a fitted scikit-learn pipeline with `joblib`.

```python
import joblib

model = joblib.load("artifacts/equipment_pipeline.joblib")
prediction = model.predict(new_readings)
```

The code is short, but loading the artifact assumes that the serving environment is compatible with the environment that created it.

A model metadata file can record useful context:

```json
{
  "model_version": "2026.1",
  "framework": "scikit-learn",
  "sklearn_version": "record-the-tested-version",
  "python_version": "record-the-tested-version",
  "features": [
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service"
  ]
}
```

The values above are illustrative placeholders, not claims about a particular installed environment.

**Key idea:** A model artifact is not independent of the software that created and loads it. Keep the artifact, its metadata, and its compatible dependency environment together.

---

## 5. What Do We Mean by Reproducibility?

Reproducibility is the ability to repeat a defined process under documented conditions and obtain behavior that is sufficiently consistent for the intended purpose.

It has several dimensions.

| Dimension | What should be recorded or controlled? |
|---|---|
| Code | Source revision, configuration, and entry point |
| Runtime | Python version, operating-system base, and required system libraries |
| Dependencies | Package versions and dependency-resolution information |
| Data | Dataset identity, schema, version, and preprocessing assumptions |
| Model | Artifact identity, model version, and training metadata |
| Execution | Random seeds, relevant settings, and external-service assumptions |

A container can help package the runtime and application dependencies. It does not automatically capture every other dimension.

### 5.1 Basic Example — Repeat a Script with a Fixed Random Seed

```python
import random

random.seed(42)

values = [random.random() for _ in range(5)]

print(values)
```

A fixed seed makes this example repeatable under the same relevant random-number-generator behavior.

It does not guarantee that every machine-learning workflow is bit-for-bit identical across all operating systems, library versions, hardware, or parallel execution settings.

### 5.2 Intermediate Example — Record the Inputs to an Experiment

```python
experiment = {
    "source_revision": "replace-with-git-commit",
    "python_version": "record-at-runtime",
    "dataset_version": "equipment-inspections-v1",
    "model_version": "2026.1",
    "random_state": 42,
    "test_size": 0.20,
}
```

This dictionary is not a complete experiment-tracking system. It demonstrates that reproducibility requires recording more than a model file.

### 5.3 Advanced Example — Separate Environment Reproducibility from Model Quality

Imagine that a model is containerized and produces the same prediction every time for a particular request.

That tells us something about repeatability, but it does not tell us whether the prediction is correct.

```text
Container starts consistently
          |
          v
Same request reaches the model
          |
          v
Same prediction is returned
          |
          +---- Does not prove the prediction is correct
          |
          +---- Does not prove the model is fair
          |
          +---- Does not prove the model is safe for deployment
```

Reproducibility is an engineering property. Model validity still depends on data quality, evaluation, context, and appropriate use.

---

# Part II — Containers and Docker Fundamentals

## 6. What Is a Container?

A **container** is an isolated process that runs with its own view of files, processes, and networking, using the host machine's operating-system kernel.

A container packages an application with the files and dependencies needed to run it.

For our FastAPI example, the container environment can include:

- a Python runtime;
- FastAPI and Uvicorn;
- Pandas and scikit-learn;
- the application source code;
- the model artifact and its metadata;
- the command used to start the API.

The goal is to reduce reliance on software that happens to be installed on the host computer.

### 6.1 Basic Example — Run Python Without Installing It into the Project Environment

```bash
docker run --rm python:3.13-slim python --version
```

Conceptually, Docker:

1. obtains the `python:3.13-slim` image if it is not available locally;
2. creates a container from that image;
3. runs the Python version command;
4. removes the stopped container because `--rm` was supplied.

The Python runtime is provided by the image rather than by the project's host virtual environment.

### 6.2 Intermediate Example — Run a Small Python Command in a Container

```bash
docker run --rm python:3.13-slim python -c "print('Hello from a container')"
```

The command runs inside the container.

The terminal that launched it remains on the host machine. Docker manages the process and its isolated environment.

### 6.3 Advanced Example — Compare a Host Process and a Container Process

```text
Host operating system
|
+-- Browser process
|
+-- Code editor process
|
+-- Python virtual environment process
|
+-- Docker-managed container
    |
    +-- Python runtime
    +-- Installed application packages
    +-- FastAPI application process
```

The container does not need to use the host's project virtual environment. It has its own filesystem and installed packages.

**Important:** A container is not a complete virtual machine. Containers share the host kernel. On Windows and macOS, Docker Desktop commonly runs Linux containers inside a managed Linux virtual machine.

---

## 7. Containers vs. Virtual Machines

Containers and virtual machines both provide isolation, but they work differently.

| Feature | Container | Virtual machine |
|---|---|---|
| Main unit | Isolated process | Virtual computer |
| Operating-system kernel | Shared with host kernel | Guest operating system has its own kernel |
| Startup overhead | Usually lower | Usually higher |
| Typical size | Often smaller | Often larger |
| Isolation model | Process and namespace isolation | Hypervisor and guest operating-system isolation |
| Common use | Package and run application components | Run separate operating systems or stronger environment boundaries |

This comparison is conceptual. Actual startup time, resource use, and security depend on the implementation and configuration.

### 7.1 Basic Example — Think of a Container as a Packaged Process

A FastAPI container may run one API process:

```text
Container: equipment-api
    |
    +-- Python
    +-- FastAPI
    +-- Uvicorn
    +-- Model artifact
    +-- API process
```

### 7.2 Intermediate Example — Separate Application Components

A larger application might use:

```text
Application
|
+-- Frontend container
|
+-- API container
|
+-- Database container
|
+-- Background worker container
```

Each component can be built, started, stopped, and updated independently.

A container is not automatically a microservice. Containerization is a packaging and runtime approach; service boundaries are an architectural decision.

### 7.3 Advanced Example — Why Containers Are Not a Perfect Security Boundary

Containers provide useful isolation, but they share the host kernel and depend on correct runtime configuration.

A container should not be treated as a magical security wall.

Good practices include:

- use trusted base images;
- avoid running as root when it is not required;
- minimize installed packages;
- avoid placing secrets in images;
- keep the host and container runtime updated;
- restrict permissions and network access where appropriate.

---

## 8. Image vs. Container

These two terms are related but not interchangeable.

**Image:** A packaged, immutable template containing the filesystem and configuration needed to start an application.

**Container:** A running or stopped instance created from an image.

```text
Dockerfile
    |
    | build
    v
Image: equipment-api:week14
    |
    +----------------------+
    |                      |
    v                      v
Container A             Container B
running API             another API instance
```

One image can be used to create multiple containers.

An image is not modified when a container writes data. A running container has a writable layer on top of the image layers.

### 8.1 Basic Example — Build an Image

```bash
docker build -t hello-python:1.0 .
```

This command asks Docker to build an image using the Dockerfile and current directory as the build context.

### 8.2 Intermediate Example — Start a Container from an Image

```bash
docker run --rm hello-python:1.0
```

The image provides the files and default command. Docker creates a container and starts its main process.

### 8.3 Advanced Example — One Image, Multiple Containers

```bash
docker run --rm --name demo-one hello-python:1.0
docker run --rm --name demo-two hello-python:1.0
```

Both containers use the same image.

For a long-running service, each container may have a distinct name and host port mapping. Containers should not accidentally compete for the same host port.

### Image layers and the writable layer

Images are built from layers. A base image provides lower layers; later Dockerfile instructions add application dependencies and files.

When a container starts, Docker adds a writable layer for that container.

This has an important consequence:

> Data written only to a container's writable layer should be treated as temporary.

If the container is removed, its writable layer is removed too. Use a volume or bind mount when data must persist beyond the life of a container.

---

## 9. The Docker Architecture

Docker commonly involves several cooperating components.

| Component | Responsibility |
|---|---|
| Docker CLI | Accepts commands such as `docker build` and `docker run` |
| Docker daemon / Engine | Manages images, containers, networks, and volumes |
| Builder | Processes Dockerfile instructions and produces images |
| Registry | Stores and distributes images |
| Container runtime | Starts and manages container processes |

A simplified workflow:

```text
Developer terminal
       |
       | docker build / docker run
       v
Docker CLI
       |
       v
Docker Engine / builder
       |
       +---- pull base image from registry
       |
       +---- read Dockerfile and build context
       |
       +---- create image
       |
       +---- create and start container
```

Docker Desktop provides an integrated experience for Docker on supported desktop platforms. On Linux, Docker Engine can be used directly.

### 9.1 Basic Example — Check Docker Availability

```bash
docker --version
docker version
```

`docker --version` reports the CLI version. `docker version` attempts to report both client and server information.

If the daemon is unavailable, the CLI may be installed while Docker commands that need the Engine still fail.

### 9.2 Intermediate Example — Inspect Local Images and Containers

```bash
docker image ls
docker container ls
docker container ls -a
```

- `docker image ls` lists local images.
- `docker container ls` lists running containers.
- `docker container ls -a` includes stopped containers.

### 9.3 Advanced Example — Inspect a Container's Logs

```bash
docker logs equipment-api
docker logs --follow equipment-api
```

The `--follow` option streams new log output.

Logs are often the first place to investigate when a container starts and then exits.

---

## 10. Image Names, Tags, and Registries

Images are commonly stored in registries such as Docker Hub or GitHub Container Registry.

An image reference can contain:

```text
registry / namespace / repository : tag
```

Example:

```text
docker.io/library/python:3.13-slim
```

| Part | Example | Meaning |
|---|---|---|
| Registry | `docker.io` | Image registry |
| Namespace | `library` | Image namespace |
| Repository | `python` | Image repository |
| Tag | `3.13-slim` | Image variant or version label |

If a registry is omitted, Docker normally uses Docker Hub as the default registry.

### 10.1 Basic Example — Pull an Image

```bash
docker pull python:3.13-slim
```

This downloads the image if it is not already available locally.

### 10.2 Intermediate Example — Tag an Application Image

```bash
docker build -t equipment-api:week14 .
docker image ls
```

The image is tagged with the name `equipment-api` and tag `week14`.

A tag helps humans identify an image. It is not, by itself, a guarantee that the underlying image bytes will never change.

### 10.3 Advanced Example — Use a Commit-Specific Tag

A CI workflow can tag an image with the source commit:

```bash
docker build -t equipment-api:COMMIT_SHA .
```

In a GitHub Actions workflow, the expression `${{ github.sha }}` can supply the commit SHA:

```yaml
- name: Build image
  run: docker build -t equipment-api:${{ github.sha }} .
```

This makes it easier to connect an image build to the source revision that produced it.

---

## 11. Dockerfile Fundamentals

A **Dockerfile** is a plain-text file named `Dockerfile` with no file extension. It contains instructions that Docker uses to build an image.

The instructions are processed from top to bottom.

| Instruction | Purpose |
|---|---|
| `FROM` | Selects the base image |
| `WORKDIR` | Sets the working directory inside the image |
| `COPY` | Copies files from the build context into the image |
| `RUN` | Executes a command during image construction |
| `ENV` | Sets an environment variable in the image |
| `USER` | Selects the user used for later instructions and runtime |
| `EXPOSE` | Documents the port the application expects to use |
| `CMD` | Defines the default command used to start a container |

### 11.1 Basic Example — A Minimal Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY hello.py .

CMD ["python", "hello.py"]
```

If `hello.py` contains:

```python
print("Hello from Docker")
```

then build and run it:

```bash
docker build -t hello-python:1.0 .
docker run --rm hello-python:1.0
```

The Dockerfile says:

1. Start with an image that has Python.
2. Use `/app` as the working directory.
3. Copy the script into that directory.
4. Run the script when a container starts.

### 11.2 Intermediate Example — Install Python Dependencies

Suppose a project has a `requirements.txt` file.

```text
fastapi
uvicorn
pandas
scikit-learn
joblib
```

A simple Dockerfile can install these packages:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

CMD ["python", "-m", "app"]
```

The final command is only an illustration. A FastAPI application is normally started using an ASGI server such as Uvicorn.

### 11.3 Advanced Example — Understand Build-Time and Run-Time Commands

Compare:

```dockerfile
RUN python -m pip install --no-cache-dir -r requirements.txt
```

with:

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`RUN` executes while Docker is building the image. Its result becomes part of the image.

`CMD` defines the default process to run when a container starts.

A command in `RUN` is not the same as the application's startup command.

### `CMD` and `ENTRYPOINT`

- `CMD` supplies a default command or default arguments.
- `ENTRYPOINT` defines the executable that the container is designed to run.
- They can be combined, but their interaction should be understood before overriding commands.

For an introductory FastAPI service, an exec-form `CMD` is sufficient:

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

The JSON-array form is called the exec form. It starts the process directly rather than placing an additional shell between Docker and the application.

---

## 12. Build Context and `.dockerignore`

When you run:

```bash
docker build -t equipment-api:week14 .
```

the final `.` identifies the **build context**: the directory whose files are available to the build.

Dockerfile instructions such as `COPY` can only access files available inside that context.

A large context can slow builds. It may also accidentally include files that should not be packaged, such as local virtual environments or secret files.

A `.dockerignore` file tells Docker which files and directories to exclude from the build context.

### 12.1 Basic Example — Exclude a Virtual Environment

```text
.venv/
```

The local virtual environment is not needed inside the image. The image will install its own dependencies.

### 12.2 Intermediate Example — Exclude Development Files

```text
.git/
.venv/
__pycache__/
.pytest_cache/
*.py[cod]
*.log
.env
```

This keeps common local development files out of the build context.

### 12.3 Advanced Example — `.dockerignore` for the Week 13 API

```text
# Git and local development environments
.git/
.venv/
**/__pycache__/
.pytest_cache/
.coverage
htmlcov/

# Local environment and logs
.env
.env.*
*.log

# Tests and teaching data are not needed by the runtime image
tests/
data/
examples/
*.ipynb

# Generated documentation and local archives
*.zip
```

Notice what is **not** excluded:

```text
app/
artifacts/
requirements.txt
Dockerfile
```

The API needs the application package, the fitted model artifact, and its metadata.

The example below copies `artifacts/` into the image, so the model artifact must be generated before the image is built.

**Security note:** A `.dockerignore` file is useful, but it is not a replacement for secret management. Never place passwords, API keys, private certificates, or other secrets in the image build context unless a secure, purpose-built build-secret mechanism is being used.

---

## 13. Dependency Isolation Inside a Container

Week 12 introduced Python virtual environments.

A virtual environment isolates Python packages for a project on the host machine.

A container provides a broader runtime boundary that can include:

- a Python interpreter;
- installed Python packages;
- application files;
- selected operating-system libraries;
- the application startup command.

The two concepts solve related but different problems.

| Virtual environment | Container |
|---|---|
| Isolates Python package installations | Packages the application runtime and filesystem |
| Uses the host operating system | Runs as an isolated process using the host kernel |
| Useful for local development | Useful for consistent execution across compatible hosts |
| Does not package the Python interpreter itself | Can include a specific Python runtime |
| Does not define network port publishing | Can be configured with container networking |

You can use a host virtual environment while developing and a container for a consistent runtime. You do not normally need to create a second Python virtual environment inside a simple application container.

### 13.1 Basic Example — Host Environment

```bash
python -m venv .venv
```

Activate it and install project dependencies:

```bash
python -m pip install -r requirements.txt
```

### 13.2 Intermediate Example — Container Environment

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt
```

The image includes the selected Python runtime and the dependencies installed during the build.

### 13.3 Advanced Example — Separate Runtime and Development Dependencies

A project can separate what is needed to serve predictions from what is needed to test and develop the application.

`requirements.txt`:

```text
numpy>=1.26
pandas>=2.1
scikit-learn>=1.4
joblib>=1.3
fastapi[standard]>=0.115
pydantic>=2.0
```

`requirements-dev.txt`:

```text
-r requirements.txt
pytest>=8.0
httpx>=0.27
```

The container installs the runtime dependencies. A developer or CI test job installs `requirements-dev.txt`.

The minimum-version constraints above are illustrative and align with the Week 13 teaching project. They are **not a complete dependency lock**. For stronger repeatability, use a tested lock file or fully resolved dependency specification and use it consistently during training, testing, and serving.

---

## 14. Build a Docker Image for the FastAPI Model Service

We will now connect the concepts to the Week 13 equipment-inspection API.

The service expects:

```text
app/
├── __init__.py
├── config.py
├── main.py
├── model_service.py
├── schemas.py
└── training.py

artifacts/
├── equipment_pipeline.joblib
└── model_metadata.json

requirements.txt
train_model.py
```

The exact implementation of the API was introduced in Week 13. This week focuses on packaging and running it.

### Before building the image

The model artifact must exist because the API loads it during application startup.

From the project root, after completing the Week 13 training code, run:

```bash
python train_model.py
```

Expected output files:

```text
artifacts/
├── equipment_pipeline.joblib
└── model_metadata.json
```

The model artifact should come from a trusted training process. Week 13 explained that `joblib` uses pickle-based serialization and that loading an untrusted artifact can execute code.

### 14.1 Basic Example — The Required Runtime Dependencies

For this example, `requirements.txt` contains the runtime packages:

```text
numpy>=1.26
pandas>=2.1
scikit-learn>=1.4
joblib>=1.3
fastapi[standard]>=0.115
pydantic>=2.0
```

`fastapi[standard]` includes a convenient standard set of FastAPI dependencies, including a server suitable for this teaching example.

### 14.2 Intermediate Example — A First Dockerfile for the API

Create a file named exactly `Dockerfile` in the project root:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY artifacts/ ./artifacts/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

This is a useful first version. It packages the runtime dependencies, application code, and model artifact.

It is not yet the strongest version of the Dockerfile. We will improve it shortly.

### 14.3 Advanced Example — Improve the Dockerfile

```dockerfile
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY artifacts/ ./artifacts/

RUN groupadd --system app \
    && useradd --system --gid app app \
    && chown -R app:app /app

USER app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Let's understand the additions.

**Environment variables**

```dockerfile
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
```

- `PYTHONDONTWRITEBYTECODE=1` prevents Python from writing `.pyc` bytecode files.
- `PYTHONUNBUFFERED=1` makes Python output appear promptly in container logs.

**Non-root user**

```dockerfile
RUN groupadd --system app \
    && useradd --system --gid app app \
    && chown -R app:app /app

USER app
```

The application runs as a dedicated non-root user rather than as root.

**Port declaration**

```dockerfile
EXPOSE 8000
```

This documents the port used by the service. It does not publish the port to the host by itself.

**Startup command**

```dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Uvicorn starts the FastAPI application. The application listens on all network interfaces inside the container.

### Why does the Dockerfile copy `requirements.txt` before application code?

Docker can reuse a cached layer when its inputs have not changed.

If application source files change but `requirements.txt` does not, Docker may reuse the dependency-installation layer.

This is one reason to copy dependency manifests before frequently changing source files.

---

## 15. Build and Run the Container

After generating the model artifact and creating the Dockerfile, build the image from the project root.

### 15.1 Basic Example — Build the Image

```bash
docker build -t equipment-api:week14 .
```

Breakdown:

- `docker build` starts an image build;
- `-t equipment-api:week14` assigns a name and tag;
- `.` supplies the current directory as the build context.

If the build succeeds, inspect the image:

```bash
docker image ls
```

### 15.2 Intermediate Example — Run the FastAPI Service

```bash
docker run --rm \
  --name equipment-api \
  -p 8000:8000 \
  equipment-api:week14
```

The command maps the host's port `8000` to the container's port `8000`.

The terminal remains attached to the container's output. Press `Ctrl+C` to stop the foreground process.

Open these addresses on the host machine:

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

### 15.3 Advanced Example — Run in the Background and Inspect Logs

```bash
docker run -d \
  --name equipment-api \
  -p 8000:8000 \
  equipment-api:week14
```

Inspect the running container:

```bash
docker ps
docker logs equipment-api
docker logs --follow equipment-api
```

Stop and remove it:

```bash
docker stop equipment-api
docker rm equipment-api
```

If you used `--rm` in the original `docker run` command, Docker removes the stopped container automatically.

### A useful distinction

- `docker build` creates an image.
- `docker run` creates and starts a container.
- `docker ps` lists running containers.
- `docker logs` displays container output.
- `docker stop` asks a running container to stop.
- `docker rm` removes a stopped container.

---

## 16. Ports and Networking

A FastAPI application inside a container listens on a container network interface.

Two separate settings are important:

1. The address and port on which the application listens inside the container.
2. The host-to-container port mapping used to reach the service from outside.

### 16.1 Basic Example — Listen on the Container Interface

Correct for a service intended to be reached through container networking:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

If the service listens only on `127.0.0.1` inside the container, it may not be reachable through the container's external network interface.

### 16.2 Intermediate Example — Publish a Port

```bash
docker run --rm -p 8000:8000 equipment-api:week14
```

The format is:

```text
-p HOST_PORT:CONTAINER_PORT
```

So:

```text
-p 9000:8000
```

means:

```text
Host machine:       port 9000
Container:          port 8000
```

The API can then be reached at:

```text
http://127.0.0.1:9000
```

### 16.3 Advanced Example — `EXPOSE` Does Not Publish a Port

This Dockerfile instruction:

```dockerfile
EXPOSE 8000
```

documents the expected container port.

It does not automatically make the service reachable from the host.

The run command performs the mapping:

```bash
docker run -p 8000:8000 equipment-api:week14
```

Remember:

> **The application must listen on the correct interface, and Docker must publish the port when host access is required.**

---

## 17. Container Lifecycle, Logs, and Inspection

A container has a lifecycle.

```text
Image
  |
  | docker run
  v
Created
  |
  v
Running
  |
  +---- docker stop ----> Stopped
  |                         |
  |                         +---- docker start ----> Running
  |
  +---- process exits ---> Exited
                            |
                            +---- docker rm -------> Removed
```

### 17.1 Basic Example — List Containers

```bash
docker ps
docker ps -a
```

The first command shows running containers. The second includes stopped containers.

### 17.2 Intermediate Example — Read Application Logs

```bash
docker logs equipment-api
```

If FastAPI fails during startup because the model artifact is missing, the logs may reveal the cause.

Avoid returning internal stack traces or filesystem paths to API clients. Keep technical details in server logs and return safe error messages through the API.

### 17.3 Advanced Example — Open a Shell Inside a Running Container

```bash
docker exec -it equipment-api sh
```

This opens a shell inside the running container, if the image includes a shell.

You can inspect:

```bash
pwd
ls
python --version
python -m pip list
```

Use this as a debugging aid, not as the normal way to modify a container. If the application needs a change, update the source or Dockerfile and build a new image.

---

## 18. Persistence: Containers Are Replaceable

A container should usually be treated as disposable.

If an application writes a file only into its container's writable layer, removing the container removes that data.

For persistent data, use storage outside the container's writable layer.

Two common mechanisms are:

- **Volume:** Docker-managed persistent storage.
- **Bind mount:** A host path made available inside the container.

### 18.1 Basic Example — Understand Ephemeral Storage

```text
Container
  |
  +-- Application files from image
  |
  +-- Writable container layer
        |
        +-- temporary output
```

When the container is removed, its writable layer is removed.

### 18.2 Intermediate Example — Bind-Mount a Host Directory

For a local development setup:

```bash
docker run --rm \
  -p 8000:8000 \
  --mount type=bind,source="$(pwd)/artifacts",target=/app/artifacts,readonly \
  equipment-api:week14
```

This makes the host's `artifacts/` directory visible inside the container as read-only.

The exact path syntax may differ in PowerShell or other shells.

A read-only mount is useful when the service should read an artifact but should not modify it.

### 18.3 Advanced Example — Choose Where Model Artifacts Belong

There are several possible designs:

| Design | Benefit | Trade-off |
|---|---|---|
| Copy model artifact into the image | Image and model version travel together | A model update requires a new image |
| Mount the artifact at runtime | Model can be updated independently of application image | Deployment must supply the correct artifact |
| Retrieve from a model registry or object store | Centralized model lifecycle | Requires authentication, network access, and version management |

For this introductory lecture, we copy the artifact into the image so the example is easy to reproduce.

A production system may use a model registry or another controlled artifact-delivery mechanism.

---

## 19. Configuration and Secrets

An image should not contain machine-specific secrets.

Examples of secrets include:

- database passwords;
- private API keys;
- access tokens;
- signing keys;
- private certificates.

Do not place secrets directly in:

- Python source code;
- Dockerfiles;
- committed `.env` files;
- image labels;
- build arguments intended for secret values.

### 19.1 Basic Example — A Configuration Value

A non-secret setting can be supplied as an environment variable:

```bash
docker run --rm \
  -e APP_ENV=development \
  equipment-api:week14
```

The application can read it with:

```python
import os

app_environment = os.getenv("APP_ENV", "development")

print("Environment:", app_environment)
```

### 19.2 Intermediate Example — Keep Local Environment Files Out of Git

A local `.env` file may contain development settings.

Add it to `.gitignore` and `.dockerignore`:

```text
.env
.env.*
```

A safe example file can be committed if it contains only placeholder values:

```text
APP_ENV=development
LOG_LEVEL=INFO
```

Never put real secrets into the example file.

### 19.3 Advanced Example — Supply a Local Environment File at Runtime

```bash
docker run --rm \
  --env-file .env \
  -p 8000:8000 \
  equipment-api:week14
```

The environment file is read by Docker on the host and its variables are supplied to the container.

This is a convenient local-development mechanism. Production secrets should be supplied through an appropriate secret-management facility.

---

## 20. Image Layers and Build Cache

Docker builds an image by processing Dockerfile instructions.

The build system may reuse a previously built layer when the instruction and relevant inputs have not changed.

This is called **build caching**.

### 20.1 Basic Example — A Change to Application Code

Suppose the Dockerfile is:

```dockerfile
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
```

If a Python file inside `app/` changes but `requirements.txt` does not, Docker may reuse the dependency-installation layer.

### 20.2 Intermediate Example — A Less Efficient Order

```dockerfile
COPY . .

RUN python -m pip install --no-cache-dir -r requirements.txt
```

When any copied file changes, the `COPY . .` layer changes. The dependency-installation step may then need to run again.

### 20.3 Advanced Example — A More Cache-Friendly Order

```dockerfile
WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY artifacts/ ./artifacts/
```

This separates dependency installation from frequently changing application code.

The cache is an optimization, not a correctness guarantee. If a dependency manifest changes, Docker should rebuild the relevant dependency layer.

---

## 21. Dockerfile Best Practices for AI Applications

A working Dockerfile is a starting point. A maintainable and safer Dockerfile also considers image size, security, caching, and dependency compatibility.

### 21.1 Basic Example — Use an Explicit Base Image Family

Prefer an intentional base image:

```dockerfile
FROM python:3.13-slim
```

Avoid using an unqualified or uncontrolled `latest` tag in a teaching example where the Python version matters.

The `slim` variant is smaller than a full image, but it may not contain operating-system packages required by every Python dependency. If a package needs a native library, install the required system dependency deliberately.

### 21.2 Intermediate Example — Run as a Non-Root User

```dockerfile
RUN groupadd --system app \
    && useradd --system --gid app app \
    && chown -R app:app /app

USER app
```

The application process receives fewer privileges than it would when running as root.

Make sure files that the application must read are accessible to that user. If the application must write to a directory, grant only the necessary permissions.

### 21.3 Advanced Example — Keep the Runtime Image Focused

For a prediction service, the runtime image normally needs:

- the Python runtime;
- runtime Python dependencies;
- the API application;
- the model artifact and metadata;
- required runtime configuration.

It usually does not need:

- the full training dataset;
- the test suite;
- notebooks;
- local virtual environments;
- Git history;
- temporary files;
- development-only packages.

A `.dockerignore` file and selective `COPY` instructions help keep the image focused.

### More practices to remember

1. **Use trusted base images.** Prefer images maintained by trusted publishers.
2. **Use explicit versions.** Avoid relying on a moving `latest` tag for important dependencies.
3. **Understand mutable tags.** A tag can point to a different image after its publisher updates it.
4. **Consider digest pinning.** A digest identifies exact image content, but it also means updates must be managed deliberately.
5. **Rebuild regularly.** Rebuild and review images to receive relevant security updates.
6. **Do not embed secrets.** Use runtime configuration or secure secret mechanisms.
7. **Use a non-root user.** Do not grant privileges the application does not need.
8. **Keep the image small.** Do not install development tools that are not required at runtime.
9. **Keep containers replaceable.** Store persistent data outside the container's writable layer.
10. **Treat serialized model artifacts as trusted code inputs.** Do not load untrusted pickle-based artifacts.

### A note about pinning and updates

Pinning an image digest can make the base-image selection exact, but it also prevents the build from automatically moving to newer patched image content.

A responsible process combines controlled version selection with regular review and update work. Reproducibility and security maintenance must be considered together.

---

## 22. Optional Advanced Concepts: Health Checks and Multi-Stage Builds

These concepts are useful to recognize even if you do not implement them in the first lab.

### 22.1 Basic Example — Application Health Endpoint

Week 13 introduced:

```text
GET /health
```

The endpoint reports whether the model is available and the API can serve requests.

A health endpoint is an application-level check. It is different from merely checking whether a container process exists.

### 22.2 Intermediate Example — Docker `HEALTHCHECK`

A Dockerfile can define a health-check command:

```dockerfile
HEALTHCHECK --interval=30s \
            --timeout=3s \
            --start-period=10s \
            --retries=3 \
    CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/health', timeout=2)"
```

Docker periodically runs the command and records whether the container is healthy or unhealthy.

This example assumes the application exposes `/health` and that the endpoint returns a successful HTTP response when the model is ready.

A health status does not automatically fix an application or guarantee that an orchestrator will restart it. Restart and remediation behavior must be configured separately.

### 22.3 Advanced Example — Multi-Stage Builds

A **multi-stage build** uses more than one `FROM` instruction.

The purpose is to separate build-time work from the files needed in the final runtime image.

Conceptually:

```dockerfile
FROM python:3.13-slim AS builder

# Install or prepare dependencies and build-time assets.
# This stage may contain tools that are not needed at runtime.


FROM python:3.13-slim AS runtime

# Copy only the required runtime files from the builder stage.
# Start the application from this final stage.
```

The final stage can omit build tools and temporary files from earlier stages.

Multi-stage builds are useful when compiling native extensions, creating static assets, or separating testing/building from runtime packaging.

Do not add multiple stages merely to make a Dockerfile look advanced. Use them when they provide a clear benefit.

---

# Part III — Introduction to Continuous Integration

## 23. What Is Continuous Integration?

**Continuous Integration (CI)** is a development practice in which code changes are integrated frequently and automatically checked.

A CI workflow can run when:

- a developer pushes a commit;
- a pull request is opened or updated;
- a workflow is started manually;
- a scheduled event occurs.

A simple Python CI process might:

1. check out the repository;
2. set up a supported Python version;
3. install dependencies;
4. run automated tests;
5. report success or failure.

An extended workflow can also build a container image.

```text
Developer changes code
          |
          v
Push commit or open pull request
          |
          v
CI workflow starts
          |
          v
Install project dependencies
          |
          v
Run automated tests
          |
          +---- failure ----> Investigate and fix
          |
          v
Build container image
          |
          v
Report workflow result
```

### 23.1 Basic Example — Manual Testing vs. CI

Manual process:

```text
Developer writes code
      |
      v
Developer remembers to run tests
      |
      v
Developer reads the output
```

Automated process:

```text
Developer pushes code
      |
      v
GitHub Actions runs tests
      |
      v
The result is visible in the repository
```

CI does not remove the need for developers to test locally. It adds a repeatable check that runs in a separate environment.

### 23.2 Intermediate Example — CI vs. Continuous Delivery and Deployment

| Practice | Main idea |
|---|---|
| Continuous Integration | Automatically integrate and test code changes |
| Continuous Delivery | Keep changes in a state where they can be released through a controlled process |
| Continuous Deployment | Automatically release qualifying changes to production |

Week 14 introduces CI. We are not building a complete production deployment pipeline.

### 23.3 Advanced Example — Why CI Is Valuable for AI Applications

A change to an AI application can break more than model code.

For example:

- a request schema may no longer match the API;
- a dependency upgrade may break artifact loading;
- a feature column may be renamed;
- an import may fail on a clean environment;
- a test may reveal a regression in the prediction endpoint;
- a Dockerfile may no longer build.

CI can detect defined software failures before a change is merged.

It cannot prove that a model is scientifically valid or suitable for a real-world decision. Model evaluation and responsible deployment remain separate responsibilities.

---

## 24. GitHub Actions: The Main Concepts

GitHub Actions is an automation platform integrated with GitHub repositories.

A workflow is defined in a YAML file stored under:

```text
.github/workflows/
```

A workflow contains one or more jobs. Jobs run on runners and contain steps.

| Term | Meaning |
|---|---|
| Workflow | The complete automated process described in a YAML file |
| Event / trigger | The repository event that starts the workflow |
| Runner | The machine that executes a job |
| Job | A group of steps that run on a runner |
| Step | One action or shell command within a job |
| Action | A reusable unit of workflow functionality |
| Artifact | A file or package saved from a workflow run for later use |
| Cache | Stored data that can speed up later workflow runs |

### 24.1 Basic Example — A Workflow Trigger

```yaml
name: Python CI

on:
  push:
  pull_request:
```

This workflow is configured to run when a push or pull-request event occurs.

### 24.2 Intermediate Example — A Job and Its Steps

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Show Python version
        run: python --version

      - name: Show current directory
        run: pwd
```

The job runs on a GitHub-hosted Ubuntu runner.

Each `run` step executes a shell command on that runner.

### 24.3 Advanced Example — Use a Reusable Action

```yaml
- name: Check out repository
  uses: actions/checkout@v6
```

This step uses a published action to check out the repository's source code.

Compare:

```yaml
uses: actions/checkout@v6
```

with:

```yaml
run: python -m pytest
```

- `uses` invokes a reusable action.
- `run` executes a shell command.

GitHub Actions workflow syntax is documented by GitHub. The action versions shown here are examples based on the current official action documentation; keep action versions reviewed and updated.

---

## 25. Create a Basic Python CI Workflow

We will create a workflow that installs the Week 13 API project's development dependencies and runs its tests.

Create this file:

```text
.github/
└── workflows/
    └── ci.yml
```

The repository should contain:

```text
requirements.txt
requirements-dev.txt
app/
tests/
data/
train_model.py
```

The `requirements-dev.txt` file includes runtime dependencies and test dependencies:

```text
-r requirements.txt
pytest>=8.0
httpx>=0.27
```

### 25.1 Basic Example — Set Up a Workflow

```yaml
name: AI-216 Python CI

on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Check out source code
        uses: actions/checkout@v6

      - name: Show runner Python version
        run: python --version
```

This workflow:

- has a descriptive name;
- runs on pushes to `main`;
- runs for pull requests targeting `main`;
- can also be started manually;
- requests read-only repository contents permission;
- checks out the repository;
- prints the Python version available on the runner.

### 25.2 Intermediate Example — Install a Specific Python Version

Use `actions/setup-python` to select a Python version:

```yaml
- name: Set up Python
  uses: actions/setup-python@v7
  with:
    python-version: "3.13"
    cache: "pip"
    cache-dependency-path: requirements-dev.txt
```

The selected Python version is added to the job's `PATH`.

The `cache` setting can reuse downloaded package data to speed up later runs. A cache is an optimization; it is not a substitute for declaring project dependencies.

### 25.3 Advanced Example — Install Dependencies and Run Tests

```yaml
name: AI-216 Python CI

on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  test:
    name: Run Python tests
    runs-on: ubuntu-latest

    steps:
      - name: Check out source code
        uses: actions/checkout@v6

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: "pip"
          cache-dependency-path: requirements-dev.txt

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -r requirements-dev.txt

      - name: Run automated tests
        run: python -m pytest -v
```

### Understand the workflow

**Trigger**

```yaml
on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]
```

The workflow runs for the specified repository events.

**Permissions**

```yaml
permissions:
  contents: read
```

The workflow requests only read access to repository contents. A workflow should not receive write permissions unless it needs them.

**Runner**

```yaml
runs-on: ubuntu-latest
```

GitHub provides a hosted Ubuntu runner for the job.

**Checkout**

```yaml
uses: actions/checkout@v6
```

The runner needs the repository files before it can install dependencies or run tests.

**Python setup**

```yaml
uses: actions/setup-python@v7
```

This selects the Python version for the job.

**Dependency installation**

```yaml
python -m pip install -r requirements-dev.txt
```

This installs the packages declared by the project.

**Test execution**

```yaml
python -m pytest -v
```

A non-zero test result causes the step and normally the job to fail.

---

## 26. Extend CI to Build the Docker Image

Testing the Python project is valuable, but we also want to know whether the Docker image can be built.

The Week 13 teaching Dockerfile copies the model artifact into the image:

```dockerfile
COPY artifacts/ ./artifacts/
```

The model artifact is generated by `train_model.py` and is not committed to Git in the starter project.

Therefore, the CI job that builds the image must generate the artifact before calling `docker build`.

We can create two jobs:

```text
test
  |
  | succeeds
  v
container-build
```

The second job depends on the first.

### 26.1 Basic Example — Add a Build Job

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Run tests
        run: python -m pytest -v

  container-build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Build image
        run: docker build -t equipment-api:ci .
```

This demonstrates the dependency between jobs, but it omits checkout and artifact preparation. It is a structural example, not a complete workflow.

### 26.2 Intermediate Example — Generate the Model Artifact Before Building

```yaml
- name: Install runtime dependencies
  run: python -m pip install -r requirements.txt

- name: Generate teaching model artifact
  run: python train_model.py

- name: Build Docker image
  run: docker build -t equipment-api:ci .
```

The runner generates the artifact in the expected `artifacts/` directory. The Docker build can then copy it into the image.

### 26.3 Advanced Example — A Complete Introductory CI Workflow

Save this as `.github/workflows/ci.yml`:

```yaml
name: AI-216 API CI

on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  test:
    name: Run Python tests
    runs-on: ubuntu-latest

    steps:
      - name: Check out source code
        uses: actions/checkout@v6

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: "pip"
          cache-dependency-path: requirements-dev.txt

      - name: Install test dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -r requirements-dev.txt

      - name: Run tests
        run: python -m pytest -v

  container-build:
    name: Build Docker image
    needs: test
    runs-on: ubuntu-latest

    steps:
      - name: Check out source code
        uses: actions/checkout@v6

      - name: Set up Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.13"

      - name: Install runtime dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -r requirements.txt

      - name: Generate model artifact
        run: python train_model.py

      - name: Build container image
        run: docker build --pull -t equipment-api:${{ github.sha }} .
```

### What does `needs: test` do?

```yaml
container-build:
  needs: test
```

The container-build job waits for the `test` job to complete successfully.

If the test job fails, the dependent job is skipped by default.

### Why do we check out the repository in both jobs?

Each job normally runs on its own fresh runner environment.

Files created in one job do not automatically appear in another job. The second job checks out the repository again and creates its own model artifact.

For a larger workflow, artifacts can be uploaded and downloaded between jobs. We keep this example simple by generating the teaching artifact in the build job.

### What does this workflow publish?

It builds a local image on the GitHub-hosted runner.

It does **not** log in to a registry or publish the image. Publishing is a separate operation that requires deliberate registry configuration and credentials. That is beyond the scope of this introductory CI example.

---

## 27. Understand CI Results and Failures

A CI workflow provides evidence about the checks that were actually executed.

A green workflow means the configured jobs completed successfully. A red workflow means at least one required step or job failed.

### 27.1 Basic Example — A Passing Test

```python
def add(a, b):
    return a + b


def test_add():
    assert add(2, 3) == 5
```

If the test passes locally and in CI, we have evidence that this specific behavior works in both environments.

### 27.2 Intermediate Example — A Failing Test

```python
def calculate_average(values):
    return sum(values) / len(values)


def test_empty_list():
    assert calculate_average([]) is None
```

The function raises `ZeroDivisionError` for an empty list. The test fails.

The failure is useful: it reveals a behavior that the implementation does not currently support.

### 27.3 Advanced Example — Diagnose a CI Failure Systematically

When a workflow fails:

1. Open the repository's **Actions** tab.
2. Select the failed workflow run.
3. Select the failed job.
4. Expand the failed step.
5. Read the first meaningful error and the traceback.
6. Reproduce the failure locally when possible.
7. Fix the source, dependency, configuration, or workflow.
8. Commit and push the correction.
9. Confirm that the new workflow run succeeds.

Do not assume that every red workflow indicates a source-code bug. The cause may be:

- a missing dependency;
- a Python-version mismatch;
- a test-data path problem;
- an incorrect environment variable;
- a Docker build-context problem;
- a missing generated model artifact;
- a failing test;
- a temporary external-service failure.

---

## 28. What CI Does—and Does Not—Prove for an AI Application

A CI workflow checks the conditions encoded in the workflow and the tests.

It may prove that:

- Python dependencies can be installed;
- imports work in the selected environment;
- selected unit tests pass;
- API tests pass;
- the Docker image can be built;
- expected files are available during the build.

It does not automatically prove that:

- the training data is representative;
- the model generalizes to new data;
- evaluation metrics meet an operational requirement;
- the model is fair across relevant groups;
- the model is calibrated;
- the model is robust to distribution shift;
- the API is secure under every attack;
- the application is ready for production.

### 28.1 Basic Example — Software Test

```python
def test_prediction_response_has_required_fields(client, valid_payload):
    response = client.post("/predict", json=valid_payload)

    assert response.status_code == 200

    body = response.json()
    assert "prediction" in body
    assert "label" in body
    assert "model_version" in body
```

This test checks the response contract.

### 28.2 Intermediate Example — Model Evaluation

A model-quality check might calculate a metric on a held-out dataset:

```python
from sklearn.metrics import f1_score

predictions = model.predict(X_test)
score = f1_score(y_test, predictions)

assert score >= 0.60
```

The threshold in this example is illustrative. A real threshold must be justified by the task, class balance, error costs, and evaluation design.

A metric test should not be added merely to make the CI workflow look more advanced.

### 28.3 Advanced Example — Keep Software and Model Evidence Separate

```text
CI evidence
    |
    +-- imports and dependencies work
    +-- unit and API tests pass
    +-- image builds successfully

Model evaluation evidence
    |
    +-- data split is appropriate
    +-- metrics are suitable for the task
    +-- leakage has been considered
    +-- performance is examined across relevant cases

Operational evidence
    |
    +-- service behavior is monitored
    +-- access is controlled
    +-- failures can be handled
    +-- users understand limitations
```

These forms of evidence complement one another. None replaces the others.

---

# Part IV — Integrated AI Engineering Example

## 29. The Complete Week 14 Project Structure

The Week 13 equipment-inspection API can be organized as follows:

```text
equipment-inspection-api/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── main.py
│   ├── model_service.py
│   ├── schemas.py
│   └── training.py
│
├── artifacts/
│   ├── equipment_pipeline.joblib
│   └── model_metadata.json
│
├── data/
│   └── equipment_inspections.csv
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_model_service.py
│   ├── test_schemas.py
│   └── test_training.py
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── train_model.py
└── README.md
```

Some files are generated rather than committed. In particular, the `.joblib` model artifact and metadata may be created by the training process.

### 29.1 Basic Example — Train the Model

After completing the Week 13 training implementation:

```bash
python train_model.py
```

This creates the model artifact and metadata in the expected directory.

### 29.2 Intermediate Example — Test the Application

Install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the tests:

```bash
python -m pytest -v
```

The Week 13 starter tests are executable specifications. If the TODOs have not been implemented, the tests are expected to fail.

### 29.3 Advanced Example — Build and Run the Service

Build the image:

```bash
docker build -t equipment-api:week14 .
```

Run the container:

```bash
docker run --rm \
  --name equipment-api \
  -p 8000:8000 \
  equipment-api:week14
```

Check the service:

```bash
curl -i http://127.0.0.1:8000/health
```

Open the interactive documentation:

```text
http://127.0.0.1:8000/docs
```

Send a prediction request from another terminal:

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

The response should follow the Week 13 `PredictionResponse` contract.

The dataset and model are synthetic teaching materials. The returned prediction is not real maintenance evidence and must not be used to make actual safety or operational decisions.

---

## 30. Common Mistakes and How to Avoid Them

### Mistake 1 — Assuming an Image Is the Same as a Container

An image is the template. A container is an instance created from it.

### Mistake 2 — Forgetting the Build Context

```bash
docker build -t equipment-api .
```

The final `.` matters. It tells Docker which files are available to `COPY`.

### Mistake 3 — Copying the Entire Development Environment

Do not copy `.venv/`, `.git/`, caches, or local logs into the image.

Use `.dockerignore` and selective `COPY` instructions.

### Mistake 4 — Installing Dependencies After Copying Every Source File

Copy dependency manifests first and install packages before copying frequently changing application code. This can improve cache reuse.

### Mistake 5 — Using `EXPOSE` as if It Publishes a Port

`EXPOSE 8000` documents the port. Use `docker run -p 8000:8000` to publish it to the host.

### Mistake 6 — Binding the API to `127.0.0.1` Inside the Container

A service intended to be reached through container networking normally needs to listen on `0.0.0.0` inside the container.

### Mistake 7 — Forgetting the Model Artifact

The Week 13 API loads the model during application startup. If the artifact or metadata is missing, the service cannot become ready.

Generate the files before building the teaching image, or use a deliberately designed runtime artifact-mounting strategy.

### Mistake 8 — Assuming Containerization Guarantees Full Reproducibility

A container does not automatically fix:

- mutable dependency specifications;
- changing datasets;
- untracked model artifacts;
- random behavior;
- external API changes;
- architecture differences;
- hardware-specific behavior.

### Mistake 9 — Running as Root Without a Reason

Use a dedicated non-root user when possible. Check that the user can read required files and write only where necessary.

### Mistake 10 — Storing Important Data Only in a Container

A container's writable layer is temporary. Use volumes, bind mounts, or external storage for data that must persist.

### Mistake 11 — Putting Secrets in a Dockerfile

A secret included in an image may remain available in image layers or build metadata. Use secure secret-management mechanisms instead.

### Mistake 12 — Assuming CI Runs on the Developer's Computer

A GitHub-hosted runner is a separate environment. The workflow must check out source code and install the dependencies it needs.

### Mistake 13 — Assuming One Job Can See Another Job's Files

Jobs normally run on separate runners. Use artifacts or regenerate files when information must move between jobs.

### Mistake 14 — Treating a Green Workflow as Proof of Model Quality

CI only checks what the workflow and tests are designed to check. Model evaluation and responsible-use analysis remain necessary.

### Mistake 15 — Ignoring Failed Workflow Logs

A failed CI run is useful feedback. Read the first meaningful error, identify the failing step, and investigate the actual cause.

---

## 31. Thinking Like an AI Engineer

Before containerizing an AI application, ask:

### Environment

- Which Python version does the project require?
- Which dependencies are needed at runtime?
- Which dependencies are only needed for testing?
- Are the dependency versions recorded?
- Is the model artifact compatible with the serving environment?

### Docker

- What is the correct base image?
- Which files must be copied into the image?
- Which files should be excluded from the build context?
- Does the application listen on the correct interface?
- Which container port must be published?
- Does the application need persistent storage?
- Can the application run as a non-root user?
- Are secrets kept out of the image?

### CI

- Which changes should trigger the workflow?
- Which Python version should the runner use?
- Which dependencies must be installed?
- Which tests should run?
- Should the image be built only after tests pass?
- Does each job have the files it needs?
- Are workflow permissions limited to what is required?

### AI-specific questions

- Which model artifact is included in the image?
- Is its version recorded?
- Is the artifact from a trusted source?
- Are the training and serving environments compatible?
- Are data and model limitations documented?
- Does the workflow test software behavior separately from model quality?

The goal is not to use Docker or GitHub Actions for their own sake.

The goal is to make the application easier to understand, reproduce, test, and maintain.

---

## 32. Responsible and Secure Containerized AI Engineering

Containerization does not remove responsibility for the application.

Keep these principles in mind:

1. **Protect secrets.** Do not commit API keys, passwords, or private tokens.
2. **Use trusted artifacts.** Do not load untrusted pickle-based model files.
3. **Minimize privileges.** Run the application as a non-root user when possible.
4. **Minimize the image.** Include only the packages and files needed at runtime.
5. **Update dependencies.** Review security and compatibility updates rather than leaving base images and packages unchanged indefinitely.
6. **Limit workflow permissions.** A CI job that only tests code usually needs read access, not repository write access.
7. **Review workflow actions.** Actions execute code in the CI environment. Use trusted actions and keep their versions updated.
8. **Avoid exposing internal errors.** Keep detailed technical traces in logs and return safe API messages.
9. **Document model limitations.** A successful container build says nothing about whether the model is appropriate for a real decision.
10. **Treat synthetic teaching data honestly.** The equipment-inspection data used in this course is synthetic and must not be represented as real operational evidence.

### Using AI coding assistants responsibly

AI assistants can help explain Dockerfiles and workflow YAML, but generated infrastructure configuration must be reviewed.

Useful prompts include:

- "Explain what each instruction in this Dockerfile does."
- "Which files should be excluded from this Docker build context, and why?"
- "Review this Dockerfile for unnecessary root privileges."
- "Explain why this container cannot reach my FastAPI service."
- "Walk me through this GitHub Actions failure without rewriting the whole workflow."
- "Check whether this CI workflow installs all dependencies required by the tests."
- "Does this workflow publish an image, or only build it?"
- "What does this green CI result actually prove, and what does it not prove?"

Do not copy a generated Dockerfile or workflow without understanding the commands, permissions, image contents, and secrets handling.

---

## 33. A Practical Week 14 Engineering Checklist

### Project and dependencies

- [ ] The project has a clear directory structure.
- [ ] Runtime dependencies are declared.
- [ ] Development and test dependencies are identified.
- [ ] The Python version is documented.
- [ ] Dependency compatibility is considered for the model artifact.

### Docker

- [ ] A Dockerfile exists in the intended build context.
- [ ] The base image is selected deliberately.
- [ ] The working directory is explicit.
- [ ] Dependencies are installed from a declared file.
- [ ] Only required application files are copied.
- [ ] `.dockerignore` excludes local environments and secrets.
- [ ] Model artifact and metadata are available to the service.
- [ ] The container runs as a non-root user where practical.
- [ ] The application listens on the correct interface.
- [ ] The required port is published when host access is needed.
- [ ] Persistent data is not stored only in the container writable layer.

### CI

- [ ] The workflow is stored under `.github/workflows/`.
- [ ] The trigger events are intentional.
- [ ] The runner uses the intended Python version.
- [ ] The workflow checks out the repository.
- [ ] Required dependencies are installed.
- [ ] Automated tests run.
- [ ] The image build runs after tests pass.
- [ ] Generated files are created before the build if the Dockerfile needs them.
- [ ] Workflow permissions are limited.
- [ ] Failed steps can be investigated from their logs.

### AI application

- [ ] The model artifact is trusted.
- [ ] The model version and feature schema are recorded.
- [ ] The serving environment is compatible with the artifact.
- [ ] Software tests and model evaluation are treated as separate evidence.
- [ ] The limitations of the model and data are documented.

---

## 34. Key Terminology

| Term | Meaning |
|---|---|
| Environment | The runtime conditions in which software executes |
| Reproducibility | Ability to repeat a defined process under documented conditions |
| Container | An isolated application process with its own filesystem and runtime view |
| Image | An immutable, layered package used to create containers |
| Dockerfile | Text file containing image-build instructions |
| Build context | Files made available to a Docker image build |
| Docker daemon | Service that manages Docker objects and operations |
| Registry | Service that stores and distributes container images |
| Tag | Human-readable label attached to an image reference |
| Layer | A filesystem change represented as part of an image |
| Volume | Docker-managed persistent storage |
| Bind mount | A host path made available inside a container |
| Port mapping | Mapping a host port to a container port |
| `.dockerignore` | File that excludes patterns from the build context |
| CI | Automated integration and checking of code changes |
| Workflow | YAML-defined automation process in GitHub Actions |
| Runner | Machine that executes a workflow job |
| Job | A group of workflow steps |
| Step | An action or command executed in a job |
| Action | Reusable unit of GitHub Actions functionality |
| Artifact | File or package retained from a workflow run |
| Cache | Stored data used to speed up later workflow runs |

---

## 35. Self-Check Questions

Before moving to the lab, make sure you can answer the following questions.

### Environment and reproducibility

1. Why can the same Python project behave differently on two machines?
2. What information should be recorded about a model artifact's environment?
3. What is the difference between a dependency list and a fully resolved lock file?
4. Why does reproducibility not automatically prove model quality?
5. Why should training and serving environments be compatible?

### Containers and Docker

6. What is a container?
7. How is a container different from a virtual machine?
8. What is a container image?
9. What is the difference between an image and a running container?
10. What role does the Docker daemon play?
11. What is a registry?
12. What does the `FROM` instruction do?
13. What is the difference between `RUN` and `CMD`?
14. What does `WORKDIR` configure?
15. What does `COPY` do?
16. What is the Docker build context?
17. Why is `.dockerignore` useful?
18. What is the difference between `EXPOSE` and `-p`?
19. Why should a web application listen on `0.0.0.0` inside a container when external container access is required?
20. Why should important data not be stored only in a container's writable layer?
21. Why is running as a non-root user a useful practice?
22. How can Docker layer caching reduce build time?
23. Why does a container not guarantee bit-for-bit reproducibility?

### Continuous Integration

24. What problem does Continuous Integration address?
25. What is the difference between CI and Continuous Deployment?
26. What is a GitHub Actions workflow?
27. What is a runner?
28. What is the difference between a workflow step using `uses` and one using `run`?
29. Why should a CI workflow check out the repository?
30. Why does `needs: test` matter in the container-build job?
31. Why must the model artifact be generated before building the Week 13 teaching image?
32. Why should workflow permissions be limited?
33. What does a green CI result prove?
34. What does a green CI result not prove about an AI model?

---

## 36. Official Documentation and Further Learning

Use official documentation as the primary reference when learning tool behavior.

### Docker

- [Docker — What is a container?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)
- [Docker — Write your first Dockerfile](https://docs.docker.com/learn/content/write-your-first-dockerfile/)
- [Docker — Dockerfile overview](https://docs.docker.com/build/concepts/dockerfile/)
- [Docker — Build context](https://docs.docker.com/build/concepts/context/)
- [Docker — Building best practices](https://docs.docker.com/build/building/best-practices/)
- [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage)

### GitHub Actions

- [GitHub Actions — Quickstart](https://docs.github.com/en/actions/get-started/quickstart)
- [GitHub Actions — Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [GitHub Actions — Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [actions/checkout](https://github.com/actions/checkout)
- [actions/setup-python](https://github.com/actions/setup-python)

### Python and FastAPI

- [Python — Virtual Environments](https://docs.python.org/3/library/venv.html)
- [Python Packaging User Guide](https://packaging.python.org/)
- [FastAPI — Deployment Concepts](https://fastapi.tiangolo.com/deployment/concepts/)

---

## 37. Looking Ahead — Week 15

In Week 15, we will move from serving a traditional machine-learning model to building applications that interact with foundation-model APIs.

We will study:

- foundation-model APIs;
- prompt structure;
- system and user messages;
- structured outputs;
- API keys and environment variables;
- reliability;
- latency;
- cost awareness;
- error handling;
- responsible use of LLM APIs.

The engineering practices from this week remain relevant.

An LLM application still needs:

- a declared Python environment;
- secure configuration;
- reliable API integration;
- error handling;
- tests;
- reproducible execution;
- automated checks.

Week 14 teaches us how to package and verify an AI service. Week 15 will apply those engineering habits to a new type of AI application.

---

## Week 14 Key Message

> **A reliable AI application is not only code that runs. It is code with a defined environment, a repeatable way to package it, and automated checks that help us detect problems early.**

Containers help us package the application environment. Continuous Integration helps us check important behavior whenever the code changes. Together, they move our work closer to disciplined AI engineering.
