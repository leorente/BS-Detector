# Task 14 — Structured Outputs for Agent JSON

**Status:** DONE  
**Priority:** High  
**Affects:** `backend/llm.py`, `backend/agents/*.py`, `backend/models/schemas.py`  
**Depends on:** Tasks 01-09

## Why

The README requires structured output and structured data exchange between agents. The project already uses Pydantic internally, but prompt-only JSON remains vulnerable to markdown fences, trailing commas, missing keys, and unexpected shapes.

Structured Outputs make the LLM contract explicit and reduce reliance on parsing heuristics.

## Implementation

1. Add `call_llm_json()` in `backend/llm.py`.
2. Generate JSON schemas from Pydantic models.
3. Migrate:
   - `citation_extractor.py`
   - `citation_verifier.py`
   - `fact_checker.py`
   - `confidence_scorer.py`
4. Keep item-by-item validation with `try/except`.
5. Keep `parse_json()` as fallback.

## Acceptance Criteria

- Agents still return Pydantic models, never raw strings.
- Structured output is the primary path.
- Fallback parsing remains available.
- Eval recall remains at or above the configured gate.
- Hallucination rate remains 0.0%.

## Validation

```bash
docker compose exec backend python evals/run_evals.py
docker compose exec backend python generate_report.py
```

Validated with:

- Recall: 100.0%
- Precision: 93.8%
- Hallucination rate: 0.0%
