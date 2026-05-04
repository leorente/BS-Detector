# BS Detector — Task Breakdown

## Execution Order

Tasks must be done in phase order. Within a phase, tasks can be parallelized where noted.

---

## Phase 1 — Foundation (Models + Tests infrastructure)

### Task 1.1 — Pydantic schemas
**File**: `backend/models/schemas.py`
**TDD**: Write `backend/tests/test_schemas.py` first
**What to implement**:
- `Citation`, `CitationList`
- `CitationVerification`, `VerificationList`
- `FactCheck`, `FactCheckList`
- `ScoredFinding`, `ScoredReport`
- `JudicialMemo`
- `ReportSummary`, `VerificationReport`
- `PipelineError`

**Tests to write**:
- Schema instantiation with valid data passes
- Schema rejects missing required fields
- Serialization to JSON produces expected keys
- `status` field only accepts defined literals

**Skill**: `tdd-python`

---

### Task 1.2 — Test infrastructure setup
**Files**: `backend/tests/__init__.py`, `backend/tests/conftest.py`, `backend/pytest.ini`
**What to implement**:
- `conftest.py` with fixtures: sample MSJ text, sample police report, sample citations
- `pytest.ini` with `markers = integration: calls real LLM`
- Fixture for a mock `call_llm` that returns valid JSON

**No TDD gate needed** — this IS the test infrastructure.

---

## Phase 2 — Agents (one agent at a time, TDD each)

### Task 2.1 — CitationExtractor
**File**: `backend/agents/citation_extractor.py`
**Test**: `backend/tests/test_citation_extractor.py`

**Tests to write**:
- Returns `CitationList` (not dict, not string)
- Finds Privette citation in sample MSJ text
- Handles empty input → empty `CitationList`
- Handles LLM returning invalid JSON → returns empty `CitationList` with error flag
- Extracts direct quote when present

**Skill**: `tdd-python`, `multi-agent-pipeline`

---

### Task 2.2 — CitationVerifier
**File**: `backend/agents/citation_verifier.py`
**Test**: `backend/tests/test_citation_verifier.py`

**Tests to write**:
- Returns `VerificationList`
- Fabricated case → `status: "likely_fabricated"`
- Real case that supports proposition → `status: "supports"`
- Real case with inaccurate quote → `quote_accurate: false`
- Empty `CitationList` input → empty `VerificationList`
- LLM failure → all items have `status: "could_not_verify"`

**Skill**: `tdd-python`, `multi-agent-pipeline`

---

### Task 2.3 — FactChecker
**File**: `backend/agents/fact_checker.py`
**Test**: `backend/tests/test_fact_checker.py`

**Tests to write**:
- Returns `FactCheckList`
- MSJ claim "Rivera wore no PPE" vs police report → `finding: "inconsistent"`
- Date discrepancy → `finding: "inconsistent"` with evidence from both docs
- Claim present only in MSJ (no corroboration) → `finding: "could_not_verify"`
- Missing document input → handles gracefully, notes missing doc

**Skill**: `tdd-python`, `multi-agent-pipeline`

---

### Task 2.4 — ConfidenceScorer
**File**: `backend/agents/confidence_scorer.py`
**Test**: `backend/tests/test_confidence_scorer.py`

**Tests to write**:
- Returns `ScoredReport`
- All scores are between 0.0 and 1.0
- Higher confidence for direct document contradiction than for citation verification
- Empty input → empty `ScoredReport`
- Scores are sorted descending by confidence in output

**Skill**: `tdd-python`, `multi-agent-pipeline`

---

### Task 2.5 — JudicialMemo
**File**: `backend/agents/judicial_memo.py`
**Test**: `backend/tests/test_judicial_memo.py`

**Tests to write**:
- Returns `JudicialMemo` with non-empty `text`
- Text is a single paragraph (no double newlines)
- Text is under 400 words
- Empty `ScoredReport` input → memo notes no issues found
- Text uses professional, formal language (check for placeholder words like "TODO")

**Skill**: `tdd-python`, `multi-agent-pipeline`

---

## Phase 3 — Pipeline Orchestrator + API

### Task 3.1 — Orchestrator
**File**: `backend/pipeline/orchestrator.py`
**Test**: `backend/tests/test_orchestrator.py`

**Tests to write**:
- Returns `VerificationReport` always (never raises)
- If CitationExtractor fails → `pipeline_errors` contains error message, rest of pipeline runs
- If CitationVerifier fails → `citation_findings` is empty, `fact_checks` still populated
- Full happy path: all agents succeed → report has all sections populated
- Report summary counts are correct

**Skill**: `tdd-python`, `multi-agent-pipeline`

---

### Task 3.2 — FastAPI endpoint
**File**: `backend/main.py`
**Test**: `backend/tests/test_main.py`

**Tests to write** (using `httpx.AsyncClient` + `pytest-asyncio`):
- `POST /analyze` returns 200
- Response body has keys: `report.citation_findings`, `report.fact_checks`, `report.judicial_memo`
- Response `Content-Type` is `application/json`
- Endpoint handles pipeline failure gracefully (mocked orchestrator raises → still 200 with error info)

**Skill**: `tdd-python`

---

## Phase 4 — Eval Harness

### Task 4.1 — Ground truth dataset
**File**: `backend/evals/ground_truth.json`
**What**: JSON with `known_flaws` and `known_non_issues` arrays
**Reference**: See `ARCHITECTURE.md` and `.claude/skills/eval-harness.md`
**TDD**: Validate schema in `backend/tests/test_ground_truth.py`

---

### Task 4.2 — Metrics module
**File**: `backend/evals/metrics.py`
**Test**: `backend/tests/test_metrics.py`

**Tests to write**:
- `compute_recall`: perfect mock report → 1.0; empty report → 0.0
- `compute_precision`: all flags valid → 1.0; all flags false positive → 0.0
- `compute_hallucination_rate`: no hallucinations → 0.0
- Edge cases: empty ground truth, empty report

**Skill**: `tdd-python`, `eval-harness`

---

### Task 4.3 — run_evals.py
**File**: `backend/evals/run_evals.py`
**Test**: Manual run (integration) — `python backend/evals/run_evals.py`
**What**: Full pipeline → metrics → pretty-print results
**Reference**: See `.claude/skills/eval-harness.md` for structure

---

## Phase 5 — Frontend UI

### Task 5.1 — Structured report components
**File**: `frontend/src/App.jsx`
**What**: Replace raw JSON `<pre>` dump with card-based layout
**Reference**: See `.claude/skills/react-report-ui.md`
**Testing**: Start dev server, click "Run Analysis", verify visually

**Components to build**:
- `SummaryStats` — flagged count, avg confidence
- `JudicialMemo` — styled blockquote
- `CitationCard` — status badge, confidence bar, reasoning
- `FactCheckCard` — claim vs evidence, badge
- Loading and error states

**Skill**: `react-report-ui`

---

## Phase 6 — Reflection

### Task 6.1 — REFLECTION.md
**File**: `docs/REFLECTION.md`
**What**: 2–3 paragraphs on:
1. Why this agent decomposition?
2. What are the known limitations of this approach?
3. What would be done differently with more time?

---

## Tier Coverage

| Tier | Tasks | Status |
|---|---|---|
| Tier 1 (Core) | 1.1, 2.1, 2.2, 3.1, 3.2 | Pending |
| Tier 2 (Expected) | 2.3, 4.1, 4.2, 4.3 | Pending |
| Tier 3 (Stretch) | 2.4, 2.5, 3.1 (graceful), 5.1, 6.1 | Pending |
