# Task 10 — Frontend UI

**Status:** DONE  
**File:** `frontend/src/App.jsx`  
**Depends on:** Task 08

## Responsibility

Replace raw JSON output with a structured report UI: summary cards, judicial memo, citation cards, fact checks, confidence bars, and top scored findings.

## Components

```text
App
  -> AnalyzeButton / loading state
  -> ReportView
    -> SummaryBar
    -> JudicialMemo
    -> CitationFindings / CitationCard
    -> FactCheckFindings / FactCheckCard
    -> ScoredFindings
  -> ErrorState
```

## Status Badge Colors

| Status | Color |
|---|---|
| `likely_fabricated` | red `#dc2626` |
| `does_not_support` | orange `#ea580c` |
| `requires_legal_analysis` | purple |
| `inconsistent` | red `#dc2626` |
| `could_not_verify` | gray `#6b7280` |
| `supports` / `consistent` | green `#16a34a` |

## Design Decisions

- No heavy UI library; keep the demo lightweight.
- Do not show raw JSON by default.
- Sort scored findings by confidence as provided by the backend.
- Keep reasoning visible enough for auditability without overwhelming the page.
