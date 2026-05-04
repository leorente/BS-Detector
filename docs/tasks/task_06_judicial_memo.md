# Task 06 — JudicialMemo

**Status:** DONE  
**File:** `backend/agents/judicial_memo.py`  
**Depends on:** Task 01, Task 05

## Responsibility

Synthesize the highest-value findings into one formal paragraph for a judge. This is the only agent whose final output is prose rather than JSON.

## Input / Output

- **Input:** `ScoredReport`, using the highest-confidence and highest-value findings.
- **Output:** One paragraph as `str`.

## Output Requirements

- One cohesive paragraph, without bullets or headings.
- Maximum target length of roughly 250 words.
- Formal legal-memo tone.
- Mention the strongest findings and their evidence.
- Do not invent case captions, dates, procedural facts, or legal conclusions beyond the findings.
- If there are no meaningful verified findings, state that no verifiable inconsistencies were identified.

## Prompt Strategy

- Pass serialized top findings with description, confidence, severity, evidence, and reasoning.
- Write for a judicial audience, not for a pipeline operator.
- Do not mention AI, agents, tools, confidence scores, or implementation details.
- Prefer verified critical/high findings over low-value `could_not_verify` findings.
