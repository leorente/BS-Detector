# Task 08 — API Endpoint `/analyze`

**Status:** PENDING  
**File:** `backend/main.py`  
**Depends on:** Task 07 (Orchestrator)

## Responsabilidade

Expõe o pipeline via `POST /analyze`. Carrega os documentos do disco, instancia o orchestrador, e retorna o `VerificationReport` serializado como JSON.

## Contrato da API

```
POST /analyze
Content-Type: application/json (sem body obrigatório)

Response 200:
{
  "report": {
    "analyzed_at": "...",
    "case_name": "Rivera v. Harmon Construction Group",
    "summary": { ... },
    "citation_findings": [ ... ],
    "fact_checks": [ ... ],
    "scored_findings": [ ... ],
    "judicial_memo": "...",
    "pipeline_errors": []
  }
}
```

## Implementação

```python
@app.post("/analyze")
async def analyze():
    documents = load_documents()
    pipeline = Pipeline()
    report = pipeline.run(documents)
    return {"report": report.model_dump(mode="json")}
```

## Requisitos

- `load_documents()` já existe no `main.py` original — reutilizar
- Usar `report.model_dump(mode="json")` para serializar `datetime` corretamente
- Não expor stack traces no response — erros já estão em `pipeline_errors`
- CORS já está configurado para `localhost:5175` — manter

## Dependencies a adicionar em requirements.txt

- `pydantic>=2.0` (verificar se já está como transitive dep do fastapi)
- `pytest-asyncio` e `httpx` para testes (dev only)
