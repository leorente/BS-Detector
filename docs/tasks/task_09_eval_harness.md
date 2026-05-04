# Task 09 — Eval Harness

**Status:** PENDING  
**Files:** `backend/evals/ground_truth.json`, `backend/evals/metrics.py`, `backend/evals/run_evals.py`  
**Depends on:** Task 07 (Orchestrator rodando)

## Responsabilidade

Mede objetivamente a qualidade do pipeline com três métricas: recall (achou os problemas conhecidos?), precision (não inventou problemas?), hallucination rate (inventou algo que contradiz os documentos?).

## Ground Truth

6 flaws conhecidos + 3 non-issues confirmados (ver `docs/ARCHITECTURE.md`).

A correspondência entre um finding do pipeline e um flaw do ground truth é feita por **keyword matching** nas descrições — simples, auditável, sem dependência de outro LLM.

## Métricas

### Recall
```
caught = findings cujo description/reasoning contém keywords do flaw
recall = caught / total_known_flaws
```

### Precision
```
true_positives = findings que correspondem a known_flaws
false_positives = findings que correspondem a known_non_issues OU não têm suporte textual
precision = true_positives / total_findings
```

### Hallucination Rate
```
hallucinated = findings cujo evidence field não encontra correspondência nos documentos originais
hallucination_rate = hallucinated / total_findings
```

A verificação de hallucination usa um **LLM judge** simples: passa o evidence + os documentos originais e pergunta "este trecho existe nos documentos?". Mais confiável que regex para textos legais.

## Output do run_evals.py

```
=== BS Detector Eval Results ===
Running pipeline... done (14.3s)

Recall:             83.3%  (5/6 known flaws caught)
Precision:          87.5%  (7/8 flags are genuine issues)
Hallucination Rate:  0.0%  (0/8 flags fabricated evidence)

Findings detail:
  [0.97] CRITICAL  fact_check:     Rivera PPE status contradicts police report
  [0.91] HIGH      citation:       Privette quote "never liable" not in opinion
  [0.88] CRITICAL  citation:       Kellerman v. Pacific Coast — likely fabricated
  [0.85] CRITICAL  citation:       Whitmore v. Delgado — likely fabricated
  [0.81] HIGH      fact_check:     Incident date: MSJ says Mar 14, docs say Mar 12
  [0.72] HIGH      fact_check:     Harmon foreman directed work on unsafe section
  [0.61] MEDIUM    citation:       Multiple footnote citations unverifiable
  [0.34] LOW       citation:       Seabright proposition slightly overstated

Missed flaws:
  - flaw_footnote_cases: partially caught (3/6 footnote citations flagged)
```

## Decisões de design

- Keyword matching para recall: simples e inspecionável. Um eval que honestamente reporta 60% de recall é mais valioso que um que usa similarity embeddings e reporta 95% sem ser auditável
- LLM judge só para hallucination: é a única métrica que requer leitura dos documentos originais
- `run_evals.py` é um script standalone, não importa de `main.py` — pode rodar sem uvicorn
