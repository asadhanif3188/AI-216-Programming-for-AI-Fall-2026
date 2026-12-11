# Lab 16 Dataset Notes — Ask My Documents

## Purpose

This package contains a small synthetic knowledge base for the AI-216 Week 16 lab. Students use it to practise document loading, chunking, embeddings, similarity search, retrieval, grounded generation, citation validation, abstention, and basic RAG evaluation.

## Important scope note

All documents describe a fictional organization named **Example Campus**. The content is invented for teaching. It is not a real university policy and is not a statement about Abasyn University.

## Source documents

| File | Subject | Key information |
|---|---|---|
| `wifi-guide.md` | Student Wi-Fi | Network name and first troubleshooting step |
| `account-guide.md` | Accounts | Password reset route and account-access escalation |
| `software-guide.md` | Software requests | Required request details and approval caveat |
| `support-guide.md` | IT support | Fictional support hours and information to include |

Each source document is intentionally short. With the starter default of 100 words per chunk and 20 words of overlap, each supplied document is expected to produce one chunk. Students demonstrate overlap using a longer custom test string in Task 2.

## Evaluation questions

`data/evaluation_questions.json` contains seven labeled questions:

- Five answerable questions with expected relevant chunk IDs.
- Two unanswerable questions: laptop replacement fee and the building containing the IT desk.

The labels assume the default chunking configuration and stable IDs of the form `<document-id>-0000`. If chunk size or document content changes, students must regenerate the index and update the expected labels.

## Data limitations

- The corpus is small and deliberately simple.
- It does not represent real support procedures.
- It does not test multilingual retrieval or large-scale vector search.
- Similarity scores are not probabilities.
- Retrieval labels are teaching references, not proof that a generated answer is factually supported.
- Students should inspect source passages and evaluate citations, not rely only on a score or a fluent answer.

## API and privacy

The starter uses synthetic documents and fake clients for offline tests. Live API tasks require credentials and model access authorized by the student's instructor or provider. Never place API keys, passwords, personal records, or confidential documents in the repository.
