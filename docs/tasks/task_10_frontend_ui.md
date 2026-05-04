# Task 10 — Frontend UI

**Status:** PENDING  
**File:** `frontend/src/App.jsx`  
**Depends on:** Task 08 (endpoint retornando report completo)

## Responsabilidade

Substitui o dump de JSON bruto por uma interface estruturada que apresenta o relatório em cards legíveis, com badges de status, barras de confiança, e o memo judicial em destaque.

## Componentes

```
App
├── AnalyzeButton + LoadingSpinner
├── ReportView
│   ├── SummaryBar          — contagens: N flags, avg confidence, N critical
│   ├── JudicialMemo        — blockquote estilizado, primeiro no relatório
│   ├── CitationFindings    — lista de CitationCard
│   │   └── CitationCard    — badge de status, confidence bar, reasoning colapsável
│   └── FactCheckFindings   — lista de FactCheckCard
│       └── FactCheckCard   — claim vs evidence, badge inconsistent/consistent
└── ErrorState
```

## Status badge colors

| Status | Cor |
|---|---|
| `likely_fabricated` | vermelho `#dc2626` |
| `does_not_support` | laranja `#ea580c` |
| `inconsistent` | vermelho `#dc2626` |
| `could_not_verify` | cinza `#6b7280` |
| `supports` / `consistent` | verde `#16a34a` |

## Confidence bar

Barra horizontal 0–100% com cor proporcional ao score:
- > 70%: vermelho (alta confiança no problema)
- 40–70%: laranja
- < 40%: cinza

## Ordenação

Findings ordenados por `confidence` desc (mais certos primeiro). O ScoredReport já vem ordenado do backend — o frontend só precisa renderizar na ordem recebida.

## Decisões de design

- Sem biblioteca de UI (sem MUI, sem Chakra) — CSS inline para manter o build simples e sem deps extras
- `reasoning` colapsável por padrão — o relatório não fica sobrecarregado visualmente mas o detalhe está acessível
- Mobile-responsive: max-width 960px, cards stack em coluna
- O frontend nunca mostra JSON bruto — se `report` tem formato inesperado, mostra ErrorState
