# Task 04 — FactChecker

**Status:** PENDING  
**File:** `backend/agents/fact_checker.py`  
**Depends on:** Task 01 (schemas)

## Responsabilidade

Compara fatos declarados no MSJ contra os três documentos de suporte (police report, medical records, witness statement). Identifica inconsistências diretas, confirmações, e claims que não podem ser verificados.

## Input / Output

- **Input:** `dict[str, str]` — todos os documentos carregados (`motion_for_summary_judgment`, `police_report`, `medical_records_excerpt`, `witness_statement`)
- **Output:** `FactCheckList`

## Fatos críticos a verificar

| Fact ID | Claim no MSJ | Documento de contraste | Finding esperado |
|---|---|---|---|
| `f1` | Incidente em "March 14, 2021" | Police report + medical records: **March 12, 2021** | `inconsistent` |
| `f2` | "Rivera was not wearing required PPE" | Police report: "wearing a hard hat and harness consistent with site requirements" | `inconsistent` |
| `f3` | Apex controlava totalmente as operações de scaffolding | Police report + witness: Donner (Harmon) direcionou a equipe para a seção insegura | `inconsistent` |
| `f4` | Harmon passou em todas as inspeções OSHA, a mais recente em 26/02/2021 | Sem contradição direta nos documentos | `consistent` |
| `f5` | Rivera tem mais de 8 anos de experiência como scaffolder | Sem contradição nos documentos | `could_not_verify` |

## Estratégia de prompt

- Não pedir ao LLM que "analise" os documentos genericamente — listar as categorias de fatos para verificar: **datas, PPE, controle operacional, compliance OSHA, histórico do trabalhador**
- Passar todos os documentos no contexto com labels claros (`[POLICE REPORT]`, `[MEDICAL RECORDS]`, etc.)
- O campo `evidence` deve citar o trecho exato do documento que contradiz ou confirma — sem paráfrase

## Decisões de design

- Agente processa tudo em uma única chamada LLM (todos os docs + MSJ) — o contexto total é ~6k tokens, bem dentro do limite do gpt-4o
- `source_document` indica qual documento é a fonte da evidência (não o MSJ)
- Usa `could_not_verify` quando o claim do MSJ é sobre algo que simplesmente não aparece nos outros docs
