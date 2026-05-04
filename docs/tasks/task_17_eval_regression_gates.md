# Task 17 — Eval Regression Gates

**Status:** DONE  
**Priority:** Medium  
**Afeta:** `backend/evals/run_evals.py`, `backend/evals/metrics.py`, `README.md`  
**Depende de:** Task 09

## Por que fazer

O README diz que a qualidade do eval importa mais que pontuação perfeita. O harness atual mede recall, precision e hallucination rate, mas sempre termina com sucesso mesmo se o pipeline regredir.

Esta task transforma o eval em gate de regressão: útil para entrevista, CI local e mudanças em prompts/modelos/tools.

## Thresholds propostos

```env
EVAL_MIN_RECALL=0.833
EVAL_MIN_PRECISION=0.80
EVAL_MAX_HALLUCINATION=0.0
```

## O que implementar

1. Atualizar `.env.example`:
   - Adicionar thresholds de eval

2. Atualizar `run_evals.py`:
   - Ler thresholds via `os.getenv`
   - Ao final, imprimir `PASS` ou `FAIL`
   - Retornar exit code `1` se recall/hallucination falharem
   - Precision abaixo do threshold pode ser `WARN` ou `FAIL`; decidir no código e documentar

3. Atualizar output:
   - Mostrar thresholds usados
   - Mostrar quais gates passaram/falharam

4. Atualizar README:
   - Explicar que `docker compose exec backend python evals/run_evals.py` agora pode falhar se houver regressão

## Critérios de aceite

- Com o estado atual do pipeline, eval passa
- Se ground truth for alterado para impossibilitar recall, o comando retorna exit code 1
- O output continua legível para revisão humana

## Como testar

```bash
docker compose exec backend python evals/run_evals.py
echo $?
```

## Resultado de validação

Executado com model routing:

- Recall gate: PASS — 100.0% >= 83.3%
- Precision gate: PASS — 93.3% >= 80.0%
- Hallucination gate: PASS — 0.0% <= 0.0%
- Exit code: 0
