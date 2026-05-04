# Task 02 — CitationExtractor

**Status:** DONE  
**File:** `backend/agents/citation_extractor.py`  
**Depends on:** Task 01 (schemas)

## Responsabilidade

Lê o texto bruto do MSJ e extrai todas as citações legais e quotes diretas. Não verifica nada — só mapeia o que está no documento.

## Input / Output

- **Input:** `str` (texto do MSJ)
- **Output:** `CitationList`

## Citações esperadas no MSJ

| # | Caso | Seção |
|---|---|---|
| c1 | Privette v. Superior Court, 5 Cal.4th 689 (1993) | III.A — com quote direto |
| c2 | Whitmore v. Delgado Scaffolding Co., 334 F. Supp. 2d 1189 (C.D. Cal. 2004) | III.A |
| c3 | Kellerman v. Pacific Coast Construction, 887 F.2d 1204 (9th Cir. 1991) | III.B — com quote direto |
| c4 | Seabright Insurance Co. v. US Airways, 52 Cal.4th 590 (2011) | III.B |
| c5–c10 | Torres, Blackwell, Dixon, Okafor, Nguyen, Reeves | Footnote 1 |

## Decisões de design

- Campo `proposition`: copia a sentença do MSJ que introduz a citação — não interpreta, copia
- Campo `direct_quote`: extrai o texto entre aspas atribuído ao caso; null se não houver
- Campo `location_in_doc`: seção/subseção onde aparece (importante para o relatório final)
- Footnotes incluídas — 7 citações no rodapé seriam ignoradas sem instrução explícita
