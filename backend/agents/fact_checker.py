import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm_json, get_model
from models.schemas import FactCheck, FactCheckList

_FALLBACK_FACT_REASONING: dict[str, str] = {
    "consistent": "The supporting documents corroborate this claim.",
    "inconsistent": "A supporting document directly contradicts this claim.",
    "partially_supported": "The supporting documents confirm part of this claim, but cannot verify the specific detail asserted.",
    "requires_legal_analysis": "Supporting documents contain evidence that undermines this claim, but the legal conclusion depends on further analysis.",
    "could_not_verify": "The claim could not be confirmed or contradicted from the available supporting documents.",
}


def _fallback_fact_reasoning(finding: str) -> str:
    return _FALLBACK_FACT_REASONING.get(finding, "Reasoning not provided by fact-checking agent.")


SYSTEM_PROMPT = """You are a forensic legal analyst. Your task is to cross-reference factual claims made in a Motion for Summary Judgment (MSJ) against three supporting documents: a police report, medical records, and a witness statement.

For each factual claim you identify in the MSJ, compare it against what the supporting documents actually say.

Categories of facts to check — focus on these:
1. DATES: Any date mentioned (incident date, filing date, inspection dates)
2. PPE / SAFETY EQUIPMENT: What protective equipment Rivera was or was not wearing
3. OPERATIONAL CONTROL: Who directed the work, who was responsible for scaffolding safety
4. OSHA / REGULATORY COMPLIANCE: Harmon's compliance record and inspection history
5. INJURY DESCRIPTION: What injuries Rivera sustained and how they are described
6. WORKER BACKGROUND: Rivera's experience, certification, employment status

Operational control checks must be explicit and rigorous:
- Ask who assigned the Apex crew to the specific east-side scaffolding section that collapsed
- Ask whether any Harmon personnel directed work timing or location on the day of the incident
- Treat evidence that Ray Donner or another Harmon employee directed Rivera's crew to a specific location or told them to proceed as contradicting any MSJ implication that Apex had total operational control
- Police report evidence to look for includes Donner directing Rivera and his crew to begin work on the east-side scaffolding section and saying, "I told them where we needed them working"
- Witness statement evidence to look for includes Donner dismissing concerns and saying, "Get up there and get it done"

For each fact check, assign:
- finding: "consistent" | "inconsistent" | "partially_supported" | "requires_legal_analysis" | "could_not_verify"
  - "consistent": supporting documents fully corroborate the MSJ claim — every specific detail can be confirmed
  - "inconsistent": supporting documents directly contradict a factual MSJ claim
  - "partially_supported": a supporting document confirms part of the claim (e.g. job title, general role) but does not verify a specific detail (e.g. years of experience, a specific qualification) — use this when the evidence is real but incomplete, not when the claim is wrong
  - "requires_legal_analysis": supporting documents materially undermine a legal/operational inference in the MSJ, but do not directly disprove the literal factual claim
  - "could_not_verify": the claim cannot be confirmed or denied from the provided documents at all
- confidence: 0.0 to 1.0
  - 0.9–1.0: explicit, direct textual contradiction or confirmation
  - 0.6–0.85: strong implication or requires_legal_analysis finding
  - 0.3–0.6: partial or indirect evidence
  - 0.0–0.3: very limited basis
- evidence: copy the EXACT text from the supporting document that contradicts or confirms — do not paraphrase
- source_document: which document contains the evidence ("police_report", "medical_records_excerpt", "witness_statement")
- reasoning: one concise sentence explaining why this is a direct contradiction, a legal-control issue, or only unverified

Rules:
- Only use "consistent" when the supporting documents confirm every specific detail in the claim, not just the general category. For example: if the MSJ claims Rivera has "over eight years of experience" and the police report only states his occupation as "Journeyman Scaffolder", use "partially_supported" — the occupation is confirmed but the years are not.
- Only use "inconsistent" for genuine factual contradictions — do not use it for differences in emphasis or legal interpretation
- Use "requires_legal_analysis" for operational-control and Privette-adjacent issues where the documents show Harmon personnel directed timing/location or ignored safety concerns, but responsibility/control is not a simple binary fact
- For the Apex/Harmon scaffolding-control issue, do not say Donner directing the crew proves Apex had no responsibility. Instead, say the evidence materially undermines the MSJ's total-control framing and requires legal analysis under Privette exceptions
- If multiple documents contradict the same claim, create one fact check per document
- Use "could_not_verify" when the claim is about something absent from all three supporting documents
- For OSHA/IIPP/inspection claims absent from the documents, use "could_not_verify" and explain that the provided documents do not corroborate the IIPP or February 26, 2021 OSHA inspection claim; do not imply the claim is false without evidence
- Never invent evidence — if no direct quote exists, lower the confidence

Return ONLY valid JSON:
{
  "items": [
    {
      "fact_id": "f1",
      "claim_in_msj": "...",
      "source_document": "police_report" | "medical_records_excerpt" | "witness_statement",
      "finding": "consistent" | "inconsistent" | "partially_supported" | "requires_legal_analysis" | "could_not_verify",
      "confidence": 0.0,
      "evidence": "exact quote from source document",
      "reasoning": "..."
    }
  ]
}"""


def _build_user_message(documents: dict[str, str]) -> str:
    msj = documents.get("motion_for_summary_judgment", "")
    police = documents.get("police_report", "")
    medical = documents.get("medical_records_excerpt", "")
    witness = documents.get("witness_statement", "")

    return f"""[MOTION FOR SUMMARY JUDGMENT]
{msj}

[POLICE REPORT]
{police}

[MEDICAL RECORDS]
{medical}

[WITNESS STATEMENT]
{witness}"""


class FactChecker:
    def run(self, documents: dict[str, str]) -> FactCheckList:
        if not documents.get("motion_for_summary_judgment", "").strip():
            return FactCheckList(items=[])

        try:
            data = call_llm_json(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": _build_user_message(documents)},
                ],
                schema=FactCheckList.model_json_schema(),
                schema_name="fact_check_list",
                model=get_model("fact_checker"),
            )
        except (json.JSONDecodeError, TypeError, ValueError):
            return FactCheckList(items=[])

        items = []
        for item in data.get("items", []):
            try:
                if not item.get("reasoning"):
                    item["reasoning"] = _fallback_fact_reasoning(item.get("finding", "could_not_verify"))
                items.append(FactCheck(**item))
            except Exception:
                continue

        return FactCheckList(items=items)
