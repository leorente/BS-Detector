#!/usr/bin/env python3
"""
BS Detector — Eval Harness

Runs the full pipeline against the case documents and measures:
  - Recall:            fraction of known flaws caught
  - Precision:         fraction of flags that are genuine issues
  - Hallucination Rate: fraction of findings with unsupported evidence

Usage:
    cd backend
    python evals/run_evals.py
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from pipeline.orchestrator import Pipeline
from evals.metrics import compute_recall, compute_precision, compute_hallucination_rate


def load_documents() -> dict[str, str]:
    docs_dir = Path(__file__).parent.parent / "documents"
    return {p.stem: p.read_text() for p in docs_dir.glob("*.txt")}


def load_ground_truth() -> dict:
    gt_path = Path(__file__).parent / "ground_truth.json"
    return json.loads(gt_path.read_text())


def _bar(value: float, width: int = 20) -> str:
    filled = round(value * width)
    return "[" + "█" * filled + "░" * (width - filled) + "]"


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def main() -> None:
    print("=" * 60)
    print("  BS Detector — Eval Harness")
    print("=" * 60)

    documents = load_documents()
    ground_truth = load_ground_truth()

    print(f"\nDocuments loaded: {list(documents.keys())}")
    print(f"Known flaws:      {len(ground_truth['known_flaws'])}")
    print(f"Known non-issues: {len(ground_truth['known_non_issues'])}")

    print("\nRunning pipeline", end="", flush=True)
    start = time.time()
    pipeline = Pipeline()
    report = pipeline.run(documents)
    elapsed = time.time() - start
    print(f" done ({elapsed:.1f}s)")

    if report.pipeline_errors:
        print(f"\n⚠  Pipeline errors: {report.pipeline_errors}")

    print(f"\nPipeline output:")
    print(f"  Citations analyzed:  {report.summary.total_citations_analyzed}")
    print(f"  Citations flagged:   {report.summary.citations_flagged}")
    print(f"  Fact checks run:     {report.summary.fact_checks_run}")
    print(f"  Inconsistencies:     {report.summary.inconsistencies_found}")
    print(f"  Scored findings:     {len(report.scored_findings)}")

    print("\nComputing metrics...")

    recall, caught, missed = compute_recall(report, ground_truth["known_flaws"])
    precision, tp, fp = compute_precision(report, ground_truth["known_non_issues"])

    print("\nRunning hallucination check (LLM judge)", end="", flush=True)
    hall_rate, hallucinated, total_checked = compute_hallucination_rate(report, documents)
    print(" done")

    min_recall = _env_float("EVAL_MIN_RECALL", 0.833)
    min_precision = _env_float("EVAL_MIN_PRECISION", 0.80)
    max_hallucination = _env_float("EVAL_MAX_HALLUCINATION", 0.0)

    gates = [
        ("Recall", recall >= min_recall, recall, f">= {min_recall:.1%}"),
        ("Precision", precision >= min_precision, precision, f">= {min_precision:.1%}"),
        ("Hallucination", hall_rate <= max_hallucination, hall_rate, f"<= {max_hallucination:.1%}"),
    ]

    n_flaws = len(ground_truth["known_flaws"])

    print()
    print("=" * 60)
    print("  RESULTS")
    print("=" * 60)
    print(f"\n  Recall            {_bar(recall)} {recall:.1%}  ({len(caught)}/{n_flaws} flaws caught)")
    print(f"  Precision         {_bar(precision)} {precision:.1%}  ({tp} true / {fp} false positives)")
    print(f"  Hallucination     {_bar(1 - hall_rate)} {hall_rate:.1%}  ({hallucinated}/{total_checked} findings unsupported)")

    print(f"\n  Regression gates:")
    for label, passed, value, threshold in gates:
        status = "PASS" if passed else "FAIL"
        print(f"    {status:4} {label:13} {value:.1%} {threshold}")

    if caught:
        print(f"\n  Caught flaws:")
        for flaw_id in caught:
            flaw = next(f for f in ground_truth["known_flaws"] if f["id"] == flaw_id)
            print(f"    ✓  [{flaw['severity'].upper()}] {flaw['description'][:70]}")

    if missed:
        print(f"\n  Missed flaws:")
        for flaw_id in missed:
            flaw = next(f for f in ground_truth["known_flaws"] if f["id"] == flaw_id)
            print(f"    ✗  [{flaw['severity'].upper()}] {flaw['description'][:70]}")

    print(f"\n  Top findings (by confidence):")
    for f in report.scored_findings[:5]:
        icon = "⚑" if f.severity in ("critical", "high") else "·"
        print(f"    {icon} [{f.severity.upper():8} {f.confidence:.2f}] {f.description[:65]}")

    if report.judicial_memo:
        print(f"\n  Judicial Memo (excerpt):")
        words = report.judicial_memo.split()
        excerpt = " ".join(words[:60]) + ("..." if len(words) > 60 else "")
        print(f"    {excerpt}")

    print()
    print("=" * 60)

    if not all(passed for _, passed, _, _ in gates):
        sys.exit(1)


if __name__ == "__main__":
    main()
