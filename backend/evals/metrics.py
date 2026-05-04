"""
Eval metrics for the BS Detector pipeline.

Recall:            fraction of known flaws caught by the pipeline
Precision:         fraction of flagged findings that are genuine issues
Hallucination Rate: fraction of findings whose evidence cannot be supported by source docs
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm, get_model
from models.schemas import VerificationReport


def _finding_texts(report: VerificationReport) -> list[str]:
    """Collect all text fields from flagged findings for keyword matching."""
    texts = []
    for c in report.citation_findings:
        if c.status != "supports":
            blob = " ".join(filter(None, [
                c.case_name, c.citation_string, c.proposition,
                c.reasoning, c.quote_issues,
            ]))
            texts.append(blob.lower())
    for f in report.fact_checks:
        if f.finding != "consistent":
            blob = " ".join(filter(None, [
                f.claim_in_msj, f.evidence, f.source_document,
            ]))
            texts.append(blob.lower())
    return texts


def _flaw_is_caught(flaw: dict, finding_texts: list[str]) -> bool:
    """A flaw is caught if any flagged finding contains at least 2 of its keywords."""
    keywords = [k.lower() for k in flaw["keywords"]]
    for text in finding_texts:
        matched = sum(1 for kw in keywords if kw in text)
        if matched >= min(2, len(keywords)):
            return True
    return False


def compute_recall(report: VerificationReport, known_flaws: list[dict]) -> tuple[float, list[str], list[str]]:
    """
    Returns (recall_score, caught_ids, missed_ids).
    """
    if not known_flaws:
        return 0.0, [], []

    texts = _finding_texts(report)
    caught, missed = [], []
    for flaw in known_flaws:
        if _flaw_is_caught(flaw, texts):
            caught.append(flaw["id"])
        else:
            missed.append(flaw["id"])

    return len(caught) / len(known_flaws), caught, missed


def compute_precision(
    report: VerificationReport,
    known_non_issues: list[dict],
) -> tuple[float, int, int]:
    """
    Returns (precision_score, true_positive_count, false_positive_count).
    A false positive is a flag that matches a known non-issue.
    """
    all_flags = _finding_texts(report)
    if not all_flags:
        return 1.0, 0, 0

    false_positives = 0
    for non_issue in known_non_issues:
        keywords = [k.lower() for k in non_issue["keywords"]]
        for text in all_flags:
            matched = sum(1 for kw in keywords if kw in text)
            if matched >= min(2, len(keywords)):
                false_positives += 1
                break

    total_flags = len(all_flags)
    true_positives = total_flags - false_positives
    precision = true_positives / total_flags if total_flags else 1.0
    return precision, true_positives, false_positives


_HALLUCINATION_JUDGE_PROMPT = """You are a fact-checking judge reviewing an automated pipeline's findings.

A pipeline analyzed a legal brief and found an inconsistency. It provides:
- msj_claim: what the legal brief (MSJ) states
- contradicting_quote: a quote the pipeline extracted from a source document that contradicts the MSJ claim

Your task: verify that the contradicting_quote actually appears in (or is directly derivable from) the source document provided.

Answer with ONLY a JSON object:
{
  "supported": true or false,
  "reason": "one sentence explanation"
}

- true:  the contradicting_quote text can be found in or closely paraphrased from the source document
- false: the contradicting_quote does NOT appear in the source document (the pipeline fabricated or misquoted it)

Important: you are NOT checking whether the MSJ is right or wrong. You are only checking whether the contradicting_quote actually exists in the source document."""


def compute_hallucination_rate(
    report: VerificationReport,
    documents: dict[str, str],
) -> tuple[float, int, int]:
    """
    Returns (hallucination_rate, hallucinated_count, total_checked).

    Only checks fact_check findings — these claim evidence exists in the source
    documents, so they are verifiable against them. Citation verifications rely on
    the model's external legal knowledge (not the case documents) and are excluded.
    """
    flagged = []
    for f in report.fact_checks:
        if f.finding in ("inconsistent", "requires_legal_analysis") and f.evidence and f.evidence.strip():
            flagged.append({
                "description": f.claim_in_msj,
                "evidence": f.evidence,
                "source_document": f.source_document,
            })

    if not flagged:
        return 0.0, 0, 0

    hallucinated = 0
    for finding in flagged:
        # Pass only the relevant source document to avoid truncation hiding the evidence
        doc_name = finding["source_document"]
        doc_text = documents.get(doc_name, "\n".join(documents.values()))
        user_msg = (
            f"msj_claim: {finding['description']}\n"
            f"contradicting_quote: {finding['evidence']}\n\n"
            f"SOURCE DOCUMENT [{doc_name.upper()}]:\n{doc_text}"
        )
        try:
            raw = call_llm(
                messages=[
                    {"role": "system", "content": _HALLUCINATION_JUDGE_PROMPT},
                    {"role": "user", "content": user_msg},
                ],
                model=get_model("eval_judge"),
            )
            from llm import parse_json
            result = parse_json(raw)
            if not result.get("supported", True):
                hallucinated += 1
        except Exception:
            pass

    total = len(flagged)
    return hallucinated / total if total else 0.0, hallucinated, total
