# Task 09 — Eval Harness

**Status:** DONE  
**Files:** `backend/evals/ground_truth.json`, `backend/evals/metrics.py`, `backend/evals/run_evals.py`  
**Depends on:** Task 07

## Responsibility

Measure pipeline quality with recall, precision, and hallucination rate.

## Ground Truth

The eval uses six known flaws and three known non-issues. Matching is based on auditable keyword rules rather than opaque similarity scores.

## Metrics

### Recall

```text
caught = findings whose description or reasoning contains known-flaw keywords
recall = caught / total_known_flaws
```

### Precision

```text
true_positives = findings that match known flaws
false_positives = findings that match known non-issues or lack support
precision = true_positives / total_findings
```

### Hallucination Rate

```text
hallucinated = findings whose evidence is not supported by the source document
hallucination_rate = hallucinated / total_findings
```

Hallucination checking uses a small LLM judge because legal evidence often requires flexible text matching.

## Design Decisions

- Keyword recall is intentionally simple and inspectable.
- The LLM judge is used only where document reading is necessary.
- `run_evals.py` is standalone and can run without uvicorn.
- Regression gates now make the command fail when quality drops below configured thresholds.
