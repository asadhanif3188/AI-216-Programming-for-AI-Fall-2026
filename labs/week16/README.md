# AI-216 Lab 16 Package — Ask My Documents

This package contains the Week 16 lab handout and a student starter project for building a small Retrieval-Augmented Generation (RAG) application.

## Contents

- `Lab16_Embeddings_RAG_Fall_2026.md` — full student-facing lab handout
- `AI216_Lab16_Starter_Project/` — scaffolded Python project
- `Lab16_Dataset_Notes_Fall_2026.md` — source and evaluation data notes

## Student workflow

1. Read the handout.
2. Set up the Python environment.
3. Complete the TODOs in the starter project.
4. Use the supplied synthetic Markdown documents and labeled evaluation questions.
5. Run offline tests with fake clients.
6. If authorized API access is available, build the embedding index and run live question-answering examples.
7. Document evaluation results and submit the project under `labs/week16/`.

## Important notes

- The four Example Campus documents are fictional teaching material.
- The starter is intentionally incomplete; TODOs and `NotImplementedError` markers are student work.
- Offline tests do not require API credentials and do not make live requests.
- A live embedding request is needed to build the real index; a live generation request is needed for model-generated answers.
- Never commit `.env`, API keys, private documents, or unnecessary generated index files.
- No GitHub push has been performed as part of preparing this package.
