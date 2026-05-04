# Task 20 — Reasoning Completeness

**Status:** PENDING  
**Priority:** Medium  
**Affects:** `backend/agents/citation_verifier.py`, `backend/agents/fact_checker.py`, `backend/generate_report.py`, `frontend/src/App.jsx`  
**Depends on:** Task 14

## Why This Matters

Some citation findings still show weak or empty reasoning. Even when the top scored findings have reasoning, each individual citation or fact check should be independently auditable.

The README evaluation criteria include prompt quality, confidence with reasoning, and honest uncertainty. Empty reasoning weakens all three.

## Implementation Steps

1. Add a deterministic post-processing step for citation findings:
   - If `reasoning` is empty, fill a concise fallback based on status.
   - If `status == "could_not_verify"`, explain that the case could not be verified from model knowledge or external sources.
   - If `status == "likely_fabricated"`, explain which identifiers are suspicious if available.

2. Add a deterministic post-processing step for fact checks:
   - If `reasoning` is empty, describe whether evidence contradicts, undermines, confirms, or fails to verify the claim.

3. Update frontend/static report:
   - Show reasoning by default or with an obvious expandable control.

4. Add a small eval assertion:
   - All flagged citation findings must have non-empty reasoning.
   - All flagged fact checks must have non-empty reasoning.

## Acceptance Criteria

- No flagged citation finding renders with empty reasoning.
- No flagged fact check renders with empty reasoning.
- `could_not_verify` findings explain uncertainty without implying falsity.
- Eval gates still pass.

## Test Command

```bash
docker compose exec backend python evals/run_evals.py
```
