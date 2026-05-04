import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm
from models.schemas import CitationList, CitationVerification, VerificationList

SYSTEM_PROMPT = """You are a legal research expert with comprehensive knowledge of U.S. case law.

Your task: for each citation extracted from a legal brief, determine whether:
1. The cited case actually exists
2. The case actually supports the stated proposition
3. Any direct quote attributed to the case is textually accurate

For each citation, assign one of these status values:

- "supports": the case exists AND its holding genuinely supports the stated proposition as described
- "does_not_support": the case exists BUT the proposition mischaracterizes, overstates, or distorts what the case actually held
- "likely_fabricated": you have no reliable knowledge that this case exists — the combination of parties, reporter, volume, page, and court does not match any case in your training data
- "could_not_verify": the case may exist but you lack sufficient knowledge to assess it (e.g. very obscure state court decisions)

For quote accuracy (when direct_quote is present):
- Compare the quoted text against what the case actually says based on your knowledge
- Note any words that were added, removed, or changed
- A quote is inaccurate if it changes the legal meaning, even if most words match

Important distinctions:
- Use "likely_fabricated" when multiple identifiers are wrong (wrong court, non-existent reporter volume, parties unknown) — not just when you're uncertain
- Use "could_not_verify" when you simply don't have enough information
- Never fabricate reasoning — if unsure, say so explicitly in the reasoning field

Return ONLY valid JSON, no prose:
{
  "items": [
    {
      "citation_id": "c1",
      "case_name": "...",
      "citation_string": "...",
      "proposition": "...",
      "status": "supports" | "does_not_support" | "likely_fabricated" | "could_not_verify",
      "confidence": 0.0 to 1.0,
      "reasoning": "...",
      "quote_accurate": true | false | null,
      "quote_issues": "..." or null
    }
  ]
}

Confidence guide:
- 0.9–1.0: you have clear, reliable knowledge of the case and its holding
- 0.6–0.9: strong indication but some uncertainty
- 0.3–0.6: limited knowledge, best-effort assessment
- 0.0–0.3: very uncertain, status is mostly "could_not_verify" """


class CitationVerifier:
    def run(self, citations: CitationList) -> VerificationList:
        if not citations.citations:
            return VerificationList(items=[])

        citations_payload = json.dumps(
            [c.model_dump() for c in citations.citations],
            indent=2,
        )

        raw = call_llm(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Verify each of the following citations:\n\n{citations_payload}",
                },
            ]
        )

        try:
            data = json.loads(raw)
            return VerificationList(
                items=[CitationVerification(**item) for item in data.get("items", [])]
            )
        except (json.JSONDecodeError, TypeError, ValueError):
            return VerificationList(items=[
                CitationVerification(
                    citation_id=c.id,
                    case_name=c.case_name,
                    citation_string=c.citation_string,
                    proposition=c.proposition,
                    status="could_not_verify",
                    confidence=0.0,
                    reasoning="Verification agent failed to parse LLM response.",
                )
                for c in citations.citations
            ])
