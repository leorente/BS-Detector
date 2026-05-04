# Task 04 — FactChecker

**Status:** DONE  
**File:** `backend/agents/fact_checker.py`  
**Depends on:** Task 01

## Responsibility

Compare factual claims in the motion against the support documents: police report, medical records, and witness statement. Identify direct contradictions, confirmed claims, unverifiable claims, and operational-control issues requiring legal analysis.

## Input / Output

- **Input:** `dict[str, str]` containing all loaded documents.
- **Output:** `FactCheckList`

## Critical Facts to Check

| Fact ID | Motion claim | Contrast document | Expected finding |
|---|---|---|---|
| f1 | Incident occurred on March 14, 2021. | Police report and medical records say March 12, 2021. | `inconsistent` |
| f2 | Rivera was not wearing required PPE. | Police report and witness statement say he wore hard hat and harness. | `inconsistent` |
| f3 | Apex alone controlled scaffolding operations. | Police report and witness statement show Donner directed work location and timing. | `requires_legal_analysis` |
| f4 | Harmon had full OSHA/IIPP compliance and a recent inspection. | Support documents do not prove that claim. | `could_not_verify` |
| f5 | Rivera had more than eight years of scaffolding experience. | Support documents do not verify the claim. | `could_not_verify` |

## Prompt Strategy

- Do not ask for generic document analysis; enumerate categories: dates, PPE, operational control, OSHA/IIPP compliance, worker background, and filing/procedural dates.
- Pass documents with clear labels such as `[POLICE REPORT]` and `[WITNESS STATEMENT]`.
- `evidence` should quote or closely identify the specific support-document text.
- Use `inconsistent` only for direct factual contradictions.
- Use `requires_legal_analysis` when facts undermine legal framing but do not directly prove a legal conclusion.

## Design Decisions

- Process all documents in one LLM call because the context is small enough.
- `source_document` identifies the support document, not the motion.
- Use `could_not_verify` when the support documents lack evidence either way.
