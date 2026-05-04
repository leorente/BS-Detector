# Task 16 — Model Routing by Agent

**Status:** DONE  
**Priority:** Medium  
**Affects:** `.env.example`, `backend/llm.py`, `backend/pipeline/orchestrator.py`, `backend/agents/*.py`  
**Depends on:** Pipeline logging

## Why

The README values agent decomposition, prompt precision, and process quality. A single model for every task is simple, but model routing lets the project use stronger reasoning where it matters and faster/cheaper models for more mechanical work.

## Configuration

```env
OPENAI_MODEL=gpt-5.4
OPENAI_ORCHESTRATOR_MODEL=gpt-5.5
OPENAI_CITATION_EXTRACTOR_MODEL=gpt-4o
OPENAI_CITATION_VERIFIER_MODEL=gpt-4o
OPENAI_FACT_CHECKER_MODEL=gpt-4o
OPENAI_CONFIDENCE_SCORER_MODEL=gpt-4o
OPENAI_JUDICIAL_MEMO_MODEL=gpt-4o
OPENAI_EVAL_JUDGE_MODEL=gpt-4o
```

`OPENAI_MODEL` remains the global fallback.

## Implementation

1. Add `get_model(role: str) -> str` in `backend/llm.py`.
2. Map roles to environment variables.
3. Update agents and orchestrator to request role-specific models.
4. Log model use in LLM and pipeline logs.

## Acceptance Criteria

- `.env.example` documents role-specific models.
- Missing role env vars fall back to `OPENAI_MODEL`.
- Eval gates pass.
- UI latency remains acceptable for the demo.

## Validation

Current routed validation:

- Recall: 100.0%
- Precision: 92.3%
- Hallucination rate: 0.0%
