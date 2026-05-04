# Task 15 — CourtListener Citation Verification Tool

**Status:** DEFERRED — future improvement  
**Priority:** Low  
**Affects:** `backend/agents/citation_verifier.py`, `backend/models/schemas.py`, `backend/tools/courtlistener.py`  
**Depends on:** Task 14 recommended

## Why

The README asks the system to verify whether cited authority exists, supports the proposition, and contains any quoted language attributed to it. Today, CitationVerifier depends on model knowledge unless an external legal source is connected. CourtListener would make citation and quote verification more defensible.

## Implementation

1. Add optional configuration:
   - `COURTLISTENER_API_TOKEN=`

2. Create `backend/tools/courtlistener.py`:
   - `search_case(case_name: str, citation_string: str) -> CourtListenerCase | None`
   - `fetch_opinion_text(cluster_or_opinion_id: str) -> str | None`
   - `quote_in_opinion(quote: str, opinion_text: str) -> bool`
   - Short timeouts and clean fallback behavior.

3. Add optional schema fields if useful:
   - `external_source`
   - `external_url`
   - `external_quote_match`

4. Update CitationVerifier:
   - Try CourtListener first.
   - If a case and opinion text are found, check existence and direct quote before LLM legal analysis.
   - If the API fails or returns no match, keep the current model-only fallback.

## Acceptance Criteria

- The project still runs without a CourtListener token.
- With a token, Privette quote accuracy can be checked against external text.
- Findings identify the external source when used.
- Network/API failures do not crash the pipeline.
- Eval remains runnable with one command.

## Validation

```bash
docker compose exec backend python evals/run_evals.py
docker compose logs -f backend
```
