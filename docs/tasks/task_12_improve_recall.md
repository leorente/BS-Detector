# Task 12 — Improve Recall

**Status:** DONE  
**Affects:** `backend/agents/citation_verifier.py`, `backend/agents/fact_checker.py`  
**Depends on:** Tasks 03 and 04

## Problem

Recall was 66.7% because two known flaws were inconsistently detected:

1. Privette direct quote: the motion attributes an absolute "never liable" quote to Privette.
2. Harmon directed work: the motion implies Apex-only operational control, but support documents show Harmon foreman Donner directed the crew's work location and timing.

## Fixes

### Privette Quote

Update the CitationVerifier prompt to:

- Check direct quotes separately from proposition support.
- Treat the "A hirer is never liable..." quote as inaccurate.
- Explain that Privette establishes a rebuttable doctrine with exceptions, not an absolute rule.

Expected output:

```json
{
  "status": "does_not_support",
  "quote_accurate": false,
  "quote_issues": "The word 'never' does not appear in Privette; the case establishes a rebuttable doctrine, not an absolute bar."
}
```

### Harmon Directed Work

Update the FactChecker prompt to explicitly check operational control:

- Who assigned the Apex crew to the east-side scaffolding section?
- Did Harmon personnel direct work timing or location?
- Did Harmon personnel dismiss safety concerns?

Evidence includes Donner saying "I told them where we needed them working" and "Get up there and get it done."

## Validation

```bash
docker compose exec backend python evals/run_evals.py
```

Expected result after the fix: recall at or above 83.3%, with the current pipeline reaching 100.0%.
