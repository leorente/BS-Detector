# Task 16 — Model Routing by Agent

**Status:** DONE  
**Priority:** Medium  
**Afeta:** `.env.example`, `backend/llm.py`, `backend/pipeline/orchestrator.py`, `backend/agents/*.py`  
**Depende de:** Logging atual em `pipeline.log`

## Por que fazer

O README avalia decomposição de agentes, prompt precision e qualidade do processo. Usar um único modelo para tudo é simples, mas não é necessariamente o melhor processo.

`gpt-5.5` é forte para raciocínio e avaliação, mas ficou lento e expansivo para a análise inteira. A melhoria é rotear modelos por responsabilidade: modelo mais forte no orquestrador/verificador, modelo mais rápido nos agentes mecânicos.

## Configuração proposta

```env
OPENAI_ORCHESTRATOR_MODEL=gpt-5.5
OPENAI_CITATION_EXTRACTOR_MODEL=gpt-5.4-mini
OPENAI_CITATION_VERIFIER_MODEL=gpt-5.4
OPENAI_FACT_CHECKER_MODEL=gpt-5.4-mini
OPENAI_CONFIDENCE_SCORER_MODEL=gpt-5.4-mini
OPENAI_JUDICIAL_MEMO_MODEL=gpt-5.4-mini
OPENAI_EVAL_JUDGE_MODEL=gpt-5.4-mini
```

Manter `OPENAI_MODEL` como fallback global.

## O que implementar

1. Criar helper em `backend/llm.py`:
   - `get_model(role: str) -> str`
   - Mapeia roles para env vars
   - Cai em `OPENAI_MODEL` se a env específica não existir

2. Atualizar agentes:
   - Cada agente chama `call_llm(..., model=get_model("citation_extractor"))`
   - Orquestrador usa `get_model("orchestrator")`
   - Eval judge usa `get_model("eval_judge")`

3. Melhorar logs:
   - `pipeline.log` deve mostrar modelo por tool/agent
   - `llm.log` já mostra modelo por resposta

4. Medir impacto:
   - Comparar tempo total antes/depois
   - Registrar métricas no `docs/PROGRESS.md`

## Critérios de aceite

- `.env.example` documenta todos os modelos
- Se nenhuma env específica for definida, o comportamento atual permanece
- Eval roda com recall >= 83.3%
- Latência da análise pela UI fica aceitável para demo

## Como testar

```bash
docker compose restart backend
docker compose exec backend python evals/run_evals.py
tail -f backend/logs/pipeline.log
```

## Resultado de validação

Executado com roteamento:

- Orchestrator: `gpt-5.5`
- CitationExtractor: `gpt-4o`
- CitationVerifier: `gpt-4o`
- FactChecker: `gpt-4o`
- ConfidenceScorer: `gpt-4o`
- JudicialMemo: `gpt-4o`
- EvalJudge: `gpt-4o`

Métricas:

- Recall: 100.0%
- Precision: 93.3%
- Hallucination rate: 0.0%
