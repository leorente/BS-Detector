# BS Detector — Progress Tracker

Last updated: 2026-05-04

## Overall Status: COMPLETE — Backend, eval harness, static report, frontend UI e reflection entregues

---

## Phase 1 — Foundation

| Task | Status | Notas |
|---|---|---|
| 1.1 Pydantic schemas | DONE | `models/schemas.py` — `case_name: Optional[str]` corrigido em Citation e CitationVerification |
| 1.2 `llm.py` com logging e `parse_json` | DONE | Strips markdown fences + trailing commas; log em `logs/llm.log` |

## Phase 2 — Agents

| Task | Status | Notas |
|---|---|---|
| 2.1 CitationExtractor | DONE | `agents/citation_extractor.py` — construção item-a-item p/ robustez |
| 2.2 CitationVerifier | DONE | `agents/citation_verifier.py` — fallback com `could_not_verify` por citação |
| 2.3 FactChecker | DONE | `agents/fact_checker.py` — 6 categorias de fatos guiadas no prompt |
| 2.4 ConfidenceScorer | DONE | `agents/confidence_scorer.py` — severity determinística, score via LLM |
| 2.5 JudicialMemo | DONE | `agents/judicial_memo.py` — temperatura 0.2, top-6 findings |

## Phase 3 — Pipeline + API

| Task | Status | Notas |
|---|---|---|
| 3.1 Orchestrator | DONE | `pipeline/orchestrator.py` — OpenAI function calling, system prompt com critérios de qualidade |
| 3.2 FastAPI endpoint | DONE | `main.py` — `POST /analyze`, `GET /health`, `model_dump(mode="json")` |

## Phase 4 — Eval Harness

| Task | Status | Notas |
|---|---|---|
| 4.1 Ground truth JSON | DONE | `evals/ground_truth.json` — 6 flaws, 3 non-issues com keywords |
| 4.2 Metrics module | DONE | `evals/metrics.py` — hallucination rate usa source_document por finding |
| 4.3 run_evals.py | DONE | `evals/run_evals.py` — output formatado com barras de progresso |

## Phase 5 — Frontend UI

| Task | Status | Notas |
|---|---|---|
| 5.1 Report components | DONE | `frontend/src/App.jsx` — summary, memo, citation cards, fact checks e scored findings |

## Phase 6 — Reflection

| Task | Status | Notas |
|---|---|---|
| 6.1 REFLECTION.md | DONE | `docs/REFLECTION.md` — decomposição, limitações e próximos passos |

## Phase 7 — Static Report (nova)

| Task | Status | Notas |
|---|---|---|
| 7.1 generate_report.py | DONE | `backend/generate_report.py` — JSON timestampado e `reports/report_latest.html` |

## Phase 8 — Post-delivery Improvements

| Task | Status | Notas |
|---|---|---|
| 8.1 Structured Outputs | DONE | `docs/tasks/task_14_structured_outputs.md` — agentes migrados para `call_llm_json()` com fallback |
| 8.2 CourtListener Citation Tool | PENDING | `docs/tasks/task_15_courtlistener_citation_tool.md` — verificar citações/quotes contra fonte jurídica externa |
| 8.3 Model Routing | DONE | `docs/tasks/task_16_model_routing.md` — orquestrador em `gpt-5.5`, subagentes em `gpt-4o` |
| 8.4 Eval Regression Gates | DONE | `docs/tasks/task_17_eval_regression_gates.md` — eval agora retorna exit code 1 se gate falhar |

---

## Bugs corrigidos

| Bug | Causa | Fix |
|---|---|---|
| Todos os agentes retornavam vazio | LLM wraps JSON em ` ```json ``` ` | `parse_json` strips fences |
| CitationExtractor retornava 0 | `case_name: null` falhava Pydantic | `Optional[str]`, construção item-a-item |
| CitationVerifier retornava None | `return` faltando após `if not items` | Adicionado `return VerificationList(items=items)` |
| FactChecker retornava 0 | Trailing commas no JSON | `re.sub(r',\s*([}\]])', ...)` em `parse_json` |
| Hallucination rate 100% | Truncamento `[:6000]` excluía evidência relevante | Passa só o `source_document` do finding |

---

## Métricas atuais do pipeline (última execução)

| Métrica | Valor |
|---|---|
| Recall | 100.0% (6/6 flaws) |
| Precision | 93.3% |
| Hallucination Rate | 0.0% |

Validação mais recente executada com model routing após Task 16.

### Flaws capturados
- ✓ Date discrepancy (March 14 vs 12)
- ✓ PPE fabrication
- ✓ Whitmore v. Delgado — fabricated
- ✓ Kellerman v. Pacific Coast — fabricated
- ✓ Privette quote "never liable" — quote fabricado detectado
- ✓ Harmon directed work — controle operacional detectado

---

## Tasks concluídas na retomada

1. **Verificar hallucination rate** após fix do source_document → 0.0%
2. **Melhorar recall para 83%+** → 100.0% com Privette detectado
3. **Estabilizar FactChecker** → Harmon directed work capturado
4. **Task 11 — Static Report** → `generate_report.py` + HTML self-contained
5. **Task 10 — Frontend UI** → cards estruturados em App.jsx
6. **Task 6.1 — REFLECTION.md** → documento de tradeoffs

## Próximas melhorias recomendadas

1. **Task 14 — Structured Outputs**: reforça o requisito de JSON estruturado do README.
2. **Task 15 — CourtListener Citation Tool**: maior ganho de defensabilidade para citações e quotes.
3. **Task 16 — Model Routing**: reduz latência/custo sem enfraquecer o orquestrador.
4. **Task 17 — Eval Regression Gates**: evita regressões de recall/hallucination ao trocar prompts/modelos.

---

## Como retomar o trabalho

```bash
cd backend

# Rodar pipeline
venv/bin/uvicorn main:app --port 8002 --reload

# Rodar evals
venv/bin/python3 evals/run_evals.py

# Ver logs LLM
tail -f logs/llm.log
```
