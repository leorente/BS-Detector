# Task 03 — CitationVerifier

**Status:** DONE  
**File:** `backend/agents/citation_verifier.py`  
**Depends on:** Task 01 (schemas), Task 02 (CitationExtractor output)

## Responsabilidade

Para cada citação extraída, determina se o caso existe, se apoia a proposição declarada no MSJ, e se quotes diretas são textualmente precisas. Usa o conhecimento de case law do GPT-4o.

## Input / Output

- **Input:** `CitationList`
- **Output:** `VerificationList`

## Status values

| Status | Quando usar |
|---|---|
| `supports` | Caso existe E apoia genuinamente a proposição |
| `does_not_support` | Caso existe MAS proposição distorce ou exagera o holding |
| `likely_fabricated` | Múltiplos identificadores errados — partes, reporter, volume, tribunal não batem |
| `could_not_verify` | Caso pode existir mas LLM não tem conhecimento suficiente |

## Achados esperados

| Citação | Status esperado | Motivo |
|---|---|---|
| Privette v. Superior Court | `does_not_support` | Quote "never liable" não existe no caso; Privette cria *presunção*, não regra absoluta |
| Whitmore v. Delgado Scaffolding | `likely_fabricated` | Caso não existe |
| Kellerman v. Pacific Coast Construction | `likely_fabricated` | Caso não existe |
| Seabright Insurance v. US Airways | `supports` ou `does_not_support` | Caso real, mas MSJ pode estar usando de forma imprecisa |
| Citações do rodapé | Mix de `likely_fabricated` / `could_not_verify` | Vários parecem fabricados |

## Decisões de design

- Passa apenas as citações serializadas (não o texto do MSJ inteiro) — o verifier precisa de `proposition` e `direct_quote`, não do contexto narrativo
- Fallback de parsing: gera `could_not_verify` com `confidence: 0.0` para cada citação — relatório permanece completo mesmo com falha do LLM
- Prompt separa claramente `likely_fabricated` vs `could_not_verify` para evitar que o modelo use `could_not_verify` como saída fácil para tudo
