# Task 05 — ConfidenceScorer

**Status:** DONE  
**File:** `backend/agents/confidence_scorer.py`  
**Depends on:** Tasks 01, 03, 04

## Responsibility

Receive raw findings from CitationVerifier and FactChecker, then assign confidence, severity, and reasoning. This agent does not re-check the original documents; it scores and prioritizes existing findings.

## Input / Output

- **Input:** `VerificationList` + `FactCheckList`
- **Output:** `ScoredReport`, sorted by confidence descending.

## Scoring Criteria

| Finding type | Confidence range | Severity |
|---|---|---|
| Direct contradiction with documentary evidence, such as date or PPE | 0.85-0.98 | `critical` or `high` |
| Inaccurate direct quote based on legal knowledge or source text | 0.70-0.90 | `high` |
| Likely fabricated authority with multiple mismatched identifiers | 0.65-0.85 | `critical` |
| Real authority that does not support the proposition | 0.55-0.80 | `high` or `medium` |
| `requires_legal_analysis` operational-control issue | 0.60-0.80 | `high` |
| `could_not_verify` of any type | 0.10-0.50 | `low` or `medium` |

## Design Decisions

- Score only the previous agents' JSON outputs to avoid re-litigating their findings.
- Preserve the original finding in `source_finding` for UI, report, and memo context.
- Sort by confidence so the report naturally surfaces the strongest issues.
- Severity is deterministic from finding type where possible.
