# Task 17 — Eval Regression Gates

**Status:** DONE  
**Priority:** Medium  
**Affects:** `backend/evals/run_evals.py`, `backend/evals/metrics.py`, `README.md`  
**Depends on:** Task 09

## Why

The README states that eval quality matters more than a perfect-looking score. The harness measured recall, precision, and hallucination rate, but it previously exited successfully even when quality regressed. Regression gates make the eval useful for local CI, prompt changes, and model routing changes.

## Thresholds

```env
EVAL_MIN_RECALL=0.833
EVAL_MIN_PRECISION=0.80
EVAL_MAX_HALLUCINATION=0.0
```

## Implementation

1. Add eval thresholds to `.env.example`.
2. Read thresholds from env vars in `run_evals.py`.
3. Print PASS/FAIL for each gate.
4. Return exit code `1` when a configured gate fails.
5. Document the behavior in README.

## Acceptance Criteria

- Current pipeline passes all gates.
- A deliberately impossible ground-truth change causes a non-zero exit.
- Output remains readable for human review.

## Validation

Current routed validation:

- Recall gate: PASS, 100.0% >= 83.3%
- Precision gate: PASS, 92.3% >= 80.0%
- Hallucination gate: PASS, 0.0% <= 0.0%
- Exit code: 0
