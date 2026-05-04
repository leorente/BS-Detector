# Task 14 — Structured Outputs for Agent JSON

**Status:** DONE  
**Priority:** High  
**Afeta:** `backend/llm.py`, `backend/agents/*.py`, `backend/models/schemas.py`  
**Depende de:** Tasks 1–9

## Por que fazer

O README exige structured output e troca de dados estruturados entre agentes. Hoje o projeto já usa modelos Pydantic internamente, mas os agentes ainda dependem de prompts que pedem "Return ONLY valid JSON" e depois de `parse_json()`.

Isso funciona para a prova, mas ainda permite falhas por markdown fences, trailing commas, chaves faltando ou formato inesperado. Structured Outputs torna o contrato explícito na chamada de LLM e reduz a necessidade de heurísticas de parsing.

## O que implementar

1. Criar helper em `backend/llm.py`:
   - `call_llm_json(messages, schema, model=None) -> dict`
   - Suportar `response_format`/JSON schema quando o modelo permitir
   - Manter fallback para `parse_json()` se necessário

2. Criar schemas JSON a partir dos modelos Pydantic:
   - `CitationList.model_json_schema()`
   - `VerificationList.model_json_schema()`
   - `FactCheckList.model_json_schema()`
   - `ScoredReport` ou formato intermediário do scorer

3. Migrar agentes um por um:
   - `citation_extractor.py`
   - `citation_verifier.py`
   - `fact_checker.py`
   - `confidence_scorer.py`

4. Manter construção item-a-item:
   - Mesmo com structured output, continuar validando cada item com `try/except`
   - Nunca deixar um item ruim derrubar o lote inteiro

## Critérios de aceite

- Agentes continuam retornando modelos Pydantic, nunca strings cruas
- `parse_json()` continua existindo como fallback, mas deixa de ser o caminho principal
- `docker compose exec backend python evals/run_evals.py` roda com recall >= 83.3%
- Hallucination rate permanece 0.0%

## Como testar

```bash
docker compose exec backend python evals/run_evals.py
docker compose exec backend python generate_report.py
```

## Resultado de validação

Executado com `OPENAI_MODEL=gpt-4o` para ciclo rápido:

- Recall: 100.0%
- Precision: 93.8%
- Hallucination rate: 0.0%
