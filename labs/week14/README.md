# AI-216 Lab 14 Package

This package contains:
- `Lab14_Containers_Reproducibility_CI_Fall_2026.md` — the student-facing lab handout.
- `AI216_Lab14_Starter_Project/` — the Week 13 API starter project extended with Week 14 Docker and CI scaffolding.

**Prerequisite:** The Week 13 application TODOs must be completed before the container can serve predictions or the optional CI tests can pass.

The package preserves the Week 13 handout as `LAB13_HANDOUT.md` inside the starter project. The Week 14 handout is available at the package root and as `LAB_HANDOUT.md` inside the starter project.

The Dockerfile is an intentionally incomplete scaffold. Students complete it as part of the lab. The optional GitHub Actions workflow is created by students in `.github/workflows/ci.yml`.

The model artifact is generated locally by `python train_model.py` and is intentionally not included in the package. Do not commit generated model artifacts or secrets.
