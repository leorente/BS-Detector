# Task 05 — ConfidenceScorer

**Status:** PENDING  
**File:** `backend/agents/confidence_scorer.py`  
**Depends on:** Task 01 (schemas), Task 03 (VerificationList), Task 04 (FactCheckList)

## Responsabilidade

Recebe os findings brutos de CitationVerifier e FactChecker e atribui a cada um: score de confiança (0.0–1.0), severidade, e reasoning. Não re-verifica nada — só pontua e classifica.

## Input / Output

- **Input:** `VerificationList` + `FactCheckList`
- **Output:** `ScoredReport` (lista unificada de `ScoredFinding`, ordenada por `confidence` desc)

## Critérios de scoring

| Tipo de achado | Faixa de confiança | Severidade |
|---|---|---|
| Contradição direta com citação textual no documento (ex: data, PPE) | 0.85–0.98 | `critical` ou `high` |
| Quote inaccurate com evidência de training data do LLM | 0.70–0.90 | `high` |
| Caso provavelmente fabricado (múltiplos identificadores errados) | 0.65–0.85 | `critical` |
| Caso existe mas não apoia proposição | 0.55–0.80 | `high` ou `medium` |
| `could_not_verify` de qualquer tipo | 0.10–0.40 | `low` ou `medium` |

## Decisões de design

- O scorer não chama o LLM com os documentos originais — trabalha apenas com o JSON dos findings anteriores. Isso previne que o scoring reconclua coisas que já foram concluídas (double-reasoning)
- `ScoredFinding.source_finding` preserva o finding original completo — o frontend e o judicial memo têm acesso a todos os detalhes
- Output ordenado por `confidence` desc: os achados mais certos aparecem primeiro no relatório e na memo
- Severity segue uma regra determinística sobre o tipo de finding, não depende só do LLM

## Estratégia de prompt

- Passar o JSON dos findings como input
- Pedir explicitamente: score, severity, reasoning para o score
- Não pedir para re-descrever o finding — apenas pontuar
