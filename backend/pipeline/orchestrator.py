import json
import logging
import os
import sys
import time
from pathlib import Path
from statistics import mean

from dotenv import load_dotenv
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).parent.parent))
load_dotenv()

from agents.citation_extractor import CitationExtractor
from agents.citation_verifier import CitationVerifier
from agents.fact_checker import FactChecker
from agents.confidence_scorer import ConfidenceScorer
from agents.judicial_memo import JudicialMemo
from llm import get_model, supports_temperature
from models.schemas import (
    CitationList,
    FactCheckList,
    ReportSummary,
    ScoredReport,
    VerificationList,
    VerificationReport,
)

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

_pipeline_logger = logging.getLogger("pipeline")
_pipeline_logger.setLevel(logging.INFO)
_pipeline_logger.propagate = False

if not _pipeline_logger.handlers:
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    file_handler = logging.FileHandler(LOG_DIR / "pipeline.log")
    file_handler.setFormatter(formatter)
    _pipeline_logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    _pipeline_logger.addHandler(stream_handler)


def _log_event(event: str, **fields) -> None:
    payload = " ".join(f"{key}={json.dumps(value, ensure_ascii=False)}" for key, value in fields.items())
    _pipeline_logger.info("%s %s", event, payload)


def _status_counts(items, attr: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        value = getattr(item, attr, "unknown")
        counts[value] = counts.get(value, 0) + 1
    return counts


def _summarize_state(
    citations: CitationList,
    verifications: VerificationList,
    fact_checks: FactCheckList,
    scored: ScoredReport,
    memo: str,
) -> dict:
    return {
        "citations": len(citations.citations),
        "verifications": len(verifications.items),
        "verification_statuses": _status_counts(verifications.items, "status"),
        "fact_checks": len(fact_checks.items),
        "fact_findings": _status_counts(fact_checks.items, "finding"),
        "scored_findings": len(scored.items),
        "memo_words": len(memo.split()) if memo else 0,
    }


SYSTEM_PROMPT = """You are the orchestrator of a legal document verification pipeline. Your ultimate goal is to produce a complete, accurate, and defensible verification report that identifies inaccuracies in a Motion for Summary Judgment (MSJ).

You have five specialized tools. After each tool returns a result, you must evaluate whether that output is sufficient before proceeding. If a tool returns unexpectedly sparse or suspicious results, note it — you may call the tool again or flag the issue in your reasoning.

## Your final objective
Deliver a report that:
- Catches all material inaccuracies (fabricated citations, misquoted cases, factual contradictions with supporting documents)
- Does not fabricate findings — every flag must be grounded in evidence
- Expresses genuine uncertainty when verification is inconclusive

## Tool validation criteria — assess each result before proceeding

**extract_citations** → Expected: 8 or more citations (the MSJ contains inline citations AND a footnote block with 6+ cases). If fewer than 5 are found, the extraction likely missed the footnotes — flag this.

**verify_citations** → Expected: at least 2–3 citations flagged as "does_not_support" or "likely_fabricated". A result where all citations are marked "supports" is suspicious for this document and should be noted.

**check_facts** → Expected: at least 2 inconsistencies — the MSJ contains known factual contradictions with the supporting documents (dates, PPE status, operational control). If zero inconsistencies are returned, flag that the fact check may have been insufficiently thorough.

**score_findings** → Expected: findings ordered by confidence descending, with at least one "critical" severity item. If the scored list is empty despite previous tools finding issues, something went wrong upstream.

**generate_judicial_memo** → Expected: a single coherent paragraph of 150–250 words referencing specific case names and document sources. A memo shorter than 50 words or containing placeholder text is insufficient.

## Behavior
- After each tool call, briefly state what the result tells you and whether it meets the expected threshold
- If a result is insufficient, note why before continuing
- When all five tools have produced acceptable results, respond with only the word: DONE"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "extract_citations",
            "description": "Extract all legal citations and direct quotes from the Motion for Summary Judgment.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "verify_citations",
            "description": "Verify each extracted citation — does it exist and support the stated proposition?",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_facts",
            "description": "Cross-reference MSJ factual claims against the police report, medical records, and witness statement.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "score_findings",
            "description": "Rate all flagged findings by confidence and severity, ordered highest to lowest.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_judicial_memo",
            "description": "Write a one-paragraph judicial memorandum summarizing the top verified findings.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


class Pipeline:
    def __init__(self) -> None:
        self._client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self._extractor = CitationExtractor()
        self._verifier = CitationVerifier()
        self._fact_checker = FactChecker()
        self._scorer = ConfidenceScorer()
        self._memo_agent = JudicialMemo()

        self._documents: dict[str, str] = {}
        self._citations = CitationList(citations=[])
        self._verifications = VerificationList(items=[])
        self._fact_checks = FactCheckList(items=[])
        self._scored = ScoredReport(items=[])
        self._memo = ""
        self._errors: list[str] = []

    def run(self, documents: dict[str, str]) -> VerificationReport:
        run_started = time.monotonic()
        self._documents = documents
        self._errors = []

        _log_event(
            "pipeline.start",
            model=get_model("orchestrator"),
            documents=sorted(documents.keys()),
            document_chars={key: len(value) for key, value in documents.items()},
        )

        messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Begin the verification of the Motion for Summary Judgment."},
        ]

        iteration = 0
        while True:
            iteration += 1
            model = get_model("orchestrator")
            kwargs = {
                "model": model,
                "messages": messages,
                "tools": TOOLS,
            }
            if supports_temperature(model):
                kwargs["temperature"] = 0

            call_started = time.monotonic()
            _log_event(
                "orchestrator.request",
                iteration=iteration,
                model=model,
                messages=len(messages),
                tools=[tool["function"]["name"] for tool in TOOLS],
            )
            response = self._client.chat.completions.create(**kwargs)
            _log_event(
                "orchestrator.response",
                iteration=iteration,
                elapsed_ms=round((time.monotonic() - call_started) * 1000),
                tokens=response.usage.total_tokens if response.usage else None,
                finish_reason=response.choices[0].finish_reason,
            )

            choice = response.choices[0]
            messages.append(choice.message)

            if not choice.message.tool_calls:
                _log_event(
                    "orchestrator.done",
                    iteration=iteration,
                    message=(choice.message.content or "")[:500],
                )
                break

            for tool_call in choice.message.tool_calls:
                _log_event(
                    "tool.call",
                    iteration=iteration,
                    tool_call_id=tool_call.id,
                    name=tool_call.function.name,
                    arguments=tool_call.function.arguments,
                )
                result = self._dispatch(tool_call.function.name)
                _log_event(
                    "tool.result",
                    iteration=iteration,
                    tool_call_id=tool_call.id,
                    name=tool_call.function.name,
                    result=result,
                    state=_summarize_state(
                        self._citations,
                        self._verifications,
                        self._fact_checks,
                        self._scored,
                        self._memo,
                    ),
                )
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                })

        report = self._build_report()
        _log_event(
            "pipeline.finish",
            elapsed_ms=round((time.monotonic() - run_started) * 1000),
            summary=report.summary.model_dump(),
            errors=report.pipeline_errors,
        )
        return report

    def _dispatch(self, name: str) -> dict:
        started = time.monotonic()
        try:
            if name == "extract_citations":
                msj = self._documents.get("motion_for_summary_judgment", "")
                self._citations = self._extractor.run(msj)
                return {
                    "status": "ok",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "citations_found": len(self._citations.citations),
                    "citation_ids": [c.id for c in self._citations.citations],
                }

            if name == "verify_citations":
                self._verifications = self._verifier.run(self._citations)
                flagged = sum(1 for v in self._verifications.items if v.status != "supports")
                return {
                    "status": "ok",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "verified": len(self._verifications.items),
                    "flagged": flagged,
                    "statuses": _status_counts(self._verifications.items, "status"),
                }

            if name == "check_facts":
                self._fact_checks = self._fact_checker.run(self._documents)
                inconsistent = sum(1 for f in self._fact_checks.items if f.finding == "inconsistent")
                return {
                    "status": "ok",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "checks_run": len(self._fact_checks.items),
                    "inconsistencies": inconsistent,
                    "findings": _status_counts(self._fact_checks.items, "finding"),
                }

            if name == "score_findings":
                self._scored = self._scorer.run(self._verifications, self._fact_checks)
                return {
                    "status": "ok",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "findings_scored": len(self._scored.items),
                    "top_findings": [
                        {
                            "id": item.finding_id,
                            "severity": item.severity,
                            "confidence": item.confidence,
                        }
                        for item in self._scored.items[:5]
                    ],
                }

            if name == "generate_judicial_memo":
                if self._memo:
                    return {
                        "status": "ok",
                        "cached": True,
                        "elapsed_ms": round((time.monotonic() - started) * 1000),
                        "memo_length_words": len(self._memo.split()),
                        "memo_preview": self._memo[:240],
                    }
                self._memo = self._memo_agent.run(self._scored)
                return {
                    "status": "ok",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                    "memo_length_words": len(self._memo.split()),
                    "memo_preview": self._memo[:240],
                }

            return {"status": "error", "message": f"Unknown tool: {name}"}

        except Exception as exc:
            self._errors.append(f"{name}: {exc}")
            _log_event(
                "tool.error",
                name=name,
                elapsed_ms=round((time.monotonic() - started) * 1000),
                error=str(exc),
            )
            return {
                "status": "error",
                "elapsed_ms": round((time.monotonic() - started) * 1000),
                "message": str(exc),
            }

    def _build_report(self) -> VerificationReport:
        citations_flagged = sum(1 for v in self._verifications.items if v.status != "supports")
        inconsistencies = sum(1 for f in self._fact_checks.items if f.finding == "inconsistent")
        confidences = [f.confidence for f in self._scored.items]

        verified_citation_issues = sum(
            1 for v in self._verifications.items
            if v.status in {"does_not_support", "partially_supports_but_overstated"}
        )
        unverified_citations = sum(
            1 for v in self._verifications.items if v.status == "could_not_verify"
        )
        likely_fabricated = sum(
            1 for v in self._verifications.items if v.status == "likely_fabricated"
        )
        legal_analysis_required = sum(
            1 for f in self._fact_checks.items if f.finding == "requires_legal_analysis"
        )
        critical_findings = sum(
            1 for s in self._scored.items if s.severity == "critical"
        )
        verified_confidences = [
            s.confidence for s in self._scored.items
            if s.severity in {"critical", "high"}
        ]

        return VerificationReport(
            summary=ReportSummary(
                total_citations_analyzed=len(self._verifications.items),
                citations_flagged=citations_flagged,
                fact_checks_run=len(self._fact_checks.items),
                inconsistencies_found=inconsistencies,
                avg_confidence=round(mean(confidences), 3) if confidences else 0.0,
                verified_citation_issues=verified_citation_issues,
                unverified_citations=unverified_citations,
                likely_fabricated=likely_fabricated,
                fact_inconsistencies=inconsistencies,
                legal_analysis_required=legal_analysis_required,
                critical_findings=critical_findings,
                verified_avg_confidence=round(mean(verified_confidences), 2) if verified_confidences else 0.0,
            ),
            citation_findings=self._verifications.items,
            fact_checks=self._fact_checks.items,
            scored_findings=self._scored.items,
            judicial_memo=self._memo or "Memo not generated.",
            pipeline_errors=self._errors,
        )
