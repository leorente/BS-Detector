# Task 02 — CitationExtractor

**Status:** DONE  
**File:** `backend/agents/citation_extractor.py`  
**Depends on:** Task 01

## Responsibility

Read the raw Motion for Summary Judgment and extract all legal citations and direct quotes. This agent does not verify anything; it only maps what appears in the document.

## Input / Output

- **Input:** MSJ text as `str`
- **Output:** `CitationList`

## Expected MSJ Citations

| # | Authority | Section |
|---|---|---|
| c1 | Privette v. Superior Court, 5 Cal.4th 689 (1993) | III.A, with direct quote |
| c2 | Whitmore v. Delgado Scaffolding Co., 334 F. Supp. 2d 1189 (C.D. Cal. 2004) | III.A |
| c3 | Kellerman v. Pacific Coast Construction, 887 F.2d 1204 (9th Cir. 1991) | III.B, with direct quote |
| c4 | Seabright Insurance Co. v. US Airways, 52 Cal.4th 590 (2011) | III.B |
| c5-c10 | Torres, Blackwell, Dixon, Okafor, Nguyen, Reeves | Footnote 1 |

## Design Decisions

- `proposition` copies the sentence that introduces the citation instead of interpreting it.
- `direct_quote` extracts quoted text attributed to the authority, or `null` when no quote exists.
- `location_in_doc` records the section or footnote where the citation appears.
- Footnotes are explicitly included because dense footnote citation blocks are easy to miss.
