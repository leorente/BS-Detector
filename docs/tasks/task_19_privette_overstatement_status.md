# Task 19 — Privette Overstatement Status

**Status:** PENDING  
**Priority:** High  
**Affects:** `backend/models/schemas.py`, `backend/agents/citation_verifier.py`, `backend/agents/confidence_scorer.py`, `backend/evals/ground_truth.json`, report renderers  
**Depends on:** Task 14

## Why This Matters

The current Privette finding is directionally correct but still legally imprecise. The moderate proposition that a hirer is presumptively not liable under Privette is defensible. The actual issue is that the Motion attributes an absolute direct quote, "A hirer is never liable...", and frames the doctrine without exceptions.

The report should avoid saying Privette does not support the entire proposition when the better finding is that Privette partially supports the premise but the Motion overstates it.

## Proposed Status

Add a citation status:

```json
{
  "status": "partially_supports_but_overstated",
  "issue": "The citation supports a general Privette presumption of hirer non-liability, but the direct quote and Motion's framing overstate the doctrine as absolute."
}
```

## Implementation Steps

1. Extend `CitationVerification.status`:
   - Add `partially_supports_but_overstated`

2. Update `CitationVerifier` prompt:
   - Use this status when the case supports the general doctrine but the quote/framing materially overstates it.
   - Privette should use this status for the "never liable" quote.

3. Update severity mapping:
   - `partially_supports_but_overstated` should usually be `high`, not `critical`.

4. Update colors:
   - Use orange for overstatement, distinct from fabricated citations.

5. Update eval keywords if needed:
   - The Privette flaw should still count as caught.

## Acceptance Criteria

- Privette is no longer reported as a blanket `does_not_support` finding when the moderate proposition is supportable.
- The report clearly states that the direct quote and framing are the problem.
- Eval recall remains >= 83.3%.
- The judicial memo describes the Privette issue as overstatement, not total non-support.

## Test Command

```bash
docker compose exec backend python evals/run_evals.py
```
