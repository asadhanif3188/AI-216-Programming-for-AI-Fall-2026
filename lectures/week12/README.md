# AI-216: Programming for Artificial Intelligence

## Week 12 Lecture Handout — AI Software Engineering

**Semester:** Fall 2026  
**Week:** 12  
**Theme:** Turning experimental AI code into maintainable, reproducible Python software

---

## 1. Why Week 12 Matters

In Week 10, we built machine-learning workflows with scikit-learn. In Week 11, we studied how to evaluate those workflows carefully: choosing meaningful metrics, avoiding data leakage, using cross-validation, and comparing models fairly.

There is still an important gap between a notebook experiment and a dependable AI application.

A notebook is excellent for exploration. It lets us inspect data, visualize patterns, test an idea, and communicate findings. But as an AI project grows, notebook cells alone become difficult to maintain. Code may be duplicated, package versions may differ between machines, configuration may be hidden inside cells, and a change in one part of the workflow may silently break another part.

**AI software engineering is the discipline of organizing, configuring, testing, and maintaining the code around an AI system.**

A model is only one component. A useful AI project also needs:

- a clear and understandable project structure;
- an isolated Python environment;
- explicit dependency information;
- configuration that can change without editing source code;
- safe handling of secrets and environment-specific values;
- logs that help developers understand what happened;
- type hints that communicate expected data and interfaces;
- automated tests that catch regressions;
- instructions that allow another developer to reproduce the project.

This week's progression is:

```text
Week 10: Build a machine-learning workflow
                    |
                    v
Week 11: Evaluate the workflow responsibly
                    |
                    v
Week 12: Organize it as maintainable Python software
                    |
                    v
Week 13: Expose model inference through an API
                    |
                    v
Week 14: Package the application in a reproducible container
```

The goal is not to turn every small experiment into a large software product. The goal is to recognize when an experiment is becoming a project and introduce enough structure to make that project understandable, testable, and reproducible.

### A notebook is not the enemy

Notebooks remain useful for:

- exploratory data analysis;
- visual experiments;
- trying alternative features;
- communicating a research result;
- recording a sequence of investigative steps.

The problem is not using notebooks. The problem is allowing important application logic, configuration, dependencies, and model behavior to exist only in an undocumented notebook.

A healthy workflow often looks like this:

1. Explore and understand the data in a notebook.
2. Identify the reusable logic.
3. Move stable logic into Python modules.
4. Define dependencies and configuration explicitly.
5. Add tests for important behavior.
6. Keep the notebook as an exploration or demonstration tool when it remains useful.

---

## 2. Week 12 Learning Outcomes

By the end of this lecture, you should be able to:

1. Explain why a notebook experiment may need to become a structured Python project.
2. Identify the responsibilities of common project files and directories.
3. Organize reusable code into modules and packages.
4. Create, activate, inspect, and recreate a Python virtual environment.
5. Explain the difference between a virtual environment, a dependency declaration, and a reproducible installation.
6. Describe the role of `pyproject.toml` and requirements files.
7. Separate application configuration from source code.
8. Read configuration from environment variables and validate it.
9. Explain why credentials and secrets must not be committed to Git.
10. Use Python's `logging` module instead of relying entirely on `print()`.
11. Read and write basic type hints for functions and data structures.
12. Explain what type hints do—and what they do not do—at runtime.
13. Write automated tests with `pytest`.
14. Use assertions, parametrization, fixtures, and exception checks in tests.
15. Identify common engineering mistakes that make AI projects difficult to reproduce or maintain.

### Tools and concepts used

The examples use:

- Python's standard library: `venv`, `pathlib`, `os`, `logging`, `dataclasses`, and `typing`;
- `pip` for package installation;
- `pyproject.toml` for project metadata and dependency declarations;
- `pytest` for automated testing;
- familiar AI libraries such as Pandas and scikit-learn where a project example needs them.

You do not need to use every tool in every project. Choose tools based on the project's actual requirements.

---

## 3. From Notebook Cells to a Python Project

Consider a notebook that contains all of the following:

- code to read a CSV file;
- missing-value handling;
- feature preparation;
- model training;
- evaluation metrics;
- model serialization;
- prediction code for new records;
- file paths and random seeds written directly into cells.

This may work during an experiment. However, several questions arise when another person needs to use it:

- Which cells must be run first?
- Can the training logic be reused without running the EDA cells?
- Where are the package requirements documented?
- How does another machine know where to find the data?
- How can we test the feature preparation without manually running the notebook?
- What happens if a prediction input is missing a required column?
- How can we distinguish an expected warning from an application failure?

A structured project gives these responsibilities explicit places.

### 3.1 Basic Example — A Single Python Script

A small experiment can begin as a script:

```python
import pandas as pd
from sklearn.linear_model import LogisticRegression

data = pd.read_csv("data/equipment_inspections.csv")

feature_columns = [
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
]

X = data[feature_columns]
y = data["needs_inspection"]

model = LogisticRegression(max_iter=1000)
model.fit(X, y)

print("Training score:", model.score(X, y))
```

This example is intentionally small. It demonstrates a sequence of operations, but it has limitations:

- the file path is fixed;
- the same script reads data, trains the model, and reports a score;
- the training score is not a substitute for the validation procedure from Week 11;
- there is no reusable function or input validation;
- there is no test;
- the package requirements are not documented.

A script is a reasonable starting point. It becomes harder to maintain when unrelated responsibilities accumulate.

### 3.2 Intermediate Example — Separate Responsibilities into Modules

A first improvement is to move related functions into separate files.

```text
equipment_project/
│
├── data/
│   └── equipment_inspections.csv
│
├── equipment_project/
│   ├── __init__.py
│   ├── data.py
│   ├── features.py
│   ├── model.py
│   └── evaluation.py
│
├── train.py
└── README.md
```

Possible responsibilities:

| File | Responsibility |
|---|---|
| `data.py` | Read input data and perform basic data checks |
| `features.py` | Define reusable feature preparation |
| `model.py` | Build or configure the estimator pipeline |
| `evaluation.py` | Calculate and report evaluation metrics |
| `train.py` | Coordinate the training workflow |
| `README.md` | Explain setup, execution, and project purpose |

The important idea is not the exact file names. It is that each module has a clear responsibility.

### 3.3 Advanced Example — A More Complete AI Project Layout

For a project that will be installed, tested, and reused, a `src` layout is a useful option:

```text
equipment-inspector/
│
├── pyproject.toml
├── README.md
├── .gitignore
├── .env.example
│
├── data/
│   └── README.md
│
├── artifacts/
│   └── .gitkeep
│
├── src/
│   └── equipment_inspector/
│       ├── __init__.py
│       ├── config.py
│       ├── features.py
│       ├── model.py
│       ├── train.py
│       └── logging_config.py
│
└── tests/
    ├── test_config.py
    ├── test_features.py
    └── test_model.py
```

What belongs where?

- `pyproject.toml` describes the project, its build system, dependencies, and selected tool configuration.
- `README.md` explains the purpose, setup, and normal execution of the project.
- `.gitignore` prevents generated or private files from being committed.
- `.env.example` documents the names of expected environment variables without containing real secrets.
- `data/` contains data or instructions about obtaining it. Large, private, or restricted datasets may need a separate storage solution.
- `artifacts/` can hold generated model files during local development. Model artifacts should be versioned or stored deliberately rather than committed automatically.
- `src/equipment_inspector/` contains the importable Python package.
- `tests/` contains automated tests.

The `src` layout separates importable application code from the repository's top-level files. It also helps expose packaging and import mistakes that can be hidden when code is imported directly from the repository root.

**Do not treat this tree as a mandatory template for every assignment.** A small script may need only a few files. Add structure when it makes responsibilities clearer.

---

## 4. Modules, Packages, and the Entry Point

A *module* is a Python file that can be imported. A *package* is a way to organize related modules under a common import namespace.

For example:

```python
from equipment_inspector.features import validate_features
```

This import says:

- `equipment_inspector` is the package;
- `features` is a module inside the package;
- `validate_features` is an object defined by that module.

### 4.1 Basic Example — Put Reusable Logic in a Function

Suppose we need to check whether a temperature reading is within a valid range.

```python
def validate_temperature(value: float) -> float:
    if value < -40 or value > 180:
        raise ValueError("Temperature is outside the accepted range.")

    return value


temperature = validate_temperature(72.5)
print(temperature)
```

The validation rule is now reusable. It can be called by a script, a test, or a future API endpoint.

### 4.2 Intermediate Example — Import a Function from Another Module

`features.py`:

```python
def validate_temperature(value: float) -> float:
    if value < -40 or value > 180:
        raise ValueError("Temperature is outside the accepted range.")

    return value
```

`main.py`:

```python
from features import validate_temperature


def main() -> None:
    temperature = validate_temperature(72.5)
    print(f"Validated temperature: {temperature}")


if __name__ == "__main__":
    main()
```

The `if __name__ == "__main__":` guard matters.

- When `main.py` is executed directly, Python sets `__name__` to `"__main__"` and calls `main()`.
- When another module imports `main.py`, the guarded code does not run automatically.

Without this separation, importing a module can unexpectedly start training, read files, or execute other application actions.

### 4.3 Advanced Example — Import from a Package

Suppose the code is organized as:

```text
src/
└── equipment_inspector/
    ├── __init__.py
    ├── features.py
    └── train.py
```

`features.py`:

```python
def validate_temperature(value: float) -> float:
    if value < -40 or value > 180:
        raise ValueError("Temperature is outside the accepted range.")

    return value
```

`train.py`:

```python
from equipment_inspector.features import validate_temperature


def main() -> None:
    value = validate_temperature(72.5)
    print(f"Ready to train with temperature: {value}")


if __name__ == "__main__":
    main()
```

The package can be installed into the active environment in editable mode. We will configure that installation later in this lecture.

**Engineering principle:** importing a module should normally define reusable objects, not unexpectedly start a long-running workflow.

### Common module and package mistakes

- Naming a file after a standard library module, such as `logging.py`, `typing.py`, or `random.py`, can shadow the real module.
- Running a package file from an unexpected working directory can cause import errors.
- Duplicating the same function in multiple notebooks makes future changes inconsistent.
- Putting all logic in `__init__.py` makes package behavior harder to understand.
- Creating many tiny modules without clear responsibilities can make a small project harder, not easier, to navigate.

---

## 5. Virtual Environments: Isolate Each Project

Python packages are installed into an environment associated with a Python interpreter. If several projects share one global environment, their dependencies can conflict.

Imagine:

- Project A requires an older version of a library.
- Project B requires a newer version of the same library.
- A global package upgrade for Project B breaks Project A.

A **virtual environment** gives a project an isolated location for its Python packages and executable scripts.

A virtual environment does not contain a separate operating system or a completely independent Python installation. It is created using an existing Python interpreter and isolates the project's installed packages from the base environment by default.

### 5.1 Basic Example — Create a Virtual Environment

Open a terminal in the project directory:

```bash
python -m venv .venv
```

This creates a virtual environment in a directory named `.venv`.

The name `.venv` is a convention, not a special Python keyword.

### 5.2 Activate the Environment

The activation command depends on the shell.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```bat
.venv\Scripts\activate.bat
```

**Linux or macOS using bash/zsh:**

```bash
source .venv/bin/activate
```

When activation succeeds, the terminal prompt often displays the environment name.

To leave the environment:

```bash
deactivate
```

Activation changes the shell's command path so that `python` and installed scripts normally resolve to the environment. Activation is convenient, but it is not technically required if you invoke the environment's interpreter directly.

### 5.3 Intermediate Example — Install and Inspect a Package

After activation:

```bash
python -m pip install pandas
```

Then inspect the installed package:

```bash
python -m pip show pandas
```

Check which Python interpreter is running:

```bash
python -c "import sys; print(sys.executable)"
```

You can also inspect whether the running interpreter is inside a virtual environment:

```python
import sys

print("Python executable:", sys.executable)
print("Environment prefix:", sys.prefix)
print("Base prefix:", sys.base_prefix)
print("Running in a venv:", sys.prefix != sys.base_prefix)
```

The exact path differs by operating system and project location.

### 5.4 Advanced Example — Two Projects, Two Environments

Imagine two projects:

```text
projects/
├── image-classifier/
│   └── .venv/
│
└── document-search/
    └── .venv/
```

Each project can install its own compatible dependency set.

```bash
# Inside image-classifier/
python -m venv .venv
```

```bash
# Inside document-search/
python -m venv .venv
```

The two projects can use different compatible package versions without deliberately sharing one project's installed packages with the other.

This isolation is especially useful when AI projects use libraries with complex dependency trees.

### 5.5 Important Virtual-Environment Rules

1. Create one environment per project or clearly defined development context.
2. Install packages using the Python interpreter associated with that environment.
3. Use `python -m pip` rather than relying on an ambiguous `pip` executable.
4. Do not commit `.venv/` to Git.
5. Do not copy a virtual environment from one machine to another as a deployment strategy.
6. Keep enough dependency information to recreate the environment.
7. If an environment becomes inconsistent, it is often safer to recreate it than to keep applying unexplained package changes.

A virtual environment is disposable. Your source code and dependency declarations are the durable project assets.

### Common virtual-environment mistakes

| Mistake | Why it causes trouble |
|---|---|
| Installing packages before activating the intended environment | Packages may be installed into a different interpreter |
| Committing `.venv/` | The environment is machine-specific and unnecessarily large |
| Copying `.venv/` to another computer | Executable paths and interpreter details may not be portable |
| Assuming activation is the only way to use a venv | The environment's interpreter can be invoked directly |
| Using `pip` without checking which interpreter it belongs to | The package may be installed in the wrong environment |

---

## 6. Dependency Management: Record What the Project Needs

A dependency is a library or package that your project relies on.

For example, an AI project might use:

- `pandas` for tabular data;
- `scikit-learn` for model workflows;
- `joblib` for saving and loading Python objects;
- `pytest` for automated tests.

There are two important categories:

- **Runtime dependencies:** packages needed when the application runs.
- **Development dependencies:** packages used for testing, formatting, linting, or other development tasks.

A project should make its dependency requirements explicit. A new developer should not need to guess which packages must be installed.

### 6.1 Basic Example — Install a Package

```bash
python -m pip install pandas
```

This installs Pandas into the environment associated with the selected Python interpreter.

However, the command alone does not document the dependency for another developer. The project needs a maintained dependency declaration.

### 6.2 Intermediate Example — A Requirements File

A simple project can use `requirements.txt`:

```text
pandas>=2.1
scikit-learn>=1.4
joblib>=1.3
```

Install the listed requirements with:

```bash
python -m pip install -r requirements.txt
```

The version expressions above are examples of minimum compatible versions, not a guarantee that every future release will work with the project. A real project should test and maintain its supported version range.

A requirements file can serve different purposes. For example:

- a short, human-maintained list of direct dependencies;
- a fully pinned list representing a tested environment;
- a deployment-specific installation list.

Do not assume every file named `requirements.txt` has the same purpose. Explain its role in the README.

### 6.3 What Does `pip freeze` Do?

The following command prints installed distributions and their versions:

```bash
python -m pip freeze
```

You can save that snapshot:

```bash
python -m pip freeze > requirements-snapshot.txt
```

And install from it later:

```bash
python -m pip install -r requirements-snapshot.txt
```

This can help reproduce a particular environment. However, it may include packages installed for unrelated experiments. It is not automatically a good replacement for a carefully maintained list of the project's direct dependencies.

**Distinction:**

- A dependency declaration explains what the project needs.
- A pinned environment snapshot records a specific set of installed versions.
- A lock file, when supported by the chosen tooling, records a resolved dependency set for repeatable installation.

### 6.4 Advanced Example — Use `pyproject.toml`

Modern Python projects commonly use `pyproject.toml` for project metadata, build configuration, and tool settings.

Example:

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "equipment-inspector-ai"
version = "0.1.0"
description = "A teaching project for an equipment-inspection ML workflow"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "joblib>=1.3",
    "pandas>=2.1",
    "scikit-learn>=1.4",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
]

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra"
```

Understand the sections:

| Section | Purpose |
|---|---|
| `[build-system]` | Tells build tools which backend to use |
| `[project]` | Defines project metadata and runtime dependencies |
| `[project.optional-dependencies]` | Defines optional dependency groups, such as development tools |
| `[tool.setuptools.packages.find]` | Configures package discovery for this setuptools example |
| `[tool.pytest.ini_options]` | Configures selected pytest defaults |

The exact metadata and build backend depend on the project. This example uses setuptools and a `src` directory.

Install the project and its development extra from the repository root:

```bash
python -m pip install -e ".[dev]"
```

The `-e` option requests an editable installation. During development, changes to the installed package's source files can be used without reinstalling the project after every code edit.

The `[dev]` extra installs the optional development dependencies declared in `pyproject.toml`.

### 6.5 Direct and Transitive Dependencies

Suppose your project directly uses Pandas:

```text
Your project
    |
    +---- pandas
              |
              +---- numpy
              |
              +---- other dependencies
```

- Pandas is a **direct dependency** because your code imports and uses it.
- A package required by Pandas may be a **transitive dependency** of your project.

Normally, declare the packages your project directly uses. The package installer resolves the dependencies required by those packages.

There are situations where you may need to constrain a transitive dependency because of compatibility or a known issue. Such constraints should be deliberate and documented.

### 6.6 Dependency-Management Practices

- Avoid installing packages globally for individual projects.
- Do not add a dependency merely because it is popular.
- Remove unused dependencies.
- Record supported Python versions.
- Test dependency updates before adopting them.
- Prefer maintained packages from trusted sources.
- Avoid unreviewed packages with unclear ownership or suspicious installation behavior.
- Do not assume that the newest version of every dependency is compatible with your application.
- Keep the installation instructions synchronized with the actual project.

**AI engineering connection:** reproducibility depends on more than saving model weights. The Python version, package versions, preprocessing code, configuration, and input schema can all affect the behavior of an AI workflow.


---

## 7. Configuration and Environment Variables

A program often needs values that differ between machines or execution contexts:

- the location of a dataset;
- the path where a trained model is stored;
- a random seed;
- a logging level;
- an API base URL;
- a database connection string;
- an access token.

These values should not all be hard-coded into application logic.

**Configuration** describes how an application should behave in a particular environment. **Environment variables** are one common way to provide configuration to a process.

### 7.1 Basic Example — Read an Environment Variable

```python
import os

data_path = os.getenv(
    "DATA_PATH",
    "data/equipment_inspections.csv",
)

print("Data path:", data_path)
```

`os.getenv()` returns the environment variable as a string when it exists. If it does not exist, the example uses the supplied default.

For example, a shell can define a value before starting Python.

**PowerShell:**

```powershell
$env:DATA_PATH = "data/demo_inspections.csv"
python train.py
```

**Linux/macOS bash or zsh:**

```bash
export DATA_PATH="data/demo_inspections.csv"
python train.py
```

The application can now use a different input path without editing its source code.

### 7.2 Intermediate Example — Convert and Validate Configuration

Environment variables are strings. If a setting is meant to be an integer, convert it and handle invalid input.

```python
import os


raw_seed = os.getenv("RANDOM_STATE", "42")

try:
    random_state = int(raw_seed)
except ValueError as exc:
    raise ValueError(
        "RANDOM_STATE must be an integer."
    ) from exc

print("Random state:", random_state)
```

This is better than assuming a string can always be used as a number.

### 7.3 Advanced Example — Centralize Settings in a Dataclass

When a project has several configuration values, centralize their reading and validation.

`config.py`:

```python
import os
from dataclasses import dataclass
from pathlib import Path


ALLOWED_LOG_LEVELS = {
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
}


@dataclass(frozen=True)
class Settings:
    data_path: Path
    model_path: Path
    random_state: int
    log_level: str

    @classmethod
    def from_env(cls) -> "Settings":
        raw_seed = os.getenv("RANDOM_STATE", "42")

        try:
            random_state = int(raw_seed)
        except ValueError as exc:
            raise ValueError(
                "RANDOM_STATE must be an integer."
            ) from exc

        log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        if log_level not in ALLOWED_LOG_LEVELS:
            raise ValueError(
                f"Unsupported LOG_LEVEL: {log_level}"
            )

        return cls(
            data_path=Path(
                os.getenv(
                    "DATA_PATH",
                    "data/equipment_inspections.csv",
                )
            ),
            model_path=Path(
                os.getenv(
                    "MODEL_PATH",
                    "artifacts/equipment_model.joblib",
                )
            ),
            random_state=random_state,
            log_level=log_level,
        )
```

A caller can now obtain one validated settings object:

```python
from equipment_inspector.config import Settings

settings = Settings.from_env()

print(settings.data_path)
print(settings.model_path)
print(settings.random_state)
print(settings.log_level)
```

The `frozen=True` option prevents ordinary reassignment of dataclass fields after construction. It does not make every object referenced by a field deeply immutable.

### 7.4 Configuration Files and `.env`

Some projects use a `.env` file during local development. A `.env` file is not automatically loaded by Python's standard library. A project may use an optional package such as `python-dotenv`, or its development tooling may load environment variables before the process starts.

A safe example file can document expected variable names:

`.env.example`:

```text
DATA_PATH=data/equipment_inspections.csv
MODEL_PATH=artifacts/equipment_model.joblib
RANDOM_STATE=42
LOG_LEVEL=INFO
SERVICE_API_KEY=replace_with_a_local_secret
```

The example contains a placeholder, not a real key.

A corresponding `.gitignore` should include:

```gitignore
.venv/
__pycache__/
.pytest_cache/
.env
*.log
artifacts/*.joblib
```

The project may choose to version selected small artifacts, but generated model files should not be committed accidentally.

### 7.5 Configuration Is Not the Same as a Secret

Examples of ordinary configuration:

- `LOG_LEVEL=DEBUG`
- `RANDOM_STATE=42`
- `MODEL_PATH=artifacts/model.joblib`

Examples of secrets:

- API keys;
- passwords;
- private tokens;
- database credentials.

Important rules:

1. Never place real secrets in source code.
2. Never commit a real `.env` file containing credentials.
3. Do not print secrets during debugging.
4. Do not include secrets in exception messages or logs.
5. Use the approved secret-management mechanism of the deployment environment.
6. If a secret is accidentally committed, removing it in a later commit does not make the exposed secret safe. Rotate or revoke it.

### 7.6 Common Configuration Mistakes

- Assuming an environment variable is an integer because it looks numeric.
- Using different variable names in the README and code.
- Providing a default that silently points to the wrong dataset.
- Reading configuration in many unrelated modules instead of centralizing it.
- Committing credentials.
- Logging the complete environment.
- Treating a `.env.example` file as if it contains valid production credentials.
- Making a project depend on a local absolute path that no other developer can reproduce.

---

## 8. Logging: Understand What Happened During Execution

A program's output is useful for more than displaying a final answer. Developers need evidence about what happened while the program ran.

`print()` is useful for simple scripts and quick experiments. However, an application often needs messages with:

- a severity level;
- a timestamp;
- the module or component that generated the message;
- contextual values;
- a consistent output destination;
- a stack trace when an exception occurs.

Python provides the standard-library `logging` module for this purpose.

### 8.1 Basic Example — Replace Informal Prints with Log Messages

```python
import logging

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

logger.debug("Detailed diagnostic information.")
logger.info("Training workflow started.")
logger.warning("Some readings contain missing values.")
logger.error("The input file could not be processed.")
```

The default logging threshold is normally `WARNING`. Setting the level to `INFO` allows informational messages and more severe messages to be recorded. `DEBUG` messages are also enabled only when the threshold is set to `DEBUG`.

### 8.2 Logging Levels

| Level | Typical use |
|---|---|
| `DEBUG` | Detailed information useful during diagnosis |
| `INFO` | Normal progress and important milestones |
| `WARNING` | Something unexpected occurred, but execution may continue |
| `ERROR` | An operation failed |
| `CRITICAL` | A serious failure may prevent the application from continuing |

Choose levels consistently. If every message is logged as `ERROR`, the level no longer helps distinguish normal progress from failure.

### 8.3 Intermediate Example — Configure a Named Logger

A reusable module should normally create a module-level logger:

```python
import logging

logger = logging.getLogger(__name__)


def load_training_data(path: str):
    logger.info("Reading training data from %s", path)

    # The actual data-loading implementation belongs here.
    # This function is a teaching illustration.
    return path
```

The application entry point can configure logging once:

```python
import logging

from equipment_inspector.config import Settings


def configure_logging(settings: Settings) -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )
```

A logger created with `logging.getLogger(__name__)` receives a name based on its module. This helps identify which part of a multi-module project generated a message.

### 8.4 Advanced Example — Record an Exception with Its Traceback

```python
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def read_required_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        logger.exception(
            "Could not read required file: %s",
            path,
        )
        raise
```

`logger.exception()` is intended for use inside an exception handler. It records the message and exception traceback.

Notice the final `raise`. The function logs the failure and then allows the exception to propagate. Logging an exception does not mean the program should silently continue.

### 8.5 Logging in an AI Workflow

Useful events to log may include:

- the start and completion of a training run;
- the selected configuration values that are safe to record;
- the number of rows loaded;
- the names of the expected feature columns;
- the number of missing values;
- the selected model type;
- evaluation metrics;
- the destination of a saved model artifact;
- the failure of an input-validation step.

Avoid logging:

- API keys or passwords;
- personal or sensitive records;
- full raw datasets;
- confidential prompts or documents;
- unnecessary information that could identify a person.

A log should help diagnose the application without becoming a new privacy or security risk.

### 8.6 `print()` or `logging`?

| Situation | Suitable choice |
|---|---|
| A quick one-off calculation | `print()` |
| Showing a result in a simple educational script | `print()` |
| Recording application progress | `logging` |
| Recording warnings and failures | `logging` |
| Controlling message verbosity | `logging` |
| Capturing an exception traceback | `logging` |

Do not add elaborate logging infrastructure to a tiny script that does not need it. Introduce logging when the application needs consistent operational visibility.

---

## 9. Type Hints: Make Interfaces Easier to Understand

A type hint communicates the kind of value a function expects or returns.

For example:

```python
def calculate_average(values: list[float]) -> float:
    return sum(values) / len(values)
```

The annotation says:

- `values` is expected to be a list of floating-point values;
- the function is expected to return a floating-point value.

Type hints make interfaces easier to read and can support editor assistance and static type-checking tools.

**Important:** Python does not automatically enforce ordinary function and variable annotations at runtime.

### 9.1 Basic Example — Annotate Function Inputs and Outputs

```python
def calculate_vibration_score(
    vibration_mm_s: float,
    warning_threshold: float,
) -> bool:
    return vibration_mm_s >= warning_threshold


is_warning = calculate_vibration_score(
    vibration_mm_s=4.8,
    warning_threshold=4.0,
)

print(is_warning)
```

The function signature documents the expected inputs and result.

### 9.2 Intermediate Example — Type a Collection with Optional Values

A data pipeline may receive missing values:

```python
from collections.abc import Sequence


def remove_missing_values(
    readings: Sequence[float | None],
) -> list[float]:
    valid_readings = [
        value
        for value in readings
        if value is not None
    ]

    return valid_readings


values = [2.1, None, 3.4, 2.8, None]
print(remove_missing_values(values))
```

The annotation `float | None` means that each item may be a floating-point value or `None`.

`Sequence` is useful when a function needs to read values from a sequence but does not need to modify the original collection. A list is one example of a sequence; a tuple is another.

### 9.3 Advanced Example — Use a Dataclass as a Typed Record

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class EquipmentReading:
    machine_id: str
    temperature_c: float
    vibration_mm_s: float
    runtime_hours: float


def needs_review(
    reading: EquipmentReading,
    temperature_limit: float = 75.0,
    vibration_limit: float = 4.5,
) -> bool:
    return (
        reading.temperature_c >= temperature_limit
        or reading.vibration_mm_s >= vibration_limit
    )


reading = EquipmentReading(
    machine_id="M-104",
    temperature_c=78.2,
    vibration_mm_s=3.1,
    runtime_hours=1250.0,
)

print(needs_review(reading))
```

A dataclass is useful when several related values form one conceptual record. It gives the record a clear structure and avoids passing unrelated positional values throughout the application.

This example is a simple rule-based illustration. It is not a trained predictive model or a validated maintenance policy.

### 9.4 Type Hints Do Not Replace Input Validation

Consider:

```python
def square(value: float) -> float:
    return value * value


print(square("five"))
```

Python does not reject the call merely because the argument conflicts with the annotation. The function's actual operation may fail or behave differently from what the developer intended.

A function that accepts data from a CSV, an API, a user, or an external service must validate that data when correctness requires it.

```python
import math


def validate_temperature(value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Temperature must be numeric.")

    numeric_value = float(value)

    if not math.isfinite(numeric_value):
        raise ValueError("Temperature must be finite.")

    if not -40.0 <= numeric_value <= 180.0:
        raise ValueError("Temperature is outside the accepted range.")

    return numeric_value
```

The annotations communicate the intended interface. The checks enforce the conditions required by this function.

### 9.5 Type-Hinting Practices

- Annotate public functions and important module interfaces.
- Use meaningful names; a type hint does not make a vague name clear.
- Prefer specific types when they communicate useful constraints.
- Use `None` explicitly when a value may be absent.
- Do not add annotations that claim a value is valid when the code does not enforce that validity.
- Keep annotations consistent with actual return values.
- Use a static type checker when a project benefits from stronger analysis, but understand that static checking is a separate tool and workflow.

### 9.6 Common Type-Hint Mistakes

| Mistake | Correction |
|---|---|
| Assuming annotations validate incoming JSON | Validate external input at runtime |
| Annotating a function as returning `float` when it can return `None` | Use an accurate return type |
| Using `Any` everywhere | Use a more informative type where possible |
| Treating a type hint as documentation for business rules | Document and validate domain constraints separately |
| Believing type hints guarantee correct model behavior | Test behavior and data contracts |

---

## 10. Automated Testing with `pytest`

A project can run successfully once and still contain defects. Automated tests let us check important behavior repeatedly after code changes.

A test is executable evidence that a defined behavior works for a selected set of inputs and conditions.

Testing is particularly valuable in AI projects because a small change to preprocessing, feature order, configuration, or inference code can affect the entire workflow.

### 10.1 What Should We Test?

Examples include:

- a feature-cleaning function handles valid and missing values correctly;
- a configuration parser rejects an invalid random seed;
- a data loader reports a missing required column;
- a preprocessing pipeline accepts expected input columns;
- a model produces one prediction per input row;
- an unknown category does not crash a configured encoder;
- a saved model can be loaded by the inference code.

Tests do not prove that a model is fair, safe, or accurate in every future environment. They check the behavior that the tests actually cover.

### 10.2 Basic Example — Test a Simple Function

Suppose `features.py` contains:

```python
def is_high_temperature(
    temperature_c: float,
    threshold: float = 75.0,
) -> bool:
    return temperature_c >= threshold
```

This is a small standalone example for learning test structure. The integrated package later defines a different feature-contract function, so its test imports are intentionally different.

Create `tests/test_features.py`:

```python
from equipment_inspector.features import is_high_temperature


def test_temperature_below_threshold_is_not_high():
    assert is_high_temperature(60.0) is False


def test_temperature_at_threshold_is_high():
    assert is_high_temperature(75.0) is True


def test_temperature_above_threshold_is_high():
    assert is_high_temperature(90.0) is True
```

The `assert` statement checks whether an expression is true. If it is false, the test fails and pytest reports the failure.

### 10.3 Run the Tests

From the project root, with the project and development dependencies installed:

```bash
python -m pytest
```

Useful variations:

```bash
python -m pytest -v
```

```bash
python -m pytest -q
```

```bash
python -m pytest tests/test_features.py
```

```bash
python -m pytest -k temperature
```

- `-v` displays more detail.
- `-q` produces quieter output.
- A path runs a selected test file or directory.
- `-k` selects tests whose names match an expression.

### 10.4 Intermediate Example — Parametrize Related Cases

Instead of writing many nearly identical test functions, pytest can run one test with several input/output combinations.

```python
import pytest

from equipment_inspector.features import is_high_temperature


@pytest.mark.parametrize(
    "temperature, expected",
    [
        (20.0, False),
        (74.9, False),
        (75.0, True),
        (90.0, True),
    ],
)
def test_temperature_threshold(temperature, expected):
    assert is_high_temperature(temperature) is expected
```

Each parameter pair becomes a separate test case.

This is useful for:

- threshold boundaries;
- missing-value behavior;
- valid and invalid categories;
- multiple model input shapes;
- edge cases in feature transformations.

### 10.5 Advanced Example — Test Expected Exceptions

If a function must reject invalid data, test that behavior explicitly.

Suppose `features.py` contains:

```python
def validate_temperature(value: float) -> float:
    if not -40.0 <= value <= 180.0:
        raise ValueError("Temperature is outside the accepted range.")

    return value
```

A corresponding test:

```python
import pytest

from equipment_inspector.features import validate_temperature


def test_valid_temperature_is_returned():
    assert validate_temperature(25.0) == 25.0


def test_temperature_below_allowed_range_is_rejected():
    with pytest.raises(ValueError):
        validate_temperature(-50.0)


def test_temperature_above_allowed_range_is_rejected():
    with pytest.raises(ValueError):
        validate_temperature(200.0)
```

`pytest.raises()` checks that the expected exception is raised. If the function does not raise it, the test fails.

### 10.6 Fixtures — Prepare Reusable Test Data

A fixture provides data or another resource to tests that request it.

```python
import pytest


@pytest.fixture
def sample_readings():
    return [
        {"temperature_c": 65.0, "vibration_mm_s": 2.1},
        {"temperature_c": 78.0, "vibration_mm_s": 4.8},
    ]


def test_sample_readings_contain_two_records(sample_readings):
    assert len(sample_readings) == 2


def test_sample_readings_have_expected_fields(sample_readings):
    required_fields = {
        "temperature_c",
        "vibration_mm_s",
    }

    for reading in sample_readings:
        assert required_fields.issubset(reading)
```

The fixture is created when a test requests it. This helps keep setup logic separate from the behavior being tested.

Fixtures can also prepare temporary files, test databases, or reusable model inputs. Their scope determines how long a fixture instance is reused.

### 10.7 Advanced Example — Test Configuration Without Changing the Real Machine

The `monkeypatch` fixture can temporarily set environment variables during a test.

Suppose `Settings.from_env()` reads `RANDOM_STATE`:

```python
import pytest

from equipment_inspector.config import Settings


def test_settings_reads_random_state(monkeypatch):
    monkeypatch.setenv("RANDOM_STATE", "123")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings.from_env()

    assert settings.random_state == 123
    assert settings.log_level == "DEBUG"


def test_settings_rejects_invalid_random_state(monkeypatch):
    monkeypatch.setenv("RANDOM_STATE", "not-an-integer")

    with pytest.raises(ValueError):
        Settings.from_env()
```

The test does not require you to permanently change your computer's environment. Pytest restores the patched state after the test.

### 10.8 Test AI Components at the Right Level

AI projects have several testable layers.

| Component | Useful test examples |
|---|---|
| Data validation | Required columns exist; invalid values are rejected |
| Feature engineering | Output shape, column names, and edge cases are correct |
| Preprocessing | Missing and unseen categories are handled as designed |
| Model interface | The model accepts the expected input schema |
| Prediction code | One output is returned per input record |
| Serialization | A saved model can be loaded successfully |
| Evaluation code | Metric calculations use the intended labels and predictions |

For a scikit-learn pipeline, a small interface test may look like this:

```python
import pandas as pd

from equipment_inspector.model import build_model


def test_model_returns_one_prediction_per_record():
    X = pd.DataFrame(
        {
            "site": ["north", "south", "north", "workshop"],
            "machine_type": ["fan", "pump", "fan", "compressor"],
            "temperature_c": [25.0, 80.0, 30.0, 90.0],
            "vibration_mm_s": [1.2, 4.8, 1.5, 5.2],
            "runtime_hours": [100.0, 900.0, 150.0, 1200.0],
            "days_since_service": [20.0, 200.0, 30.0, 300.0],
        }
    )
    y = [0, 1, 0, 1]

    model = build_model()
    model.fit(X, y)

    predictions = model.predict(X)

    assert len(predictions) == len(X)
    assert set(predictions).issubset({0, 1})
```

This test checks a basic model interface. It does **not** establish that the model generalizes, that its metric is acceptable, or that its predictions are safe to use.

Those questions require the evaluation practices from Week 11 and appropriate domain review.

### 10.9 Unit Tests and Integration Tests

A **unit test** checks a relatively small component in isolation, such as a feature function.

An **integration test** checks whether several components work together, such as loading a configuration, reading a sample dataset, applying preprocessing, and producing predictions.

A project may also have end-to-end tests that exercise a complete user-facing workflow. The appropriate balance depends on the project.

Do not write only one enormous test for the entire application. Smaller tests make failures easier to locate.

### 10.10 What Makes a Test Useful?

A useful test should:

- check an observable behavior;
- have a clear name;
- use controlled input data;
- be repeatable;
- cover important boundaries and failure cases;
- avoid depending on external services unless the test is specifically designed for that integration;
- avoid changing real user data or production resources;
- fail when the behavior it protects is broken.

Avoid tests that depend on:

- a developer's absolute file path;
- an API key on one person's laptop;
- an internet service being available;
- the current date or time without controlling it;
- unseeded random data when exact repeatability is required;
- a specific model prediction that may change after a legitimate dependency or training-data update.

### 10.11 Common Testing Mistakes

| Mistake | Why it is a problem |
|---|---|
| Naming a file `features_test.py` but not following configured discovery rules | The test may not be collected as expected |
| Writing tests that only repeat the implementation | They may preserve the same incorrect assumption |
| Testing only typical inputs | Boundary and failure cases remain unchecked |
| Using production data in ordinary unit tests | Tests become slow, risky, and difficult to reproduce |
| Depending on a live API in every test | Network failures can make tests unstable |
| Checking only that a model object exists | It does not verify input/output behavior |
| Treating passing tests as proof of model quality | Software correctness and model validity are different questions |
| Ignoring failed tests | The project can silently regress |


---

## 11. Integrated Example — Organize an Equipment-Inspection ML Project

This section connects the week's ideas into one coherent project structure.

**Scenario:** A small Python application trains a classifier to predict whether an equipment record requires inspection. The example uses the same kind of tabular features used in earlier machine-learning workflows:

- `site`
- `machine_type`
- `temperature_c`
- `vibration_mm_s`
- `runtime_hours`
- `days_since_service`

The target is `needs_inspection`.

This is a teaching example. A model trained on a classroom dataset is not a validated maintenance system and must not be used to make real safety decisions.

### 11.1 Project Structure

```text
equipment-inspector/
│
├── pyproject.toml
├── README.md
├── .gitignore
│
├── data/
│   └── equipment_inspections.csv
│
├── artifacts/
│
├── src/
│   └── equipment_inspector/
│       ├── __init__.py
│       ├── config.py
│       ├── features.py
│       ├── model.py
│       ├── logging_config.py
│       └── train.py
│
└── tests/
    ├── test_config.py
    ├── test_features.py
    └── test_model.py
```

The dataset is an input asset, not Python source code. The trained model is a generated artifact. The package contains reusable application logic. The tests check selected behaviors.

### 11.2 Define the Feature Contract

`features.py`:

```python
from collections.abc import Sequence

import pandas as pd


FEATURE_COLUMNS: tuple[str, ...] = (
    "site",
    "machine_type",
    "temperature_c",
    "vibration_mm_s",
    "runtime_hours",
    "days_since_service",
)

TARGET_COLUMN = "needs_inspection"


def validate_feature_columns(
    frame: pd.DataFrame,
    required_columns: Sequence[str] = FEATURE_COLUMNS,
) -> None:
    missing_columns = [
        column
        for column in required_columns
        if column not in frame.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required feature columns: {missing_columns}"
        )
```

This function defines an input contract. It checks that required feature names are present.

It does not yet validate every value, unit, or domain constraint. Those checks should be added when the application requirements are defined.

### 11.3 Build the Model Pipeline

`model.py`:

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


def build_model() -> Pipeline:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="most_frequent"),
            ),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore"),
            ),
        ]
    )

    preprocessing = ColumnTransformer(
        transformers=[
            (
                "numeric",
                numeric_pipeline,
                NUMERIC_FEATURES,
            ),
            (
                "categorical",
                categorical_pipeline,
                CATEGORICAL_FEATURES,
            ),
        ]
    )

    return Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            (
                "classifier",
                LogisticRegression(max_iter=1000),
            ),
        ]
    )
```

The model builder returns an unfitted pipeline. It does not read a dataset, fit a model, or save an artifact merely because the module was imported.

This is an important separation of responsibilities.

### 11.4 Add Configuration

Use the `Settings` dataclass from Section 7, adapted to this package.

`config.py`:

```python
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_path: Path
    model_path: Path
    random_state: int
    log_level: str

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            random_state = int(
                os.getenv("RANDOM_STATE", "42")
            )
        except ValueError as exc:
            raise ValueError(
                "RANDOM_STATE must be an integer."
            ) from exc

        log_level = os.getenv("LOG_LEVEL", "INFO").upper()

        allowed_levels = {
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        }

        if log_level not in allowed_levels:
            raise ValueError(
                f"Unsupported LOG_LEVEL: {log_level}"
            )

        return cls(
            data_path=Path(
                os.getenv(
                    "DATA_PATH",
                    "data/equipment_inspections.csv",
                )
            ),
            model_path=Path(
                os.getenv(
                    "MODEL_PATH",
                    "artifacts/equipment_model.joblib",
                )
            ),
            random_state=random_state,
            log_level=log_level,
        )
```

A settings object makes the project's configuration explicit. It also gives tests a clear function to exercise.

### 11.5 Configure Logging Once

`logging_config.py`:

```python
import logging


def configure_logging(level: str) -> None:
    numeric_level = getattr(logging, level.upper(), None)

    if not isinstance(numeric_level, int):
        raise ValueError(f"Invalid logging level: {level}")

    logging.basicConfig(
        level=numeric_level,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )
```

Reusable modules can create their own named loggers. The application entry point is a suitable place to configure the logging system.

### 11.6 Coordinate the Training Workflow

`train.py`:

```python
import logging

import joblib
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from equipment_inspector.config import Settings
from equipment_inspector.features import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    validate_feature_columns,
)
from equipment_inspector.logging_config import configure_logging
from equipment_inspector.model import build_model


logger = logging.getLogger(__name__)


def train_model(settings: Settings) -> dict[str, float]:
    logger.info("Reading training data from %s", settings.data_path)

    data = pd.read_csv(settings.data_path)

    validate_feature_columns(data)

    if TARGET_COLUMN not in data.columns:
        raise ValueError(
            f"Missing target column: {TARGET_COLUMN}"
        )

    if data[TARGET_COLUMN].isna().any():
        raise ValueError("Target column contains missing values.")

    X = data[list(FEATURE_COLUMNS)]
    y = data[TARGET_COLUMN]

    if y.nunique() < 2:
        raise ValueError(
            "Training data must contain at least two target classes."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=settings.random_state,
        stratify=y,
    )

    model = build_model()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    metrics = {
        "f1": float(f1_score(y_test, predictions)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_test, predictions)
        ),
    }

    settings.model_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(model, settings.model_path)

    # Only load this artifact later if it comes from a trusted source.
    # joblib uses pickle-based serialization mechanisms.

    logger.info("Evaluation metrics: %s", metrics)
    logger.info("Saved model to %s", settings.model_path)

    return metrics


def main() -> None:
    settings = Settings.from_env()
    configure_logging(settings.log_level)
    train_model(settings)


if __name__ == "__main__":
    main()
```

This example demonstrates coordination and separation of concerns:

- `config.py` reads settings;
- `features.py` defines the input contract;
- `model.py` constructs the estimator pipeline;
- `logging_config.py` configures logging;
- `train.py` coordinates data loading, fitting, evaluation, and serialization.

**Evaluation note:** this short hold-out split is used to demonstrate project organization. A real model-selection process must follow the evaluation design justified in Week 11. Do not repeatedly tune against the final test set. If you compare multiple candidate models or feature sets, use the validation and cross-validation procedure appropriate to the task.

### 11.7 Test the Feature Contract

`tests/test_features.py`:

```python
import pandas as pd
import pytest

from equipment_inspector.features import (
    validate_feature_columns,
)


def test_valid_feature_columns_are_accepted():
    frame = pd.DataFrame(
        {
            "site": ["north"],
            "machine_type": ["fan"],
            "temperature_c": [25.0],
            "vibration_mm_s": [1.2],
            "runtime_hours": [100.0],
            "days_since_service": [20],
        }
    )

    validate_feature_columns(frame)


def test_missing_feature_column_is_rejected():
    frame = pd.DataFrame(
        {
            "site": ["north"],
            "machine_type": ["fan"],
        }
    )

    with pytest.raises(ValueError):
        validate_feature_columns(frame)
```

### 11.8 Test Configuration

`tests/test_config.py`:

```python
import pytest

from equipment_inspector.config import Settings


def test_settings_use_default_values(monkeypatch):
    monkeypatch.delenv("DATA_PATH", raising=False)
    monkeypatch.delenv("MODEL_PATH", raising=False)
    monkeypatch.delenv("RANDOM_STATE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    settings = Settings.from_env()

    assert settings.random_state == 42
    assert settings.log_level == "INFO"
    assert str(settings.data_path) == (
        "data/equipment_inspections.csv"
    )


def test_invalid_random_state_is_rejected(monkeypatch):
    monkeypatch.setenv("RANDOM_STATE", "not-a-number")

    with pytest.raises(ValueError):
        Settings.from_env()
```

### 11.9 Test the Model Interface

`tests/test_model.py`:

```python
import pandas as pd

from equipment_inspector.model import build_model


def test_model_fits_and_returns_expected_number_of_predictions():
    X = pd.DataFrame(
        {
            "site": [
                "north", "south", "north", "workshop",
                "south", "north", "workshop", "south",
            ],
            "machine_type": [
                "fan", "pump", "fan", "compressor",
                "pump", "fan", "compressor", "pump",
            ],
            "temperature_c": [
                25.0, 80.0, 30.0, 90.0,
                78.0, 28.0, 95.0, 82.0,
            ],
            "vibration_mm_s": [
                1.2, 4.8, 1.5, 5.2,
                4.6, 1.3, 5.4, 4.9,
            ],
            "runtime_hours": [
                100.0, 900.0, 150.0, 1200.0,
                850.0, 130.0, 1400.0, 950.0,
            ],
            "days_since_service": [
                20.0, 200.0, 30.0, 300.0,
                180.0, 25.0, 320.0, 210.0,
            ],
        }
    )

    y = [0, 1, 0, 1, 1, 0, 1, 1]

    model = build_model()
    model.fit(X, y)

    predictions = model.predict(X)

    assert len(predictions) == len(X)
    assert set(predictions).issubset({0, 1})
```

The test verifies that the pipeline can fit this small input and returns the expected number of predictions. It does not measure generalization.

### 11.10 Install and Run the Project

From the repository root, after creating the `pyproject.toml` shown earlier:

```bash
python -m venv .venv
```

Activate the environment using the command for your operating system.

Then:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Run the tests:

```bash
python -m pytest
```

Run training after placing the labeled CSV at the configured data path:

```bash
python -m equipment_inspector.train
```

The model artifact is written to the configured output path. The default is:

**Security note:** `joblib` uses pickle-based serialization. Loading an artifact from an untrusted or unverified source can execute arbitrary code. Only load model files from trusted sources, and keep the training and inference environments compatible.

```text
artifacts/equipment_model.joblib
```

### 11.11 What This Project Demonstrates—and What It Does Not

| Demonstrates | Does not demonstrate |
|---|---|
| Separating reusable code into modules | A complete production architecture |
| A package with a `src` layout | That every project needs this exact layout |
| A virtual environment and declared dependencies | A fully locked deployment environment |
| Centralized configuration | A complete secrets-management platform |
| Logging and type hints | Automatic correctness or runtime type enforcement |
| Tests for selected behaviors | Proof that the model is fair or safe |
| A scikit-learn preprocessing pipeline | A validated real-world maintenance model |
| Model serialization | A deployed prediction API |

The main achievement is a **repeatable software structure around the model workflow**. The project is easier to inspect, test, configure, and extend than a notebook containing every responsibility.

---

## 12. A Practical Checklist for an AI Python Project

Before sharing a project with another developer, review the following areas.

### Project structure

- [ ] Is the purpose of the project clear?
- [ ] Are reusable functions in importable modules?
- [ ] Are responsibilities separated sensibly?
- [ ] Does importing a module avoid unexpectedly starting the application?
- [ ] Is the README accurate?

### Environment and dependencies

- [ ] Is a virtual environment used?
- [ ] Is `.venv/` excluded from version control?
- [ ] Are runtime dependencies declared?
- [ ] Are development dependencies identified?
- [ ] Is the supported Python version documented?
- [ ] Can another developer recreate the environment?

### Configuration and security

- [ ] Are paths and environment-specific values configurable?
- [ ] Are configuration values parsed and validated?
- [ ] Are secrets excluded from Git?
- [ ] Are example configuration files safe to share?
- [ ] Are secrets and sensitive data excluded from logs?

### Logging and type hints

- [ ] Are important workflow stages recorded?
- [ ] Are message levels used consistently?
- [ ] Are exceptions handled transparently?
- [ ] Do important functions communicate their expected inputs and outputs?
- [ ] Is runtime validation used where external data requires it?

### Testing

- [ ] Do tests cover important functions?
- [ ] Are boundary cases included?
- [ ] Are expected exceptions tested?
- [ ] Can tests run without private credentials?
- [ ] Are tests repeatable?
- [ ] Are model-interface tests distinguished from model-quality evaluation?

---

## 13. Common AI Software Engineering Pitfalls

### 13.1 “It Works on My Machine”

A project runs on one computer because of packages, paths, environment variables, or files that are not documented.

**Better approach:** use an isolated environment, explicit dependencies, configuration, and a clear README.

### 13.2 Hard-Coded Paths

```python
data = pd.read_csv(
    "C:/Users/Student/Desktop/final_dataset_v7.csv"
)
```

This path is tied to one machine and one user's directory.

**Better approach:** use a configurable relative path or an explicit command-line argument.

### 13.3 Importing a Module Starts Training

A module reads a large dataset and trains a model as soon as another file imports it.

**Better approach:** put workflow execution inside a function and use an entry-point guard.

### 13.4 One Giant Python File

Data loading, feature engineering, training, evaluation, serialization, and inference all live in one file.

**Better approach:** separate responsibilities where doing so improves clarity and reuse.

### 13.5 Untracked Dependency Changes

A developer upgrades a package, the code changes behavior, and nobody records which version was used.

**Better approach:** maintain dependency declarations and test upgrades deliberately.

### 13.6 Secrets in Source Code

```python
API_KEY = "real-secret-value"
```

This can expose a credential through Git history, shared files, logs, or screenshots.

**Better approach:** load secrets through the approved environment or secret-management system and rotate any credential that has been exposed.

### 13.7 Logging Sensitive Data

Recording full customer records, API tokens, or private prompts can create a separate security problem.

**Better approach:** log only the operational information needed to diagnose the system.

### 13.8 Type Hints Without Validation

A function says it accepts a `float`, but external data may contain a string, missing value, infinity, or an invalid measurement.

**Better approach:** use type hints to communicate interfaces and runtime checks to validate untrusted input.

### 13.9 Tests That Only Check Whether Code Runs

A test that checks only that a model object was created does not verify its input contract, output shape, or failure behavior.

**Better approach:** test meaningful behavior and edge cases.

### 13.10 Passing Tests Mistaken for a Good Model

All software tests pass, but the model has data leakage, poor recall, or a test set that does not represent future use.

**Better approach:** keep software tests and model evaluation as related but distinct quality activities.

### 13.11 Saving a Model Without Its Context

A `.joblib` file exists, but nobody knows which features, preprocessing, package versions, or training data produced it.

**Better approach:** record model metadata and maintain the preprocessing and inference contract alongside the artifact. Model versioning and experiment tracking can be introduced as project needs grow.

### 13.12 Overengineering a Small Project

A small assignment is split into dozens of files and complex abstractions that make it harder to understand.

**Better approach:** add structure in response to real responsibilities. Simplicity is an engineering quality.

---

## 14. Thinking Like an AI Engineer

### A notebook is an environment for exploration

Use it to understand the data, test hypotheses, and communicate experiments. Do not assume it is automatically the best place for reusable application logic.

### A project is a set of explicit responsibilities

A maintainable project makes it possible to identify where configuration, feature preparation, model construction, training, and tests belong.

### Reproducibility is an engineering property

A random seed alone does not make a project reproducible. You also need to understand the data, environment, dependencies, preprocessing, model settings, and execution procedure.

### Tests protect software behavior

A test suite can catch broken assumptions and regressions. It cannot replace a valid model-evaluation design or expert review of a high-impact application.

### Logs help explain execution

A model may fail because of an absent file, an invalid feature, a package issue, or an unexpected input. Good logs help locate the failure without exposing sensitive information.

### Design for the next developer

A project is easier to maintain when another developer can answer:

- What does this project do?
- How do I install it?
- Where does its data come from?
- Which command runs the workflow?
- How is configuration supplied?
- How do I run the tests?
- Where are generated artifacts stored?

---

## 15. Responsible Use of AI Coding Assistants

AI coding assistants can help developers understand unfamiliar code, draft tests, explain tracebacks, and suggest refactoring. They can also produce incorrect imports, outdated APIs, insecure configuration, or tests that merely confirm flawed assumptions.

Use them as assistants, not as substitutes for engineering judgment.

Useful prompts include:

- “Explain the responsibility of each module in this project. Do not rewrite the project.”
- “Review this `pyproject.toml` and identify missing or unnecessary dependencies.”
- “Explain why this command may be installing a package into the wrong Python environment.”
- “Suggest boundary tests for this feature-validation function.”
- “Review this logging code for accidentally exposed secrets or personal data.”
- “Explain what these type hints communicate and where runtime validation is still required.”
- “Generate pytest cases for these documented input/output requirements, then explain each test.”
- “Review this refactoring for behavior changes and list what I should run to verify it.”

Before accepting generated code:

1. Read the code.
2. Check the imports and package names.
3. Verify the supported Python and library versions.
4. Run the tests.
5. Inspect the failure cases.
6. Check whether secrets or sensitive data are exposed.
7. Confirm that the code matches the project's actual requirements.

Never upload private datasets, credentials, student records, or other sensitive information to an AI tool unless the data owner and applicable policies explicitly permit it.

---

## 16. Terminology You Should Be Comfortable Using

| Term | Working meaning |
|---|---|
| Notebook | Interactive document containing code, output, and explanatory text |
| Script | Python file intended to execute a sequence of operations |
| Module | A Python file that can be imported |
| Package | A namespace used to organize related Python modules |
| Entry point | The intended starting location for running an application |
| Virtual environment | An isolated Python environment for a project |
| Interpreter | The program that executes Python code |
| Dependency | A package or component required by a project |
| Direct dependency | A package used directly by the project |
| Transitive dependency | A package required by another dependency |
| `pyproject.toml` | Standard project configuration file used by Python packaging tools and other tools |
| Editable install | An installation mode useful during development because source changes are available without reinstalling after every edit |
| Configuration | Values that control application behavior in a particular context |
| Environment variable | A string value supplied to a process through its environment |
| Secret | Sensitive credential or token that must be protected |
| Logger | An object used to create structured log records |
| Log level | Severity or importance assigned to a log event |
| Type hint | Annotation describing an expected type |
| Runtime validation | Checks performed while the program executes |
| Unit test | A test of a relatively small component |
| Integration test | A test of multiple components working together |
| Fixture | Reusable test setup or resource provided to a test |
| Parametrization | Running a test against multiple sets of inputs |
| Regression | A previously working behavior that breaks after a change |
| Artifact | A generated output such as a trained model file |
| Reproducibility | Ability to recreate a workflow or result from recorded inputs, code, configuration, and environment |

---

## 17. Self-Check Questions

Try answering these questions without immediately looking back at the examples.

1. Why is a notebook useful for exploration but not always sufficient as the structure of a maintainable application?
2. What is the difference between a Python module and a package?
3. What is the purpose of `if __name__ == "__main__":`?
4. Why should importing a module normally avoid starting a full training workflow?
5. What is one advantage of separating data loading, feature preparation, and model construction?
6. What is a virtual environment?
7. Does a virtual environment contain a completely separate operating system?
8. Why might two AI projects need different virtual environments?
9. What does `python -m pip` help make explicit?
10. Why should `.venv/` normally be excluded from Git?
11. Why is copying a virtual environment to another machine unreliable?
12. What is the difference between a runtime dependency and a development dependency?
13. What information belongs in `pyproject.toml`?
14. What is the purpose of an optional dependency group such as `dev`?
15. What does `pip freeze` report?
16. Why is a frozen environment snapshot not necessarily the best human-maintained list of direct dependencies?
17. What is the difference between a direct and a transitive dependency?
18. What does an editable installation do during development?
19. What is configuration, and why should it not be scattered throughout source code?
20. Why must environment-variable values be parsed before being used as integers or floats?
21. What is the difference between ordinary configuration and a secret?
22. Why does deleting a secret from the latest version of a repository not necessarily make it safe again?
23. When is `print()` adequate, and when is `logging` more appropriate?
24. What is the difference between `INFO`, `WARNING`, and `ERROR`?
25. Why should reusable modules generally use named loggers?
26. What does `logger.exception()` add when used inside an exception handler?
27. What information should not be written to application logs?
28. What do function type hints communicate?
29. Does Python automatically enforce ordinary type hints at runtime?
30. Why do type hints not remove the need to validate external data?
31. What is the purpose of a dataclass?
32. What is the role of `pytest`?
33. How does an `assert` statement help a test?
34. What does `@pytest.mark.parametrize` allow us to do?
35. What is a pytest fixture?
36. Why is `monkeypatch` useful when testing environment-based configuration?
37. What is the difference between a unit test and an integration test?
38. Why should a test not depend on a developer's private API key?
39. Why do passing software tests not prove that a machine-learning model generalizes?
40. What project information would another developer need to reproduce your workflow?
41. Why should model artifacts be accompanied by information about their feature schema and environment?
42. What is one sign that a project has become overengineered?

---

## 18. Official Learning Resources

Use official documentation to verify commands and understand the behavior of the tools.

1. **Python — `venv`: Creation of Virtual Environments**  
   https://docs.python.org/3/library/venv.html  
   Creating, activating, inspecting, and recreating virtual environments.

2. **Python Packaging User Guide — Writing `pyproject.toml`**  
   https://packaging.python.org/en/latest/guides/writing-pyproject-toml/  
   Project metadata, dependencies, optional dependencies, and packaging configuration.

3. **Python Packaging User Guide — `src` Layout vs. Flat Layout**  
   https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/  
   Why projects may keep importable code inside a `src/` directory.

4. **pip — User Guide**  
   https://pip.pypa.io/en/stable/user_guide/  
   Installing packages, requirements files, and environment snapshots.

5. **Python — Logging HOWTO**  
   https://docs.python.org/3/howto/logging.html  
   Logging levels, named loggers, handlers, formatting, and exception tracebacks.

6. **Python — `typing` Module**  
   https://docs.python.org/3/library/typing.html  
   Type hints and the tools that can use them.

7. **Python — `os.environ` and `os.getenv`**  
   https://docs.python.org/3/library/os.html#os.environ  
   Reading and working with process environment variables.

8. **pytest — Good Integration Practices**  
   https://docs.pytest.org/en/stable/explanation/goodpractices.html  
   Test discovery, project layout, and import practices.

9. **pytest — How to Use Fixtures**  
   https://docs.pytest.org/en/stable/how-to/fixtures.html  
   Reusable test setup and fixture scopes.

10. **pytest — Parametrizing Tests**  
    https://docs.pytest.org/en/stable/how-to/parametrize.html  
    Running the same test logic against multiple input cases.

11. **scikit-learn — Model Persistence**  
    https://scikit-learn.org/stable/model_persistence.html  
    Model serialization choices, compatibility considerations, and the security risks of loading pickle-based artifacts from untrusted sources.

**Suggested study sequence:** project structure → virtual environment → dependencies → configuration → logging → type hints → tests.

---

## 19. Looking Ahead — Week 13: Model Inference & APIs

Week 12 focuses on making the Python project maintainable. In Week 13, we will focus on making a trained model available through a service interface.

We will study:

- training versus inference;
- model serialization;
- prediction services;
- HTTP concepts and REST APIs;
- JSON request and response bodies;
- FastAPI;
- Pydantic validation;
- health and prediction endpoints.

The project structure, configuration, logging, and tests introduced this week will make that API work easier to organize.

For example, a future service should not need to rewrite the model's preprocessing logic. It should load the trained artifact and apply the same input contract and transformations that were used during training.

---

## Week 12 Key Message

> **A machine-learning experiment becomes a maintainable AI project when its code, environment, dependencies, configuration, logs, interfaces, and tests are made explicit.**

A well-structured project is not defined by the number of folders it contains. It is defined by whether another developer can understand it, install it, configure it, test it, and run it without relying on undocumented details from the original developer's machine.
