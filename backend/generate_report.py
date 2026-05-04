import html
import json
from datetime import UTC, datetime
from pathlib import Path

from main import load_documents
from pipeline.orchestrator import Pipeline


REPORTS_DIR = Path(__file__).parent / "reports"

STATUS_COLORS = {
    "likely_fabricated": "#dc2626",
    "inconsistent": "#dc2626",
    "does_not_support": "#ea580c",
    "partially_supports_but_overstated": "#d97706",
    "requires_legal_analysis": "#7c3aed",
    "partially_supported": "#ca8a04",
    "could_not_verify": "#6b7280",
    "supports": "#16a34a",
    "consistent": "#16a34a",
}


def _esc(value: object) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def _badge(label: str) -> str:
    color = STATUS_COLORS.get(label, "#6b7280")
    return f'<span class="badge" style="background:{color}">{_esc(label)}</span>'


def _pct(value: float) -> str:
    return f"{value:.0%}"


def _render_summary(report) -> str:
    s = report.summary
    primary = [
        ("Likely Fabricated", s.likely_fabricated),
        ("Citation Issues", s.verified_citation_issues),
        ("Fact Inconsistencies", s.fact_inconsistencies),
        ("Legal Analysis Required", s.legal_analysis_required),
        ("Critical Findings", s.critical_findings),
        ("Unverified Citations", s.unverified_citations),
        ("Verified Avg Confidence", f"{s.verified_avg_confidence:.2f}"),
    ]
    cards = "\n".join(
        f'<section class="stat"><span>{_esc(label)}</span><strong>{_esc(value)}</strong></section>'
        for label, value in primary
    )
    secondary = (
        f'<p class="overall-conf">Overall avg confidence (all findings): '
        f'<strong>{s.avg_confidence:.2f}</strong></p>'
    )
    return f'<div class="stats">{cards}</div>{secondary}'


def _render_citations(report) -> str:
    rows = []
    flagged = [item for item in report.citation_findings if item.status != "supports"]
    for item in flagged:
        rows.append(
            "<tr>"
            f"<td>{_esc(item.case_name or item.citation_string)}</td>"
            f"<td>{_esc(item.proposition)}</td>"
            f"<td>{_esc(item.direct_quote)}</td>"
            f"<td>{_badge(item.status)}</td>"
            f"<td>{_pct(item.confidence)}</td>"
            f"<td>{_esc(item.reasoning)}</td>"
            f"<td>{_esc(item.quote_issues)}</td>"
            "</tr>"
        )
    body = "\n".join(rows) or '<tr><td colspan="7">No citation findings flagged.</td></tr>'
    return f"""
<h2>Citation Findings</h2>
<table>
  <thead>
    <tr><th>Case</th><th>Proposition</th><th>Direct quote</th><th>Status</th><th>Confidence</th><th>Reasoning</th><th>Quote issues</th></tr>
  </thead>
  <tbody>{body}</tbody>
</table>
"""


def _render_fact_checks(report) -> str:
    rows = []
    for item in report.fact_checks:
        rows.append(
            "<tr>"
            f"<td>{_esc(item.claim_in_msj)}</td>"
            f"<td><strong>{_esc(item.source_document)}</strong><br>{_esc(item.evidence)}</td>"
            f"<td>{_badge(item.finding)}</td>"
            f"<td>{_pct(item.confidence)}</td>"
            f"<td>{_esc(item.reasoning)}</td>"
            "</tr>"
        )
    body = "\n".join(rows) or '<tr><td colspan="5">No fact checks run.</td></tr>'
    return f"""
<h2>Fact Checks</h2>
<table>
  <thead>
    <tr><th>MSJ claim</th><th>Evidence</th><th>Finding</th><th>Confidence</th><th>Reasoning</th></tr>
  </thead>
  <tbody>{body}</tbody>
</table>
"""


def _render_scored(report) -> str:
    rows = []
    for item in report.scored_findings:
        rows.append(
            "<tr>"
            f"<td>{_esc(item.finding_id)}</td>"
            f"<td>{_esc(item.type)}</td>"
            f"<td>{_esc(item.description)}</td>"
            f"<td>{_esc(item.severity)}</td>"
            f"<td>{_pct(item.confidence)}</td>"
            f"<td>{_esc(item.reasoning)}</td>"
            "</tr>"
        )
    body = "\n".join(rows) or '<tr><td colspan="6">No scored findings.</td></tr>'
    return f"""
<h2>Top Scored Findings</h2>
<table>
  <thead>
    <tr><th>ID</th><th>Type</th><th>Description</th><th>Severity</th><th>Confidence</th><th>Reasoning</th></tr>
  </thead>
  <tbody>{body}</tbody>
</table>
"""


def _render_errors(report) -> str:
    if not report.pipeline_errors:
        return ""
    items = "".join(f"<li>{_esc(error)}</li>" for error in report.pipeline_errors)
    return f"<h2>Pipeline Errors</h2><ul class=\"errors\">{items}</ul>"


def _render_html(report) -> str:
    generated = report.analyzed_at.strftime("%Y-%m-%d %H:%M:%S UTC")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>BS Detector Report</title>
  <style>
    :root {{
      color: #111827;
      background: #f9fafb;
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.45;
    }}
    body {{ margin: 0; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 32px 24px 56px; }}
    header {{ margin-bottom: 24px; }}
    h1 {{ margin: 0 0 4px; font-size: 32px; }}
    h2 {{ margin: 28px 0 12px; font-size: 20px; }}
    .meta {{ color: #4b5563; margin: 0; }}
    .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 24px 0 8px; }}
    .overall-conf {{ margin: 0 0 20px; font-size: 13px; color: #6b7280; }}
    .stat {{ background: #ffffff; border: 1px solid #e5e7eb; border-radius: 8px; padding: 14px; }}
    .stat span {{ display: block; color: #6b7280; font-size: 13px; }}
    .stat strong {{ display: block; margin-top: 6px; font-size: 26px; }}
    .memo {{ background: #ffffff; border-left: 5px solid #111827; padding: 18px 20px; box-shadow: 0 1px 2px rgba(0,0,0,.04); }}
    table {{ width: 100%; border-collapse: collapse; background: #ffffff; border: 1px solid #e5e7eb; }}
    th, td {{ border-bottom: 1px solid #e5e7eb; padding: 10px 12px; text-align: left; vertical-align: top; font-size: 14px; }}
    th {{ background: #f3f4f6; color: #374151; }}
    .badge {{ display: inline-block; border-radius: 999px; color: #ffffff; font-weight: 700; font-size: 12px; padding: 4px 9px; white-space: nowrap; }}
    .errors {{ color: #991b1b; background: #fef2f2; border: 1px solid #fecaca; padding: 16px 16px 16px 34px; }}
    @media print {{
      :root, body, main, .stat, .memo, table, th {{ background: #ffffff; }}
      main {{ max-width: none; padding: 0; }}
      .stat, .memo, table {{ box-shadow: none; }}
      .badge {{ color: #111827; border: 1px solid #111827; background: transparent !important; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>BS Detector Report</h1>
      <p class="meta">{_esc(report.case_name)} · Generated {_esc(generated)}</p>
    </header>
    {_render_summary(report)}
    <h2>Judicial Memo</h2>
    <section class="memo">{_esc(report.judicial_memo)}</section>
    {_render_citations(report)}
    {_render_fact_checks(report)}
    {_render_scored(report)}
    {_render_errors(report)}
  </main>
</body>
</html>
"""


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    documents = load_documents()
    report = Pipeline().run(documents)

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    json_path = REPORTS_DIR / f"report_{timestamp}.json"
    html_path = REPORTS_DIR / "report_latest.html"

    json_path.write_text(
        json.dumps(report.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    html_path.write_text(_render_html(report), encoding="utf-8")

    print(f"Wrote {json_path}")
    print(f"Wrote {html_path}")


if __name__ == "__main__":
    main()
