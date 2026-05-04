# Task 13 — Reflection

**Status:** DONE  
**File:** `docs/REFLECTION.md`  
**Depends on:** Prior tasks

## Goal

Write the final interview reflection with three sections, each two to three short paragraphs.

## Section 1 — Why This Agent Decomposition?

Cover:

- Non-overlapping responsibilities across agents.
- Why extraction is separate from verification.
- Why confidence scoring is a separate layer.
- Why the orchestrator uses function calling instead of a hardcoded sequence.

## Section 2 — Known Limitations and Tradeoffs

Cover:

- Citation verification depends on model knowledge without Westlaw/Lexis or a legal API.
- Footnote citation blocks are hard to verify exhaustively.
- Quote verification, including Privette-style altered quotes, can be inconsistent without external sources or few-shot examples.
- Hallucination rate is strongest for fact checks because those use a closed document set.
- Low temperature improves repeatability but does not remove all variation.

## Section 3 — What I Would Do Differently

Cover:

- Add CourtListener or another primary legal-source tool.
- Parallelize CitationVerifier and FactChecker with `asyncio.gather`.
- Add few-shot examples for altered legal quotes.
- Expand the eval set with more real and synthetic motions.
- Cache citation verification results across runs.
