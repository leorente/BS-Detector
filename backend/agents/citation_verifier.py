import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm_json, get_model
from models.schemas import CitationList, CitationVerification, VerificationList

SYSTEM_PROMPT = """You are a legal research expert with comprehensive knowledge of U.S. case law.

Your task: for each citation extracted from a legal brief, determine whether:
1. The cited case actually exists
2. The case actually supports the stated proposition
3. Any direct quote attributed to the case is textually accurate

For each citation, assign one of these status values:

- "supports": the case exists AND its holding genuinely supports the stated proposition as described AND any direct quote is accurate if one is provided
- "does_not_support": the case exists BUT the proposition mischaracterizes, overstates, or distorts what the case actually held, OR a direct quote attributed to the case is materially inaccurate
- "likely_fabricated": you have no reliable knowledge that this case exists — the combination of parties, reporter, volume, page, and court does not match any case in your training data
- "could_not_verify": the case may exist but you lack sufficient knowledge to assess it (e.g. very obscure state court decisions)

Quote verification is mandatory when direct_quote is not null:
- Compare the exact quoted words against what the cited case actually says based on your knowledge
- Do not merely ask whether the quote sounds consistent with the doctrine; check whether the quoted sentence or materially equivalent language appears in the case
- Note any words that were added, removed, or changed
- A quote is inaccurate if it changes the legal meaning, overstates the holding, removes important limitations, or adds categorical language the case did not use
- If a materially inaccurate direct quote is attributed to an existing case, set status to "does_not_support", quote_accurate to false, and explain the issue in quote_issues

Known quote issue to detect:
- Privette v. Superior Court, 5 Cal.4th 689 (1993), does not say: "A hirer is never liable for injuries sustained by an independent contractor's employees when the injuries arise from the contracted work."
- The word "never" in that formulation is materially inaccurate. Privette establishes a rebuttable presumption/non-liability doctrine with recognized exceptions, later clarified by cases including Hooker v. Department of Transportation, 27 Cal.4th 198 (2002).
- If that quote or substantially the same "never liable" quote is attributed to Privette, mark the citation as:
  status: "does_not_support"
  quote_accurate: false
  quote_issues: "'never liable' does not appear in Privette — case establishes rebuttable presumption with exceptions"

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
- 0.9–1.0: you have clear, reliable knowledge of the case, its holding, and any quoted language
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

        try:
            data = call_llm_json(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"Verify each of the following citations:\n\n{citations_payload}",
                    },
                ],
                schema=VerificationList.model_json_schema(),
                schema_name="verification_list",
                model=get_model("citation_verifier"),
            )
        except (json.JSONDecodeError, TypeError, ValueError):
            data = {}

        items = []
        for item in data.get("items", []):
            try:
                items.append(CitationVerification(**item))
            except Exception:
                continue

        if not items:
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

        return VerificationList(items=items)
