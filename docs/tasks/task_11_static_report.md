# Task 11 — Static Report Generator

**Status:** DONE  
**File:** `backend/generate_report.py`  
**Depends on:** Task 07 (Orchestrator)

## Responsabilidade

Script standalone que roda o pipeline e grava o relatório como `reports/report_<timestamp>.json` e `reports/report_latest.html` — permite revisar o output sem frontend rodando.

## Usage

```bash
cd backend
python generate_report.py
# Abre reports/report_latest.html no browser
```

## O que gerar

1. `reports/report_<timestamp>.json` — VerificationReport completo serializado
2. `reports/report_latest.html` — HTML self-contained com:
   - Summary stats (cards no topo)
   - Judicial memo em destaque
   - Tabela de citation findings com status colorido
   - Tabela de fact checks com claim vs evidence
   - Lista de scored findings por confidence
   - Pipeline errors se houver

## HTML sem dependências externas

- CSS inline, zero JS frameworks
- Cores de status: vermelho (#dc2626) para fabricated/inconsistent, laranja (#ea580c) para does_not_support, cinza (#6b7280) para could_not_verify, verde (#16a34a) para supports/consistent
- Print-friendly (sem backgrounds em @media print)
