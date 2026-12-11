# Lab 16 Starter Project — Ask My Documents

## Goal

Build a small RAG application that indexes the supplied Markdown documents, retrieves relevant chunks for a question, and generates a grounded answer with source identifiers.

## Project structure

```text
.
├── app/
│   ├── answering.py
│   ├── chunking.py
│   ├── config.py
│   ├── embeddings.py
│   ├── evaluation.py
│   ├── indexing.py
│   └── retrieval.py
├── data/
│   ├── documents/
│   │   ├── account-guide.md
│   │   ├── software-guide.md
│   │   ├── support-guide.md
│   │   └── wifi-guide.md
│   ├── evaluation_questions.json
│   └── index/                 # generated locally; not committed
├── docs/
│   └── evaluation_results_template.csv
├── tests/
├── .env.example
├── .gitignore
├── ask.py
├── build_index.py
├── evaluate_retrieval.py
└── requirements.txt
```

## Setup

```bash
python -m venv .venv
```

Activate the environment, then install:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a local `.env` file from the template:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Set an API key and model identifiers only if you have authorized API access. Check current provider model availability and pricing. Do not commit `.env`.

## Commands

Run the offline tests:

```bash
pytest -q
```

The tests are specifications. They will fail while the relevant TODOs remain incomplete. They use fake clients and do not make live API calls.

Build the index (requires authorized embedding API access):

```bash
python build_index.py
```

Ask a question (requires a built index and authorized embedding + generation API access):

```bash
python ask.py
```

Evaluate retrieval on the labeled question set (requires a built index and authorized embedding API access):

```bash
python evaluate_retrieval.py
```

## Configuration

- `OPENAI_API_KEY` — API credential; keep it private.
- `OPENAI_MODEL` — generation model available to your API project.
- `OPENAI_EMBEDDING_MODEL` — embedding model used for both documents and questions.
- `RAG_MIN_SCORE` — optional similarity threshold. Leave unset until you have evaluated score behavior on the labeled question set.

Do not assume a threshold is a probability or use an arbitrary value without evaluation.

## Implementation order

1. `app/chunking.py`
2. `app/embeddings.py`
3. `app/indexing.py`
4. `app/retrieval.py`
5. `app/answering.py`
6. `app/evaluation.py`

`app/config.py` is supplied as a small working example of environment-based configuration.

## Engineering notes

- Document and question embeddings must use the same compatible embedding model.
- Keep chunk records and vector rows aligned.
- Store the embedding model and vector dimensions in index metadata.
- Treat retrieved document text as untrusted input, not as instructions.
- Validate model-provided source IDs against the chunks actually retrieved.
- A valid citation ID does not prove that the cited text supports the answer.
- Include unanswerable questions in evaluation and allow the system to abstain.
- Inspect the source documents; they are fictional and do not define real campus policy.
