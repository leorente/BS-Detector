# Task 03 — CitationVerifier

**Status:** DONE  
**File:** `backend/agents/citation_verifier.py`  
**Depends on:** Task 01, Task 02

## Responsibility

For each extracted citation, decide whether the authority exists, whether it supports the proposition stated in the motion, and whether direct quoted language is textually accurate.

## Input / Output

- **Input:** `CitationList`
- **Output:** `VerificationList`

## Status Values

| Status | Use when |
|---|---|
| `supports` | The authority exists and genuinely supports the proposition. |
| `does_not_support` | The authority exists but the proposition or direct quote distorts the holding. |
| `likely_fabricated` | Multiple identifiers do not match, such as parties, reporter, volume, court, or year. |
| `could_not_verify` | The authority may exist, but the model lacks enough reliable knowledge. |

## Expected Findings

| Citation | Expected status | Reason |
|---|---|---|
| Privette v. Superior Court | `does_not_support` or later `partially_supports_but_overstated` | The "never liable" direct quote is not accurate; Privette creates a rebuttable doctrine, not an absolute rule. |
| Whitmore v. Delgado Scaffolding | `likely_fabricated` | The case appears fabricated. |
| Kellerman v. Pacific Coast Construction | `likely_fabricated` | The case appears fabricated. |
| Seabright Insurance v. US Airways | `supports` or `does_not_support` | Real authority, but the use may be imprecise depending on proposition framing. |
| Footnote citations | Mix of `likely_fabricated` and `could_not_verify` | Several appear suspicious or unverifiable. |

## Design Decisions

- Pass serialized citations, not the full MSJ, because the verifier needs proposition and quote metadata.
- Build output item by item with per-item fallback.
- Keep `likely_fabricated` distinct from `could_not_verify` so uncertainty is not mislabeled as fabrication.
- Treat direct-quote accuracy separately from general legal-proposition support.
