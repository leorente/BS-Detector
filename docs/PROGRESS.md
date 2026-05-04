# BS Detector — Progress Tracker

Last updated: 2026-05-04

## Overall Status: Complete

Backend, eval harness, static report, frontend UI, reflection, structured outputs, model routing, regression gates, and report-calibration improvements are in place. The current focus is post-delivery polish based on report review feedback.

## Phase 1 — Foundation

| Task | Status | Notes |
|---|---|---|
| 1.1 Pydantic schemas | Done | `models/schemas.py`; `case_name: Optional[str]` fixed for Citation and CitationVerification. |
| 1.2 `llm.py` utilities | Done | Markdown fence stripping, trailing-comma cleanup, LLM logging, role-based model routing, and structured-output fallback. |

## Phase 2 — Agents

| Task | Status | Notes |
|---|---|---|
| 2.1 CitationExtractor | Done | `agents/citation_extractor.py`; robust item-by-item construction. |
| 2.2 CitationVerifier | Done | `agents/citation_verifier.py`; per-citation fallback and quote/proposition distinction. |
| 2.3 FactChecker | Done | `agents/fact_checker.py`; guided factual categories and `requires_legal_analysis` for operational-control issues. |
| 2.4 ConfidenceScorer | Done | `agents/confidence_scorer.py`; deterministic severity plus LLM confidence calibration. |
| 2.5 JudicialMemo | Done | `agents/judicial_memo.py`; top findings summarized for a judge. |

## Phase 3 — Pipeline and API

| Task | Status | Notes |
|---|---|---|
| 3.1 Orchestrator | Done | `pipeline/orchestrator.py`; OpenAI function calling, quality criteria, tool-call logging, and memo-call caching. |
| 3.2 FastAPI endpoint | Done | `main.py`; `POST /analyze`, `GET /health`, and JSON-safe Pydantic serialization. |

## Phase 4 — Eval Harness

| Task | Status | Notes |
|---|---|---|
| 4.1 Ground truth JSON | Done | `evals/ground_truth.json`; six known flaws and three non-issues with keywords. |
| 4.2 Metrics module | Done | `evals/metrics.py`; recall, precision, and LLM-judged hallucination rate. |
| 4.3 Eval runner | Done | `evals/run_evals.py`; formatted output and regression gates. |

## Phase 5 — Frontend UI

| Task | Status | Notes |
|---|---|---|
| 5.1 Report components | Done | `frontend/src/App.jsx`; summary, memo, citation cards, fact checks, and scored findings. |

## Phase 6 — Reflection

| Task | Status | Notes |
|---|---|---|
| 6.1 Reflection document | Done | `docs/REFLECTION.md`; decomposition, limitations, and next steps. |

## Phase 7 — Static Report

| Task | Status | Notes |
|---|---|---|
| 7.1 Report generator | Done | `backend/generate_report.py`; timestamped JSON and self-contained `reports/report_latest.html`. |

## Phase 8 — Post-Delivery Improvements

| Task | Status | Notes |
|---|---|---|
| 8.1 Structured Outputs | Done | `docs/tasks/task_14_structured_outputs.md`; agents migrated to `call_llm_json()` with fallback. |
| 8.2 CourtListener Citation Tool | Deferred | `tools/courtlistener.py` exists as a standalone module but is not wired into the pipeline. Future improvement: integrate into `CitationVerifier` to ground existence and quote checks against primary sources. |
| 8.3 Model Routing | Done | `docs/tasks/task_16_model_routing.md`; strong orchestrator model with cheaper/faster subagent defaults. |
| 8.4 Eval Regression Gates | Done | `docs/tasks/task_17_eval_regression_gates.md`; eval fails when recall, precision, or hallucination gates regress. |
| 8.5 Report Summary Buckets | Done | `ReportSummary` now exposes `likely_fabricated`, `verified_citation_issues`, `unverified_citations`, `fact_inconsistencies`, `legal_analysis_required`, `critical_findings`. |
| 8.6 Privette Overstatement Status | Done | Added `partially_supports_but_overstated` status; Privette is now correctly classified as overstated rather than fully unsupported. |
| 8.7 Reasoning Completeness | Done | Deterministic fallback reasoning added to `CitationVerifier` and `FactChecker`; no flagged finding renders empty. |
| 8.8 Judicial Memo Filtering | Done | `_memo_worthy()` in `judicial_memo.py` excludes low-confidence `could_not_verify` findings from the memo. |

## Fixed Bugs

| Bug | Cause | Fix |
|---|---|---|
| Agents returned empty outputs | LLM wrapped JSON in markdown fences. | `parse_json()` strips fences. |
| CitationExtractor returned zero items | `case_name: null` failed Pydantic validation. | `Optional[str]` plus item-by-item construction. |
| CitationVerifier returned `None` | Missing return after `if not items`. | Added `return VerificationList(items=items)`. |
| FactChecker returned zero items | Trailing commas broke JSON parsing. | `parse_json()` removes trailing commas. |
| Hallucination rate was 100% | Truncation excluded relevant evidence. | Judge receives the finding's `source_document`. |

## Current Pipeline Metrics

| Metric | Value |
|---|---|
| Recall | 100.0% (6/6 flaws) |
| Precision | 93.3% |
| Hallucination Rate | 0.0% |

Latest validation: `partially_supported` added for over-claimed facts (experience claim now low severity instead of consistent/90%), `verified_avg_confidence` added to summary (avg confidence of high+critical findings only), and overall avg confidence shown as secondary stat so unverified citations don't drag down the headline number.

## Captured Ground-Truth Flaws

- Date discrepancy: March 14 in the motion vs. March 12 in police and medical records.
- PPE fabrication: the motion says Rivera lacked PPE; support documents say he wore hard hat and harness.
- Whitmore v. Delgado Scaffolding: likely fabricated authority.
- Kellerman v. Pacific Coast Construction: likely fabricated authority.
- Privette direct quote: the "never liable" quote is inaccurate.
- Harmon directed work: operational-control evidence detected and classified for legal analysis.

## Resume Work

```bash
docker compose up -d
docker compose exec backend python evals/run_evals.py
docker compose exec backend python generate_report.py
docker compose logs -f backend
```
