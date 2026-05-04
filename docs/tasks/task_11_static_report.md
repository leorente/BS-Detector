# Task 11 — Static Report Generator

**Status:** DONE  
**File:** `backend/generate_report.py`  
**Depends on:** Task 07

## Responsibility

Provide a standalone script that runs the pipeline and writes both a timestamped JSON report and a self-contained HTML report. This allows report review without the frontend.

## Usage

```bash
docker compose exec backend python generate_report.py
```

## Outputs

1. `reports/report_<timestamp>.json`: complete serialized `VerificationReport`.
2. `reports/report_latest.html`: self-contained HTML with:
   - Top summary stats.
   - Judicial memo.
   - Citation findings with colored status badges.
   - Fact checks with claim/evidence/reasoning.
   - Top scored findings by confidence.
   - Pipeline errors, if any.

## HTML Requirements

- Inline CSS and no JavaScript framework.
- Status colors: red for fabricated/inconsistent, orange for does-not-support, gray for could-not-verify, green for supports/consistent, purple for requires-legal-analysis.
- Print-friendly layout.
