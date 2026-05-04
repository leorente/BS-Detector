# Task 07 — Orchestrator

**Status:** DONE  
**File:** `backend/pipeline/orchestrator.py`  
**Depends on:** Tasks 01-06

## Responsibility

Coordinate the agents through OpenAI function calling, propagate structured outputs between tools, capture failures without crashing the full pipeline, and assemble the final `VerificationReport`.

## Execution Flow

```text
documents
  -> CitationExtractor(msj_text) -> CitationList
  -> CitationVerifier(CitationList) -> VerificationList
  -> FactChecker(documents) -> FactCheckList
  -> ConfidenceScorer(VerificationList + FactCheckList) -> ScoredReport
  -> JudicialMemo(ScoredReport) -> str
  -> VerificationReport
```

## Failure Handling

- Citation extraction failure returns an empty `CitationList`.
- Citation verification failure returns per-citation `could_not_verify` fallbacks where possible.
- Fact-check failure returns an empty `FactCheckList`.
- Confidence scoring failure returns an empty `ScoredReport`.
- Memo failure returns a short fallback memo.
- All failures are surfaced in `VerificationReport.pipeline_errors`.

## Summary Stats

Summary fields are calculated deterministically in the orchestrator, not by the LLM. Current report-review feedback asks for improved summary buckets that distinguish verified citation issues from unverified citations.

## Design Decisions

- Function calling keeps tool calls observable and aligned with the multi-agent challenge requirement.
- The orchestrator owns execution and logging, while agents own prompts and schemas.
- CitationVerifier and FactChecker are logically independent and can later be parallelized.
