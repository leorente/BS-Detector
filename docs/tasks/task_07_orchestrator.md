# Task 07 — Orchestrator

**Status:** PENDING  
**File:** `backend/pipeline/orchestrator.py`  
**Depends on:** Tasks 01–06 (todos os agentes)

## Responsabilidade

Coordena a execução dos 5 agentes em sequência, propaga os outputs como inputs para o próximo agente, captura falhas individuais sem derrubar o pipeline, e monta o `VerificationReport` final.

## Fluxo de execução

```
documents (dict)
    │
    ├─► CitationExtractor(msj_text)  ──► CitationList
    │                                         │
    ├─────────────────────────────────────────┤
    │                                         │
    ├─► FactChecker(documents)  ──► FactCheckList
    │                                         │
    │   CitationVerifier(CitationList) ──► VerificationList
    │                                         │
    └─► ConfidenceScorer(VerificationList + FactCheckList) ──► ScoredReport
                                              │
                                   JudicialMemo(ScoredReport) ──► str
                                              │
                                   VerificationReport (output final)
```

## Failure handling

Cada agente é chamado via `_safe_run()`:

```python
def _safe_run(self, agent_name, fn, fallback):
    try:
        return fn()
    except Exception as e:
        self.errors.append(f"{agent_name}: {str(e)}")
        return fallback
```

- Falha no `CitationExtractor` → `CitationList` vazia → `CitationVerifier` roda com lista vazia → `VerificationList` vazia
- Falha no `FactChecker` → `FactCheckList` vazia → scorer ainda roda com verifications
- Falha no `ConfidenceScorer` → `ScoredReport` vazio → memo nota ausência de findings
- Todos os erros vão para `VerificationReport.pipeline_errors`

## Summary stats

Calculados deterministicamente no orchestrador (não pelo LLM):

```python
ReportSummary(
    total_citations_analyzed=len(verifications.items),
    citations_flagged=sum(1 for v in verifications.items if v.status != "supports"),
    fact_checks_run=len(fact_checks.items),
    inconsistencies_found=sum(1 for f in fact_checks.items if f.finding == "inconsistent"),
    avg_confidence=mean([f.confidence for f in scored.items]) if scored.items else 0.0,
)
```

## Decisões de design

- CitationVerifier e FactChecker são logicamente independentes (poderiam ser async/paralelos) — implementação inicial sequencial por simplicidade; fácil migrar para `asyncio.gather` depois
- O orchestrador não conhece os detalhes dos prompts — só instancia agentes e propaga modelos
- `_safe_run` recebe o nome do agente como string para logging legível nos `pipeline_errors`
