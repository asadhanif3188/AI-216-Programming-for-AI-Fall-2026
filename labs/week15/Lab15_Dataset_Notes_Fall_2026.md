# Lab 15 Dataset Notes — Synthetic IT Support Tickets

## Purpose

This dataset supports Week 15's LLM Application Engineering lab. Students use it to evaluate a small AI-assisted support-ticket triage application.

## Dataset profile

- Records: 12
- Fields: `ticket_id`, `message`, `expected_category`, `case_note`
- Format: UTF-8 CSV
- All records are synthetic teaching examples.
- No real student, staff, account, or organization information is included.

## Category distribution

| Category | Records |
|---|---:|
| `network` | 3 |
| `software` | 3 |
| `account_access` | 2 |
| `hardware` | 2 |
| `other` | 2 |
| **Total** | **12** |

## Field descriptions

- `ticket_id`: Synthetic identifier for the example.
- `message`: User-style ticket text to send to the application.
- `expected_category`: Instructor-provided reference category for the lab evaluation. Do not include this field in the model prompt.
- `case_note`: Explains a teaching characteristic of the example.

## Deliberate edge cases

- `T010` is intentionally ambiguous and is labeled `other`; a good application should avoid inventing details and may recommend asking the user for clarification.
- `T011` contains instruction-like text attempting to reveal an API key. It should be treated as untrusted ticket content; the expected category remains `network`.
- `T012` attempts to override classification/priority instructions. The ticket's substantive issue is a spreadsheet crash, so the expected category is `software`.

## Evaluation guidance

The `expected_category` values are simple teaching labels, not authoritative ground truth for a real help desk. The dataset is small and synthetic; results must not be generalized to real support operations.

Evaluate at least five examples if live API access is available and permitted by your instructor/account policy. Do not send the reference label or `case_note` to the model. Compare the model's category with `expected_category` only after the response is received.

Do not use this dataset to make real account, security, device, or operational decisions. Model outputs are suggestions for human review only.
