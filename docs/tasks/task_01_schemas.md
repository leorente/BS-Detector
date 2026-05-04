# Task 01 — Pydantic Schemas

**Status:** DONE  
**File:** `backend/models/schemas.py`  
**Depends on:** nothing

## O que implementar

Todos os contratos de dados entre agentes. Nenhum agente troca strings cruas — só modelos Pydantic.

## Modelos

| Modelo | Produzido por | Consumido por |
|---|---|---|
| `Citation` / `CitationList` | CitationExtractor | CitationVerifier |
| `CitationVerification` / `VerificationList` | CitationVerifier | ConfidenceScorer |
| `FactCheck` / `FactCheckList` | FactChecker | ConfidenceScorer |
| `ScoredFinding` / `ScoredReport` | ConfidenceScorer | JudicialMemo, Orchestrator |
| `VerificationReport` | Orchestrator | API `/analyze` |

## Campos críticos

- `CitationVerification.status`: `Literal["supports", "does_not_support", "likely_fabricated", "could_not_verify"]`
- `FactCheck.finding`: `Literal["consistent", "inconsistent", "could_not_verify"]`
- `ScoredFinding.severity`: `Literal["critical", "high", "medium", "low"]`
- `ScoredFinding.source_finding`: `Union[CitationVerification, FactCheck]`
- `VerificationReport.pipeline_errors`: lista de erros de agentes — nunca vazia silenciosamente
