# Task 01 — Pydantic Schemas

**Status:** DONE  
**File:** `backend/models/schemas.py`  
**Depends on:** Nothing

## Goal

Define every data contract exchanged between agents. Agents should pass Pydantic models, not raw strings.

## Models

| Model | Produced by | Consumed by |
|---|---|---|
| `Citation` / `CitationList` | CitationExtractor | CitationVerifier |
| `CitationVerification` / `VerificationList` | CitationVerifier | ConfidenceScorer |
| `FactCheck` / `FactCheckList` | FactChecker | ConfidenceScorer |
| `ScoredFinding` / `ScoredReport` | ConfidenceScorer | JudicialMemo, Orchestrator |
| `VerificationReport` | Orchestrator | API `/analyze` |

## Critical Fields

- `CitationVerification.status`: legal-support status for each citation.
- `CitationVerification.quote_accurate`: direct-quote accuracy when the motion attributes quoted language to an authority.
- `FactCheck.finding`: factual status, including `requires_legal_analysis` for operational-control issues.
- `ScoredFinding.severity`: deterministic issue severity.
- `ScoredFinding.source_finding`: original citation or fact-check payload.
- `VerificationReport.pipeline_errors`: visible agent failures; errors should not disappear silently.
