# Task 21 — Judicial Memo Filtering

**Status:** PENDING  
**Priority:** Medium  
**Affects:** `backend/agents/judicial_memo.py`, `backend/agents/confidence_scorer.py`  
**Depends on:** Task 18, Task 19

## Why This Matters

Low-value findings such as filing-date `could_not_verify` items should not appear in the judicial memo unless they materially affect the legal analysis. The memo should focus on verified issues and high-value legal overstatements.

This makes the report read more like a judge-facing product and less like a dump of every pipeline concern.

## Memo Inclusion Rules

Include:

- Critical factual inconsistencies
- High-confidence quote inaccuracies
- High-confidence legal overstatements
- Operational-control issues marked `requires_legal_analysis` if confidence >= 0.6

Exclude or deprioritize:

- `could_not_verify` items below 0.6
- Filing date claims unless the statute-of-limitations analysis is actually wrong
- Generic missing corroboration unless it is central to the Motion

## Implementation Steps

1. Add helper in `judicial_memo.py`:
   - `_memo_worthy(findings: list[ScoredFinding]) -> list[ScoredFinding]`

2. Filter before building the memo payload.

3. Add prompt instruction:
   - Do not mention low-confidence unverifiable claims unless they are legally material.

4. Ensure the memo does not invent:
   - Case captions
   - Filing dates
   - Procedural dates
   - Party names not present in findings

## Acceptance Criteria

- The memo mentions date discrepancy, PPE contradiction, Privette overstatement, and operational-control issue when present.
- The memo does not mention low-value `could_not_verify` findings.
- The memo remains one paragraph and under 250 words.
- Eval gates still pass.

## Test Command

```bash
docker compose exec backend python generate_report.py
```
