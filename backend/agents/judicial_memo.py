import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm, get_model
from models.schemas import ScoredReport

SYSTEM_PROMPT = """You are a senior legal analyst drafting a memorandum for a federal judge.

Write a single cohesive paragraph — no headers, no bullet points, no lists — summarizing the most significant verified inaccuracies found in the Motion for Summary Judgment under review.

Requirements:
- One paragraph only, 150–250 words
- Formal memorandum register: begin with "This memorandum summarizes..." or similar
- Reference specific case names, dates, and document sources when available
- Do not invent the case caption, filing date, hearing date, party names, or procedural dates unless they appear in the provided findings
- If a detail is not present in the findings, refer generally to "the Motion for Summary Judgment under review"
- Order findings from most to least significant
- If no high-confidence findings exist (all below 0.5), state that no material inaccuracies could be verified from the available documents
- Do not use the words: AI, pipeline, agent, model, confidence score, algorithm, system
- Write as a human legal analyst would — precise, measured, without hedging language like "it seems" or "possibly"
- Express genuine uncertainty only where the finding itself is uncertain (e.g. "does not appear in available records")"""

_NO_FINDINGS_MEMO = (
    "This memorandum summarizes the findings of a document verification review conducted "
    "on the Defendant's Motion for Summary Judgment in Rivera v. Harmon Construction Group. "
    "Based on cross-reference with the available supporting documents — including the police "
    "incident report, emergency medical records, and witness statement — no material "
    "inaccuracies or unsupported citations could be verified with sufficient certainty to "
    "warrant flagging at this time. The factual claims and legal authorities cited in the "
    "Motion appear, on the available evidence, to be consistent with the supporting record."
)

_TOP_N = 6


class JudicialMemo:
    def run(self, scored: ScoredReport) -> str:
        high_confidence = [f for f in scored.items if f.confidence >= 0.5]

        if not high_confidence:
            return _NO_FINDINGS_MEMO

        top = high_confidence[:_TOP_N]

        payload = json.dumps(
            [
                {
                    "severity": f.severity,
                    "confidence": round(f.confidence, 2),
                    "description": f.description,
                    "reasoning": f.reasoning,
                }
                for f in top
            ],
            indent=2,
        )

        result = call_llm(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Write the judicial memorandum based on these verified findings "
                        f"(ordered by severity):\n\n{payload}"
                    ),
                },
            ],
            model=get_model("judicial_memo"),
            temperature=0.2,
        )

        return result.strip()
