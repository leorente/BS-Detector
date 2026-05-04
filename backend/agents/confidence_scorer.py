import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm_json, get_model
from models.schemas import (
    FactCheckList,
    ScoredFinding,
    ScoredReport,
    VerificationList,
)

SYSTEM_PROMPT = """You are a legal analyst reviewing flagged findings from a document verification pipeline.

You will receive a list of findings — each is either a citation verification or a fact check that identified a potential problem in a legal brief.

For each finding, produce:
- finding_id: same id as the input ("c1", "f2", etc.)
- description: one concise sentence summarizing the problem (20–30 words max), written for a legal audience
- confidence: a float 0.0–1.0 reflecting how certain the finding is
  - 0.9–1.0: direct textual contradiction with explicit evidence
  - 0.7–0.9: strong indication but some ambiguity
  - 0.4–0.7: plausible but limited supporting evidence
  - 0.0–0.4: speculative or unverifiable
- reasoning: one or two sentences explaining why this confidence level was assigned

Rules:
- Do NOT re-verify findings — accept the input as-is and only score it
- If a finding's existing confidence seems well-supported, keep it in the same range
- If the evidence quoted is vague or indirect, lower the confidence
- Focus on the strength of the evidence, not on whether you agree with the finding

Return ONLY valid JSON:
{
  "scored": [
    {
      "finding_id": "...",
      "description": "...",
      "confidence": 0.0,
      "reasoning": "..."
    }
  ]
}"""

SCORED_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "scored": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "finding_id": {"type": "string"},
                    "description": {"type": "string"},
                    "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                    "reasoning": {"type": "string"},
                },
                "required": ["finding_id", "description", "confidence", "reasoning"],
            },
        },
    },
    "required": ["scored"],
}


_SEVERITY_RULES: dict[tuple[str, str], str] = {
    ("citation_verification", "likely_fabricated"): "critical",
    ("citation_verification", "does_not_support"): "high",
    ("citation_verification", "partially_supports_but_overstated"): "high",
    ("citation_verification", "could_not_verify"): "medium",
    ("fact_check", "inconsistent"): "critical",
    ("fact_check", "requires_legal_analysis"): "high",
    ("fact_check", "partially_supported"): "low",
    ("fact_check", "could_not_verify"): "low",
}


def _severity(finding_type: str, status: str) -> str:
    return _SEVERITY_RULES.get((finding_type, status), "low")


def _collect_flagged(
    verifications: VerificationList,
    fact_checks: FactCheckList,
) -> list[tuple[str, str, str, float, object]]:
    """Return (id, type, status, confidence, source_obj) for non-passing findings."""
    flagged: list[tuple[str, str, str, float, object]] = []

    for v in verifications.items:
        if v.status != "supports":
            flagged.append((v.citation_id, "citation_verification", v.status, v.confidence, v))

    for f in fact_checks.items:
        if f.finding != "consistent":
            flagged.append((f.fact_id, "fact_check", f.finding, f.confidence, f))

    return flagged


def _build_payload(flagged: list) -> str:
    items = []
    for finding_id, finding_type, status, confidence, source in flagged:
        if finding_type == "citation_verification":
            items.append({
                "finding_id": finding_id,
                "type": finding_type,
                "status": status,
                "existing_confidence": confidence,
                "case_name": source.case_name,
                "proposition": source.proposition,
                "reasoning": source.reasoning,
                "quote_issues": source.quote_issues,
            })
        else:
            items.append({
                "finding_id": finding_id,
                "type": finding_type,
                "status": status,
                "existing_confidence": confidence,
                "claim_in_msj": source.claim_in_msj,
                "evidence": source.evidence,
                "source_document": source.source_document,
                "reasoning": source.reasoning,
            })
    return json.dumps(items, indent=2)


class ConfidenceScorer:
    def run(
        self,
        verifications: VerificationList,
        fact_checks: FactCheckList,
    ) -> ScoredReport:
        flagged = _collect_flagged(verifications, fact_checks)

        if not flagged:
            return ScoredReport(items=[])

        try:
            data = call_llm_json(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": _build_payload(flagged)},
                ],
                schema=SCORED_RESPONSE_SCHEMA,
                schema_name="scored_response",
                model=get_model("confidence_scorer"),
            )
            scored_map = {s["finding_id"]: s for s in data.get("scored", [])}
        except (json.JSONDecodeError, TypeError, ValueError):
            scored_map = {}

        results: list[ScoredFinding] = []
        for i, (finding_id, finding_type, status, base_confidence, source) in enumerate(flagged):
            scored = scored_map.get(finding_id, {})
            results.append(
                ScoredFinding(
                    finding_id=finding_id,
                    type=finding_type,
                    description=scored.get("description", f"{status} — {finding_id}"),
                    confidence=scored.get("confidence", base_confidence),
                    severity=_severity(finding_type, status),
                    reasoning=scored.get("reasoning", ""),
                    source_finding=source,
                )
            )

        results.sort(key=lambda x: x.confidence, reverse=True)
        return ScoredReport(items=results)
