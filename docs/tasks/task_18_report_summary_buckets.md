# Task 18 — Report Summary Buckets

**Status:** PENDING  
**Priority:** High  
**Affects:** `backend/models/schemas.py`, `backend/pipeline/orchestrator.py`, `backend/generate_report.py`, `frontend/src/App.jsx`  
**Depends on:** Task 14, Task 16

## Why This Matters

The report currently shows `Citations flagged: 9`, but most of those items are `could_not_verify`. That makes weak uncertainty look like a verified issue and puts unverified citations in the same visual bucket as a real quote distortion such as Privette.

For the interview, the report should distinguish verified problems from uncertainty. This is directly aligned with the README requirement to express uncertainty appropriately instead of fabricating findings.

## Proposed Summary Cards

Use clearer summary buckets:

- `Verified Issues`: citation issues plus fact inconsistencies plus legal-analysis issues with confidence >= 0.5
- `Unverified Citations`: citation findings with `could_not_verify`
- `Fact Inconsistencies`: direct factual contradictions only
- `Critical Findings`: scored findings with `severity == "critical"`
- `Average Confidence`: unchanged

Alternative wording:

- `Citation Issues`
- `Unverified Citations`
- `Fact Inconsistencies`
- `Critical Findings`

## Implementation Steps

1. Update `ReportSummary` with explicit fields:
   - `verified_issues`
   - `citation_issues`
   - `unverified_citations`
   - `fact_inconsistencies`
   - `legal_analysis_required`
   - `critical_findings`

2. Keep backward-compatible fields if useful:
   - `citations_flagged`
   - `inconsistencies_found`

3. Update `_build_report()` in the orchestrator.

4. Update static HTML and frontend summary cards.

5. Update README screenshots/report description if needed.

## Acceptance Criteria

- `could_not_verify` citations are not counted as verified citation issues.
- The top summary makes uncertainty visible.
- Eval gates still pass.
- The static report and frontend use the same summary logic.

## Test Command

```bash
docker compose exec backend python evals/run_evals.py
docker compose exec backend python generate_report.py
```
