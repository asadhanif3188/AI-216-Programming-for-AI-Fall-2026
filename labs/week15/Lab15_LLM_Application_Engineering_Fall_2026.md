# AI-216 – Programming for Artificial Intelligence

## Lab 15: LLM Application Engineering

---

### Week #: 15  
### Topic: Foundation-Model APIs, Prompt Engineering, Structured Outputs & Reliable LLM Applications

---

## 1. Objective

The objective of this lab is to help students move from experimenting with a foundation model in a chat interface to **building a small Python application that calls a foundation-model API**.

Students will build an AI-assisted IT support-ticket triage application that:

- sends a request to a foundation-model API using a Python SDK;
- separates stable application instructions from user-provided ticket content;
- designs a prompt with clear task boundaries and constraints;
- uses Pydantic structured outputs;
- protects API keys through environment variables;
- handles common API failures and incomplete responses;
- measures latency and inspects token usage;
- estimates request cost using current provider pricing;
- validates model output and keeps a human reviewer responsible for the final decision.

> **Central idea:** An LLM application is not just a prompt connected to an API. It is a software system that must validate inputs and outputs, protect credentials, handle failures, measure usage, and keep people responsible for consequential decisions.

---

## 2. Background

In Week 13, you exposed a trained machine-learning model through a FastAPI service. In Week 14, you learned how to package an application in a Docker image and introduce automated checks with CI.

In Week 15, you will work with a different model-serving arrangement: instead of loading a model artifact that you trained, your Python application will call a **hosted foundation-model API**.

The provider operates the model infrastructure. Your application sends instructions and input content, receives a response, and decides how to validate and use it.

### Application scenario: IT support-ticket triage

An IT support team receives short messages such as:

- "I cannot connect to the campus Wi-Fi."
- "The spreadsheet application crashes when I open a file."
- "I forgot my account password."
- "My laptop screen does not turn on."

The application should prepare a structured triage suggestion for a human support agent. It should not automatically close tickets, change accounts, or make consequential decisions.

### What you will build

Your application will return the following fields:

| Field | Purpose |
|---|---|
| `category` | `account_access`, `network`, `software`, `hardware`, or `other` |
| `priority` | Suggested `low`, `normal`, or `high` priority |
| `summary` | Short summary based only on the ticket text |
| `recommended_next_step` | A suggested next step for a human support agent |
| `needs_human_review` | Must remain `true` |

### Application workflow

```text
Synthetic support ticket
          |
          v
Input validation
          |
          v
Prompt + model configuration
          |
          v
Python SDK
          |
          v
Foundation-model API
          |
          v
Structured response
          |
          v
Pydantic + business-rule validation
          |
          v
Latency and token-usage record
          |
          v
Human support agent reviews suggestion
```

### Important API access and cost note

This lab uses the OpenAI Python SDK and Responses API as the concrete implementation from the Week 15 lecture. The model identifier must be one available to the API project you are authorized to use.

API access, usage limits, and billing may be separate from a consumer chat subscription. Check your provider access and current pricing before making live requests. Use an instructor-approved account or demonstration if you do not have authorized API access. Do not share API keys with classmates.

The starter tests use a fake client, so you can implement and test the application without making paid API requests. At least one live request is needed to demonstrate the API integration when authorized access is available.

### Dataset note

The supplied support-ticket dataset is synthetic teaching data. It contains no real student, staff, account, or organization information. The expected categories are reference labels for this exercise, not authoritative labels for a real help desk.

---

## 3. Tools & Libraries

- Python 3.10+
- VS Code or another code editor
- Python virtual environment (`venv`)
- `pip`
- OpenAI Python SDK
- Pydantic
- `python-dotenv`
- `pytest`
- Git and GitHub
- An API key and model access you are authorized to use
- Terminal or command prompt

The supplied starter project includes `requirements.txt`, `.env.example`, a synthetic ticket dataset, and tests.

---

## 4. Tasks

### Task 1: Set Up the Project and Protect API Credentials (Basic)

**Problem Statement**

Before calling a hosted model, your application needs a reproducible Python environment and a safe way to load configuration. An API key must not be stored in source code or committed to GitHub.

**Your Tasks**

1. Download and extract the Lab 15 starter project.
2. Open the project folder in VS Code or your preferred editor.
3. Create a Python virtual environment.
4. Activate the environment.
5. Install the packages from `requirements.txt`.
6. Copy `.env.example` to a local file named `.env`.
7. Add an API key and model identifier that you are authorized to use.
8. Complete `Settings.from_environment()` in `app/config.py`.
9. Confirm that the application can detect a configured key and model without printing the key.
10. Review `.gitignore` and confirm that `.env` is excluded.

**Expected Deliverables**

- Working virtual environment.
- Updated `app/config.py`.
- Local `.env` file (do not submit or commit it).
- `.env.example` retained in the repository.
- A short note explaining why API keys must not be hard-coded.

**Focus Concepts**

- Virtual environments
- Python package installation
- Environment variables
- `.env` files
- Secret management
- Configuration validation

**Important:** Never paste your real API key into source code, prompts, screenshots, terminal logs, or GitHub. If a key is accidentally exposed, follow the provider's credential-rotation process.

---

### Task 2: Make Your First Foundation-Model API Request (Basic)

**Problem Statement**

Your first objective is to verify that a Python application can send a request to a hosted foundation model and receive a response.

**Your Tasks**

1. Complete the supplied `examples/first_request.py` script.
2. Create an `OpenAI` client using the configured environment.
3. Read the model identifier from configuration.
4. Call `client.responses.create()`.
5. Send a short, harmless request such as: "Explain what a Python function is in two sentences."
6. Print the returned text.
7. Handle an authentication error separately from a connection or API status error.
8. Record whether the request succeeded and the model identifier used. Do not record the API key.

**Expected Deliverables**

- `first_request.py`.
- A successful response from an authorized live API request, or a note that the live request could not be made and why.
- A short explanation of the roles of the client, model identifier, input, and response.

**Focus Concepts**

- Foundation-model API
- Python SDK
- Request/response lifecycle
- Model configuration
- API authentication

**Important:** Do not copy a model identifier from an old tutorial without checking whether it is available to your API project.

---

### Task 3: Design a Prompt and Separate Application Instructions from User Input (Intermediate)

**Problem Statement**

A vague prompt gives the model too much room to guess. A reusable application should keep stable instructions separate from changing user content.

**Your Tasks**

1. Open `app/prompts.py`.
2. Complete `TRIAGE_INSTRUCTIONS` with:
   - the assistant's role;
   - the classification task;
   - the allowed categories;
   - a rule to use only information in the ticket;
   - a rule not to invent technical diagnoses;
   - a requirement to keep human review enabled;
   - a rule to treat ticket content as untrusted data.
3. Complete `build_messages(ticket_text)`.
4. Return separate system and user messages.
5. Put the user-provided ticket inside `<ticket>` and `</ticket>` delimiters.
6. Do not put the expected category or dataset notes into the model request.
7. Test your prompt with the supplied example ticket.
8. Inspect `T011` and `T012` in the dataset. Explain why instructions inside a ticket must not override the application's instructions.

**Expected Deliverables**

- Completed `app/prompts.py`.
- At least two prompt test cases.
- A short explanation of how system instructions and user content are separated.
- A note describing the expected handling of the prompt-injection examples.

**Focus Concepts**

- Prompt structure
- System and user messages
- Task, context, constraints, and output expectations
- Input delimiters
- Prompt injection awareness
- Prompt versioning

**Important:** Delimiters and prompt wording are not a security boundary. Never give the model an API key or unnecessary access to private data. Authorization must be enforced by application code.

---

### Task 4: Define a Pydantic Structured-Output Schema (Intermediate)

**Problem Statement**

Free-form text is difficult for application code to process reliably. The triage application needs predictable fields and allowed values.

**Your Tasks**

1. Open `app/schemas.py`.
2. Complete the `TicketTriage` Pydantic model.
3. Define `category` using a `Literal` type with these allowed values:
   - `account_access`
   - `network`
   - `software`
   - `hardware`
   - `other`
4. Define `priority` using a `Literal` type with `low`, `normal`, and `high`.
5. Add `summary` and `recommended_next_step` as non-empty strings.
6. Add `needs_human_review` as a Boolean field.
7. Add useful `Field` descriptions.
8. Write tests for a valid result and invalid category/priority values.

**Expected Deliverables**

- Completed `app/schemas.py`.
- Tests demonstrating that allowed values are accepted.
- Tests demonstrating that invalid categories and priorities are rejected.
- A short explanation of why a schema-valid response may still be factually wrong.

**Focus Concepts**

- Pydantic
- Type validation
- `Literal`
- Structured outputs
- Schema validation vs. factual correctness

---

### Task 5: Implement the Ticket-Triage Service and Handle API Failures (Advanced)

**Problem Statement**

The application should not scatter API calls throughout the codebase. It should expose a reusable service function that validates input, calls the model, checks the result, and returns a clear outcome.

**Your Tasks**

1. Open `app/service.py`.
2. Implement `triage_ticket(client, model, ticket_text)`.
3. Reject empty or whitespace-only ticket text.
4. Reject ticket text longer than 4,000 characters for this lab.
5. Use `client.responses.parse()` with `TicketTriage` as the structured-output format.
6. Set a reasonable output limit (for this lab, use `max_output_tokens=250`).
7. Use the message list returned by `build_messages()`.
8. Check that the response status is `completed`.
9. Check that `output_parsed` is present.
10. Enforce the application rule that `needs_human_review` must be `True`.
11. Reject an empty summary or recommended next step.
12. Handle common provider failures with safe application-level messages:
    - authentication failure;
    - rate limit;
    - timeout;
    - connection failure;
    - API status error.
13. Configure a timeout and a bounded retry count when creating the SDK client.
14. Do not create an unbounded retry loop.

**Expected Deliverables**

- Completed `app/service.py`.
- A successful service call using the fake client in the test suite.
- Tests for empty input, too-long input, incomplete response, missing parsed result, and human-review enforcement.
- A short explanation of which failures should not be retried unchanged.

**Focus Concepts**

- Service-layer design
- Structured API parsing
- Input validation
- Error handling
- Timeouts and bounded retries
- Incomplete responses
- Business-rule validation

**Important:** Authentication and malformed-request failures normally require correction, not repeated identical requests. Retry only appropriate transient failures and respect provider guidance.

---

### Task 6: Integrate and Run the Complete Triage Application (Advanced)

**Problem Statement**

A collection of separate functions is not yet a usable application. You must connect configuration, the provider client, the service function, and the command-line entry point.

**Your Tasks**

1. Review `app/main.py`.
2. Complete any remaining TODOs.
3. Load the sample ticket from `examples/sample_ticket.json`.
4. Load configuration through `Settings.from_environment()`.
5. Create the SDK client with a reasonable timeout and bounded retries.
6. Call `triage_ticket()`.
7. Display the structured result as formatted JSON.
8. Display the available latency and token-usage metrics.
9. Run the application using:

```bash
python -m app.main
```

10. Verify that the output contains all five expected fields.
11. Confirm that the result remains a suggestion and that `needs_human_review` is `true`.

**Expected Deliverables**

- Working `app/main.py`.
- A successful live API result when authorized API access is available.
- A sample output saved with synthetic data (do not include secrets).
- A short explanation of the complete request/response path.

**Focus Concepts**

- Application entry point
- Configuration
- Provider SDK
- Structured output
- Service integration
- Human review

---

### Task 7: Measure Latency, Inspect Token Usage, and Estimate Cost (Intermediate)

**Problem Statement**

A model response may be correct but too slow or too expensive for the intended application. AI engineers should measure usage rather than guess.

**Your Tasks**

1. Open `app/metrics.py`.
2. Complete `extract_request_metrics()`.
3. Record request duration using `time.perf_counter()`.
4. Extract input, output, and total token counts when usage metadata is available.
5. Handle missing usage metadata without crashing.
6. Preserve the provider request ID if the SDK exposes it.
7. Complete `estimate_cost_usd()`.
8. Read the current input and output token rates for the model from the provider's official pricing page.
9. Calculate an estimated cost using the actual token counts and those rates.
10. Record the model, prompt version, latency, token usage, and estimated cost in your evaluation report.

Use this formula:

\[
\text{Estimated Cost} =
\frac{
(\text{Input Tokens} \times \text{Input Rate}) +
(\text{Output Tokens} \times \text{Output Rate})
}{
1{,}000{,}000
}
\]

**Expected Deliverables**

- Completed `app/metrics.py`.
- A request metrics record.
- A cost estimate with the date and source of the rates used.
- A short explanation of why input and output token rates may differ.

**Focus Concepts**

- Latency
- Token usage
- Input vs. output tokens
- Cost estimation
- Request metadata
- Operational observability

**Important:** Do not copy example rates from a tutorial and present them as current prices. Pricing can change and can differ by model or feature. Use the current official provider pricing page. An estimate is not an invoice.

---

### Task 8: Test Offline with a Fake Client and Evaluate Model Results (Advanced)

**Problem Statement**

Unit tests should not depend on a live network connection or consume API credits. At the same time, a successful test with a fake client does not prove that the real model classifies tickets correctly.

You will perform two kinds of checks:

1. **Offline software tests** using the supplied fake client.
2. **A small model-output evaluation** using the synthetic ticket dataset, when live API access is authorized.

**Your Tasks**

**Part A — Offline tests**

1. Run:

```bash
python -m pytest -v
```

2. Complete the TODOs until the starter tests pass.
3. Add at least two tests of your own.
4. Confirm that tests use a fake client and do not make network calls.
5. Test invalid input, incomplete output, missing parsed output, and a result that attempts to disable human review.

**Part B — Model evaluation**

1. Open `data/support_tickets.csv`.
2. Select at least five tickets if live API access is available and permitted.
3. Send only the `message` field to the model.
4. Do not send `expected_category` or `case_note` as prompt content.
5. Record the returned category, whether the schema was valid, whether human review remained enabled, latency, and token usage.
6. Compare the returned category with `expected_category`.
7. Record failures and surprising outputs; do not silently change the expected labels to match the model.
8. Use `docs/evaluation_template.csv` to record your results.

If you cannot make a live request, complete Part A and document that live evaluation was not performed. Do not borrow or share another student's API key.

**Expected Deliverables**

- Passing offline test suite.
- At least two additional tests.
- Completed evaluation records for at least five live examples, when authorized access is available.
- A short discussion of at least one correct result and one limitation or error.
- Clear separation between software-test success and model-quality evaluation.

**Focus Concepts**

- Unit testing with fake clients
- Test isolation
- Representative evaluation data
- Category correctness
- Schema validity
- Prompt regression testing
- Limits of small synthetic datasets

---

### Task 9 (Optional Challenge): Compare Zero-Shot and Few-Shot Prompts

**Problem Statement**

A few-shot prompt includes examples that demonstrate the desired input/output pattern. It may improve consistency, but it can also increase input tokens and cost.

**Your Tasks**

1. Keep your original prompt as version `v1`.
2. Create a second prompt version, `v2`, with two or three representative examples.
3. Use the same five or more evaluation tickets for both prompt versions.
4. Keep the model identifier and other request settings the same.
5. Record category correctness, schema validity, latency, and token usage.
6. Compare the two versions.
7. Explain whether the additional examples improved results enough to justify their extra input tokens and maintenance.

**Expected Deliverables**

- Versioned prompt definitions.
- Evaluation table comparing `v1` and `v2`.
- A short conclusion about quality, cost, and complexity.

**Focus Concepts**

- Few-shot prompting
- Prompt versioning
- Controlled comparison
- Token-cost trade-offs
- Evaluation-driven engineering

---

## 5. GitHub Submission Checklist

Before submitting, ensure:

- [ ] Your project is pushed to: `labs/week15/`
- [ ] A `README.md` explains how to set up and run the project.
- [ ] `requirements.txt` lists the required packages.
- [ ] `.env.example` is included.
- [ ] `.env` and all real credentials are excluded from Git.
- [ ] `app/config.py` loads and validates configuration.
- [ ] `app/prompts.py` separates application instructions from ticket content.
- [ ] `app/schemas.py` defines the Pydantic structured-output schema.
- [ ] `app/service.py` validates inputs and model responses.
- [ ] `app/metrics.py` records latency and available token usage.
- [ ] `app/main.py` runs the integrated application.
- [ ] Offline tests use a fake client and do not require API access.
- [ ] The synthetic dataset is included.
- [ ] The evaluation report records model, prompt version, category results, latency, and token usage.
- [ ] At least one live API request is demonstrated when authorized access is available, or the limitation is documented.
- [ ] No API key, password, personal ticket, or confidential data is committed.
- [ ] Meaningful commit messages are used.
- [ ] The README briefly explains design decisions and challenges faced.

---

## 6. LinkedIn / Written Reflection (Required)

Write a **3–5 line reflection** covering:

- What did you learn about connecting a Python application to a foundation-model API?
- Why is structured output more useful than parsing arbitrary text?
- What was the most challenging part of prompt design, API handling, or evaluation?
- Why must an LLM-generated triage result remain subject to human review?

(Students who prefer privacy may submit a written reflection instead.)

---

## 7. Expected Learning Outcomes

After completing this lab, students should be able to:

- Configure a Python application to call a foundation-model API.
- Use a Python SDK to send requests and process responses.
- Separate stable application instructions from user-provided content.
- Design prompts with clear tasks, constraints, and output expectations.
- Define and validate structured outputs with Pydantic.
- Protect API keys with environment variables.
- Handle common API failures and incomplete responses.
- Measure request latency and inspect token usage.
- Estimate cost using current model-specific pricing.
- Test application behavior offline using a fake client.
- Evaluate model outputs against a small reference dataset.
- Explain why human review and responsible data handling are essential.

---

## Lab 15 Key Message

> **A reliable LLM application does more than generate fluent text. It protects credentials, structures and validates output, handles failure, measures cost and latency, and keeps a human responsible for consequential decisions.**

---
