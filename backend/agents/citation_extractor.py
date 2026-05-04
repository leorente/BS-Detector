import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm_json, get_model
from models.schemas import Citation, CitationList

SYSTEM_PROMPT = """You are a legal document analyst specializing in citation extraction.

Your task: extract every legal citation from the provided Motion for Summary Judgment (MSJ).

A legal citation includes:
- Case citations: "Smith v. Jones, 123 F.2d 456 (9th Cir. 1990)"
- Statutory citations: "California Code of Civil Procedure Section 335.1"
- Any authority cited in footnotes

For each citation extract:
- case_name: the full party names (e.g. "Privette v. Superior Court")
- citation_string: the reporter reference (e.g. "5 Cal.4th 689, 695 (1993)")
- court: the court if identifiable (e.g. "Cal. Supreme Court", "9th Cir.", "C.D. Cal.")
- year: the decision year as integer if present
- proposition: the exact legal claim or principle the MSJ is using this citation to support — copy the surrounding sentence that introduces the citation
- direct_quote: if the MSJ quotes the case verbatim (text in quotation marks attributed to this case), include that exact quote; otherwise null
- location_in_doc: the section heading where this citation appears (e.g. "Section III.A", "Footnote 1")

Rules:
- Extract ALL citations including those in footnotes
- Do not verify or evaluate citations — extraction only
- If a field cannot be determined, use null
- Each citation gets a unique id: "c1", "c2", etc.

Return ONLY valid JSON matching this schema, no prose:
{
  "citations": [
    {
      "id": "c1",
      "case_name": "...",
      "citation_string": "...",
      "court": "...",
      "year": 1993,
      "proposition": "...",
      "direct_quote": "..." or null,
      "location_in_doc": "..."
    }
  ]
}"""


class CitationExtractor:
    def run(self, msj_text: str) -> CitationList:
        if not msj_text.strip():
            return CitationList(citations=[])

        try:
            data = call_llm_json(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": msj_text},
                ],
                schema=CitationList.model_json_schema(),
                schema_name="citation_list",
                model=get_model("citation_extractor"),
            )
        except Exception:
            return CitationList(citations=[])

        citations = []
        for item in data.get("citations", []):
            try:
                citations.append(Citation(**item))
            except Exception:
                continue

        return CitationList(citations=citations)
