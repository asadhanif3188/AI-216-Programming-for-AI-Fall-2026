# AI-216 Lab 17 Starter Project

## Project: Equipment Inspection Decision-Support API

This starter project is a scaffold for the Week 17 end-to-end AI
application lab. It is intentionally incomplete. Search for `TODO` and
`NotImplementedError`, then implement the required behavior using the
lab handout.

## What is included

-   A synthetic equipment-inspection dataset.
-   Starter modules for data validation, model training, service logic,
    and FastAPI.
-   Offline tests that define expected behavior.
-   Templates for the project brief, architecture, evaluation report,
    model card, and demo.
-   A Dockerfile and GitHub Actions workflow to review and complete.

## Quick setup

Python 3.11 is recommended.

``` bash
python -m venv .venv
```

Activate the environment, then install dependencies:

``` bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-dev.txt
```

Run the tests:

``` bash
python -m pytest -q
```

The starter is expected to have failing tests until the TODOs are
implemented.

## Suggested implementation order

1.  `app/data.py`
2.  `app/modeling.py`
3.  `scripts/train.py`
4.  `app/schemas.py`
5.  `app/service.py`
6.  `app/api.py`
7.  `app/main.py`
8.  tests and documentation
9.  Dockerfile and CI workflow

## Train and run

After implementing the training workflow:

``` bash
python -m scripts.train
```

This should create local files under `artifacts/` and an evaluation
report under `reports/`.

Then start the API:

``` bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

If the model artifact has not been generated, `/health` may still report
that the process is alive, while `/ready` and `/predict` should report
that the prediction service is unavailable.

## Safety and data note

The included records and labels are synthetic. This is a teaching
example, not a validated maintenance system. Predictions must not be
used for equipment-safety decisions. The application should always
communicate the need for qualified human review.

## Git hygiene

Do not commit `.env`, secrets, virtual environments, caches, or
generated model artifacts. The artifact directory contains a `.gitkeep`
file so its folder is present in Git.
