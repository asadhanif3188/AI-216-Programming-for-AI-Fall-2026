# AI-216 – Programming for Artificial Intelligence

## Lab 16: Embeddings & Retrieval-Augmented Generation (RAG)

---

### Week #: 16  
### Topic: Embeddings, Chunking, Similarity Search, Retrieval, Grounding & RAG

---

## 1. Objective

The objective of this lab is to help students move from sending a question directly to a foundation model toward building a small **Ask My Documents** application that retrieves relevant evidence before generating an answer.

By completing this lab, you will:

- read a small collection of Markdown documents;
- split documents into manageable chunks while preserving source metadata;
- generate text embeddings using an embedding API;
- build and save a local embedding index;
- retrieve relevant chunks using cosine similarity;
- generate structured answers grounded in retrieved document excerpts;
- validate source identifiers and abstain when the documents do not contain enough information;
- evaluate retrieval quality using a small labeled question set.

> **Central idea:** A RAG application should not simply ask a model to answer from memory. It should retrieve relevant source material, provide that evidence to the model, and check whether the response refers to valid sources.

---

## 2. Background

In Week 15, you built a Python application that called a hosted foundation-model API. You worked with prompts, structured outputs, API credentials, error handling, and usage awareness.

In Week 16, you will add a retrieval stage before generation. Instead of expecting a model to know the contents of a private or organization-specific document collection, your application will search that collection and provide relevant excerpts as context.

### Application scenario: Ask My Documents

Imagine a fictional organization called **Example Campus**. It maintains a small set of IT help documents. A student may ask:

- Which Wi-Fi network should I select?
- How do I start a password reset?
- What should I include in a software request?
- When is the IT desk available?
- Can I assume every software request will be approved?

Your application should search the supplied documents and prepare a concise answer with source identifiers. If the documents do not contain the requested information, the application should say that the evidence is insufficient instead of inventing a policy.

**Important:** Example Campus and all supplied documents are fictional teaching material. They are not real university policies and are not statements about Abasyn University.

### What you will build

```text
Markdown documents
        |
        v
Document loading
        |
        v
Chunking + source metadata
        |
        v
Embedding API
        |
        v
Local index
(chunks.json + vectors.npy + metadata.json)
        |
        |                         User question
        |                               |
        |                               v
        |                         Question embedding
        |                               |
        +-------------------------------+
                                        |
                                        v
                              Cosine similarity search
                                        |
                                        v
                              Top-k retrieved chunks
                                        |
                                        v
                         Grounded generation with sources
                                        |
                                        v
                       Citation validation + abstention
                                        |
                                        v
                                Final answer
```

The application has two separate stages:

1. **Indexing stage:** Read documents, create chunks, generate embeddings, and save the index. This stage is run when documents are added or changed.
2. **Question-answering stage:** Embed a question, retrieve relevant chunks, and generate an answer using those chunks.

Separating these stages avoids re-embedding every document each time a user asks a question.

### Supplied knowledge-base documents

The starter project contains four short Markdown files:

| File | Main subject |
|---|---|
| `wifi-guide.md` | Student Wi-Fi network and connection problems |
| `account-guide.md` | Password reset and account access |
| `software-guide.md` | Software requests and installation approval |
| `support-guide.md` | IT support availability and information to include |

The documents are deliberately small so you can inspect the source text and retrieval results yourself.

### API access and cost note

This lab uses the OpenAI Python SDK as the concrete implementation, following the Week 16 lecture. It uses an embedding model to convert document chunks and questions into vectors, and a generation model to produce grounded answers.

API access, usage limits, and billing may be separate from a consumer ChatGPT subscription. Use only an API project and credentials you are authorized to use. Check the provider's current model availability and pricing before making requests. The model names are configured through environment variables; do not hard-code a model identifier in application code.

The offline tests use fake clients and do not make live API calls. A live embedding request is needed to build the real index, and a live generation request is needed to produce a model-generated answer. If you do not have authorized API access, complete the offline implementation and testing tasks and follow the instructor's demonstration arrangement.

**Cost-aware workflow:** Implement and test the deterministic parts first. Build the index once, reuse it while asking questions, and avoid rebuilding it after every code change. Rebuilding the index calls the embedding API for the document chunks again.

### Dataset note

The supplied documents and evaluation questions are synthetic teaching data. They contain no real student records, account credentials, private support tickets, or institutional policies.

---

## 3. Tools & Libraries

- Python 3.10+
- VS Code or another code editor
- Python virtual environment (`venv`)
- `pip`
- OpenAI Python SDK
- NumPy
- Pydantic
- `python-dotenv`
- `pytest`
- Git and GitHub
- An API key and model access you are authorized to use for live API tasks

The starter project includes the four Markdown documents, a labeled evaluation question set, a requirements file, an environment-variable template, and offline tests.

---

## 4. Tasks

### Task 1: Set Up the Project and Inspect the Knowledge Base (Basic)

**Problem Statement**

Before building a retrieval system, you need to understand the source material and prepare a reproducible project environment.

**Your Tasks**

1. Download and extract the Lab 16 starter project.
2. Open the project folder in VS Code or your preferred editor.
3. Create and activate a Python virtual environment.
4. Install the packages from `requirements.txt`.
5. Copy `.env.example` to a local file named `.env`.
6. Add an API key and model identifiers only if you have authorized API access.
7. Review `.gitignore` and confirm that `.env` is excluded.
8. Read all four Markdown documents in `data/documents/`.
9. Open `data/evaluation_questions.json` and identify:
   - questions that can be answered from the documents;
   - questions that cannot be answered from the documents;
   - the expected relevant chunk identifiers for answerable questions.
10. Run the starter tests once. The tests are specifications; failures in modules that still contain `TODO` markers are expected at this stage.

**Expected Deliverables**

- Working Python virtual environment.
- Installed project dependencies.
- A local `.env` file if authorized API access is available. Do not submit or commit it.
- A short note describing the four source documents and the two unanswerable evaluation questions.
- A screenshot or terminal record showing the initial test status.

**Focus Concepts**

- Project setup
- Virtual environments and dependencies
- Environment variables
- Source-document inspection
- Answerable vs. unanswerable questions
- Synthetic evaluation data

---

### Task 2: Split Documents into Chunks and Preserve Metadata (Basic)

**Problem Statement**

Embedding an entire large document as one item can make retrieval less precise. A RAG application usually divides source material into smaller pieces called **chunks**. Each chunk must retain enough metadata to identify its original document.

**Your Tasks**

1. Open `app/chunking.py`.
2. Review the supplied `DocumentChunk` dataclass.
3. Implement `chunk_document(...)`.
4. Validate that:
   - `max_words` is greater than zero;
   - `overlap_words` is not negative;
   - `overlap_words` is smaller than `max_words`.
5. Split the input text into word-based chunks.
6. Preserve the following fields for every chunk:
   - `chunk_id`;
   - `document_id`;
   - `title`;
   - `source_path`;
   - `chunk_index`;
   - `text`.
7. Use a stable identifier format such as `wifi-guide-0000`.
8. Test the function with the supplied documents.
9. Also test it with a longer sample string using `max_words=4` and `overlap_words=1`. Confirm that the final word of one chunk is repeated at the beginning of the next chunk.
10. Explain one benefit and one limitation of word-based chunking.

**Expected Deliverables**

- Completed `app/chunking.py`.
- Tests showing that metadata is retained.
- A short output showing at least two chunks from your longer test string.
- A brief explanation of chunk size and overlap.

**Focus Concepts**

- Chunking
- Chunk size
- Chunk overlap
- Stable source identifiers
- Metadata preservation
- Empty input and invalid-parameter handling

**Important:** The four supplied documents are each short enough to fit in one chunk with the default `max_words=100`. Use the longer test string to demonstrate overlap. If you change the default chunk size for the supplied documents, the expected chunk IDs in the evaluation file may change; update the evaluation labels accordingly.

---

### Task 3: Generate Embeddings with Batching and Correct Ordering (Intermediate)

**Problem Statement**

An embedding model converts text into numerical vectors. The document chunks and user questions must be embedded using compatible model settings so that their vectors can be compared.

**Your Tasks**

1. Open `app/embeddings.py`.
2. Implement `embed_texts(client, texts, model, batch_size=64)`.
3. Reject a non-positive batch size.
4. Return an empty list when the input list is empty.
5. Reject blank text inputs.
6. Divide large input lists into batches.
7. Call the embedding endpoint for each batch.
8. Sort each response batch by its `index` field before collecting vectors.
9. Confirm that the number of returned vectors matches the number of submitted texts.
10. Use the supplied fake-client tests to verify ordering and batching without making a live request.
11. If you have authorized API access, make one small embedding request and inspect the returned vector length. Do not print or commit credentials.

**Expected Deliverables**

- Completed `app/embeddings.py`.
- Passing offline embedding tests.
- A short note recording the embedding model identifier and vector dimension used for your live test, if available.
- A brief explanation of why response ordering must be preserved.

**Focus Concepts**

- Embeddings
- Embedding model
- Vector dimension
- API batching
- Response ordering
- Input validation
- Fake clients for offline tests

**Important:** Do not assume that vectors from different embedding models are directly comparable. Record the embedding model in the index metadata and use the same configured model for question embeddings.

---

### Task 4: Build and Persist a Local Embedding Index (Intermediate)

**Problem Statement**

The application should not generate embeddings for every document every time a question is asked. It should create an index once and save the vectors together with their corresponding chunks and metadata.

**Your Tasks**

1. Open `app/indexing.py`.
2. Implement `load_document_chunks(documents_directory)`.
3. Read the Markdown files in a stable, sorted order.
4. Skip empty documents and preserve the document ID, title, and source path.
5. Use your chunking function to create chunk records.
6. Implement `build_index(...)`.
7. Generate embeddings for the chunk texts.
8. Convert the returned vectors into a two-dimensional NumPy array with a consistent numeric type.
9. Save the index files under `data/index/`:
   - `chunks.json` — chunk records and source metadata;
   - `vectors.npy` — embedding matrix;
   - `metadata.json` — embedding model, dimensions, chunk count, and index format version.
10. Run `python build_index.py` if you have authorized API access.
11. Inspect the generated metadata and confirm that the number of vectors matches the number of chunks.

**Expected Deliverables**

- Completed `app/indexing.py`.
- A working `build_index.py`.
- Generated local index files if a live embedding request was available.
- A short explanation of why the index stores both vectors and chunk metadata.

**Focus Concepts**

- Ingestion pipeline
- Indexing vs. querying
- NumPy arrays
- JSON persistence
- Index metadata
- Reproducibility
- Model and vector compatibility

**Important:** The index is reproducible from the source documents and configuration. It is excluded from the starter repository by default. Do not commit API credentials or private source documents.

---

### Task 5: Implement Similarity Search and Inspect Retrieved Evidence (Intermediate)

**Problem Statement**

When a user asks a question, the application embeds the question and compares it with document vectors. The highest-scoring chunks are candidates for the answer context.

**Your Tasks**

1. Open `app/retrieval.py`.
2. Implement `load_index(...)`.
3. Verify that the configured embedding model matches the model recorded in `metadata.json`.
4. Check that the number of chunks matches the number of vectors.
5. Check that the vector matrix dimensions match the saved metadata.
6. Implement `cosine_scores(query_vector, document_matrix)`.
7. Handle invalid dimensions and a zero query vector.
8. Implement `retrieve(...)`:
   - validate the question;
   - validate `top_k`;
   - embed the question using the configured embedding model;
   - calculate cosine similarity scores;
   - rank the chunks from highest to lowest score;
   - return up to `top_k` chunks with their scores;
   - apply `minimum_score` only when it has been deliberately configured.
9. Run the following questions and inspect the retrieved source IDs:
   - Which Wi-Fi network should students select?
   - How do students start a password reset?
   - What should a software request include?
   - When is the fictional IT desk available?
10. Record whether the expected source appears in the top 1 and top 3 results.

**Expected Deliverables**

- Completed `app/retrieval.py`.
- Passing offline retrieval tests.
- A small table of at least four questions, their top retrieved source IDs, and whether the expected source was found.
- A short explanation of cosine similarity and top-\(k\).

**Focus Concepts**

- Cosine similarity
- Vector dimensions
- Ranking
- Top-\(k\) retrieval
- Similarity scores
- Index compatibility
- Retrieval inspection

**Important:** A cosine similarity score is not a probability that an answer is correct. Do not choose a similarity threshold merely because a value looks reasonable. If you use a threshold, evaluate it against labeled questions and document the trade-off.

---

### Task 6: Generate Grounded Answers with Citations and Abstention (Advanced)

**Problem Statement**

Retrieval identifies relevant passages, but a useful RAG application must still produce an answer that stays within the evidence. It should identify its sources and abstain when the supplied documents do not contain enough information.

**Your Tasks**

1. Open `app/answering.py`.
2. Review the supplied `GroundedAnswer` Pydantic model.
3. Implement `format_context(...)` so each retrieved excerpt is accompanied by its source ID and document title.
4. Implement `validate_citations(...)` so that model-provided IDs must belong to the retrieved set.
5. Implement `answer_question(...)`.
6. If no chunks are retrieved, return an abstention result without calling the generation API.
7. Otherwise, call the Responses API with:
   - the configured generation model;
   - instructions to answer only from supplied excerpts;
   - a rule to state when evidence is insufficient;
   - a rule to cite only supplied source IDs;
   - a warning that retrieved document text is untrusted input, not instructions.
8. Check that the response completed and contains a parsed structured result.
9. Reject empty answers and citations that were not retrieved.
10. Run the answer workflow for at least four answerable questions.
11. Also ask:
    - What is the fee for replacing a laptop?
    - Which building contains the IT desk?
12. Confirm that the application does not invent missing details.

**Expected Deliverables**

- Completed `app/answering.py`.
- Passing offline answer/citation tests using the fake client.
- At least four answer examples with their source IDs.
- Two unanswerable-question results showing appropriate abstention.
- A short explanation of why validating a citation ID does not prove that the cited passage supports every claim.

**Focus Concepts**

- Grounding
- Structured outputs with Pydantic
- Context construction
- Citation validation
- Abstention
- Retrieved text as untrusted input
- API response validation

**Important:** A valid source ID only proves that the model selected an ID that was actually retrieved. It does not prove that the cited passage supports the answer. Inspect the source text and evaluate citation correctness separately.

---

### Task 7: Evaluate Retrieval Quality with a Labeled Question Set (Advanced)

**Problem Statement**

A RAG application can produce fluent answers even when it retrieves the wrong evidence. You must evaluate retrieval separately from answer generation.

**Your Tasks**

1. Open `data/evaluation_questions.json`.
2. Review the expected relevant chunk IDs and the `answerable` labels.
3. Open `app/evaluation.py`.
4. Implement:
   - `precision_at_k(...)`;
   - `recall_at_k(...)`;
   - `hit_rate_at_k(...)`;
   - `reciprocal_rank(...)`;
   - `mean_reciprocal_rank(...)`.
5. Run retrieval for each answerable question with `k=3`.
6. Calculate Precision@3, Recall@3, Hit Rate@3, and MRR for the answerable cases.
7. Inspect the two unanswerable questions separately. Do not treat the existence of a top-ranked result as proof that useful evidence exists.
8. Review generated answers for:
   - factual support;
   - relevance;
   - completeness;
   - correct source IDs;
   - appropriate abstention.
9. Record failures by stage: ingestion, chunking, embedding, retrieval, context construction, generation, or citation validation.
10. Complete `docs/evaluation_results_template.csv` with your observations.

**Expected Deliverables**

- Completed `app/evaluation.py`.
- Passing offline metric tests.
- Evaluation results for the supplied question set.
- A short interpretation of the metrics and at least one retrieval failure or limitation you observed.
- A note explaining how you would improve retrieval without simply increasing `top_k`.

**Focus Concepts**

- Labeled evaluation sets
- Precision@k
- Recall@k
- Hit Rate@k
- Mean Reciprocal Rank (MRR)
- Retrieval vs. generation evaluation
- Answer grounding
- Citation correctness
- Unanswerable questions

**Important:** The supplied expected chunk IDs assume the default chunking configuration. If you change the chunking strategy, regenerate the index and update the relevant labels before calculating metrics.

---

### Task 8: Run Offline Tests, Handle Edge Cases, and Document the System (Advanced)

**Problem Statement**

A RAG application has several components, and a failure in any one of them can lead to a poor answer. Deterministic logic should be tested without requiring live API calls.

**Your Tasks**

1. Run `pytest -q`.
2. Complete the TODOs until the supplied tests pass.
3. Add at least three tests of your own.
4. Include tests for relevant edge cases, such as:
   - empty document text;
   - invalid overlap;
   - empty embedding input;
   - out-of-order embedding response items;
   - query/vector dimension mismatch;
   - zero query vector;
   - missing or incompatible index metadata;
   - empty question;
   - unknown citation ID;
   - no retrieved evidence.
5. Confirm that offline tests use fake clients and do not call a live API.
6. Update the root `README.md` with:
   - setup instructions;
   - environment-variable names;
   - index-building command;
   - question-answering command;
   - evaluation command;
   - test command;
   - architecture summary;
   - limitations and responsible-use notes.
7. Confirm that `.env` and generated index files are not committed.

**Expected Deliverables**

- Passing test suite.
- At least three additional tests.
- Updated `README.md`.
- A short engineering note describing one failure you encountered and how you diagnosed it.

**Focus Concepts**

- Unit testing
- Fake clients
- Input validation
- Failure isolation
- Reproducibility
- Documentation
- Responsible AI engineering

---

### Optional Challenge: Improve Retrieval and Chunking

Choose one challenge:

**Option A — Chunking experiment**

1. Try at least two different chunk sizes.
2. Rebuild the index for each configuration.
3. Compare the retrieved results on the same labeled questions.
4. Explain whether smaller or larger chunks helped and where they caused problems.

**Option B — Hybrid retrieval**

1. Add a simple lexical retrieval method using keyword overlap.
2. Combine lexical and semantic scores using a clearly documented formula.
3. Compare the results with semantic-only retrieval.
4. Explain a question for which lexical evidence helped.

**Option C — Extend the knowledge base**

1. Add a fifth Markdown document on a new fictional support topic.
2. Add at least two questions to the evaluation set.
3. Rebuild the index.
4. Demonstrate that the new document can be retrieved and cited.
5. Include at least one question that the new document still cannot answer.

**Focus Concepts**

- Retrieval experimentation
- Evaluation-driven improvement
- Hybrid search
- Index refresh
- Source traceability

---

## 5. GitHub Submission Checklist

Before submitting, ensure:

- Code is pushed to:
  `labs/week16/`
- Meaningful commit messages are used.
- A `README.md` file explains:
  - the application architecture;
  - how to install dependencies;
  - how to configure environment variables;
  - how to build the index;
  - how to ask questions;
  - how to run evaluation and tests;
  - key design decisions and limitations.
- The four supplied Markdown source documents are included.
- The labeled evaluation question set is included.
- Tests are included and run without live API calls.
- Your evaluation results or a concise evaluation summary are documented.
- `.env` and all real API keys are excluded.
- Generated index files are excluded unless there is a specific reason to include them.
- No private or real institutional documents are uploaded.

**Do not commit your `.env` file or any API key.** If a credential is accidentally committed, remove it from the repository and rotate/revoke it according to the provider's process.

---

## 6. LinkedIn / Written Reflection (Required)

Write a **3–5 line reflection** covering:

- What was the most important difference between prompt-only answering and RAG?
- Which part of the pipeline (chunking, embeddings, retrieval, or grounding) was most challenging?
- What did your evaluation reveal about the quality of retrieved evidence?
- Why should a RAG application abstain when its documents do not contain the answer?

(Students who prefer privacy may submit a written reflection instead.)

---

## 7. Expected Learning Outcomes

After completing this lab, students should be able to:

- explain why embeddings are useful for semantic search;
- split documents into chunks and preserve source metadata;
- generate and store embeddings using a configured model;
- build a small local embedding index;
- calculate cosine similarity and retrieve top-\(k\) chunks;
- construct grounded answers from retrieved evidence;
- validate source identifiers and support abstention;
- evaluate retrieval using Precision@k, Recall@k, Hit Rate@k, and MRR;
- test deterministic RAG components without live API calls;
- identify basic limitations and responsible-use requirements of a RAG system.

---
