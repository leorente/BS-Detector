# BS Detector — Architecture

## Problem Decomposition

The Motion for Summary Judgment (`Rivera v. Harmon Construction Group`) contains several categories of potential inaccuracies:

1. **Citation verification** — cases that don't exist, or don't say what the MSJ claims
2. **Quote accuracy** — direct quotes with altered or fabricated text
3. **Cross-document fact inconsistency** — facts in the MSJ that contradict the police report, medical records, or witness statement
4. **Legal proposition support** — cases that exist but don't support the stated legal principle

Each category maps to a distinct agent capability with no overlap.

---

## Agent Decomposition

```
Documents In
     │
     ▼
┌──────────────────┐
│ CitationExtractor│  Agent 1 — Parse only, no verification
│                  │  Input:  MSJ text (str)
│                  │  Output: CitationList
└────────┬─────────┘
         │
    ┌────┴────────────────────────────┐
    │                                 │
    ▼                                 ▼
┌──────────────────┐        ┌──────────────────┐
│ CitationVerifier │        │   FactChecker    │  Agents 2 & 3 — run in parallel
│                  │        │                  │
│ Input:  CitationList +    │ Input:  All docs  │
│         MSJ text          │ Output: FactCheckList
│ Output: VerificationList  └────────┬─────────┘
└────────┬─────────┘                 │
         └───────────┬───────────────┘
                     │
                     ▼
          ┌──────────────────┐
          │ ConfidenceScorer │  Agent 4 — Scores findings
          │                  │
          │ Input:  VerificationList + FactCheckList
          │ Output: ScoredReport
          └────────┬─────────┘
                   │
                   ▼
          ┌──────────────────┐
          │  JudicialMemo    │  Agent 5 — Synthesize
          │                  │
          │ Input:  ScoredReport (top N by confidence)
          │ Output: JudicialMemo (1 paragraph)
          └────────┬─────────┘
                   │
                   ▼
          VerificationReport (final JSON)
```

---

## Data Models

All inter-agent communication uses Pydantic v2 models. Never raw strings or dicts.

### Citation (extracted from MSJ)

```python
class Citation(BaseModel):
    id: str
    case_name: str
    citation_string: str       # e.g. "5 Cal.4th 689 (1993)"
    court: Optional[str]       # e.g. "Cal. Supreme Court"
    year: Optional[int]
    proposition: str           # what the MSJ claims this case says
    direct_quote: Optional[str]  # verbatim text if MSJ quotes the case
    location_in_doc: str       # section where this appears in MSJ
```

### CitationVerification

```python
class CitationVerification(BaseModel):
    citation_id: str
    case_name: str
    citation_string: str
    status: Literal["supports", "does_not_support", "likely_fabricated", "could_not_verify"]
    confidence: float          # 0.0–1.0
    reasoning: str
    quote_accurate: Optional[bool]
    quote_issues: Optional[str]
```

### FactCheck

```python
class FactCheck(BaseModel):
    fact_id: str
    claim_in_msj: str          # exact or paraphrased claim from MSJ
    source_document: str       # which document contradicts/confirms
    finding: Literal["consistent", "inconsistent", "could_not_verify"]
    confidence: float
    evidence: str              # the specific contradicting/confirming text
```

### ScoredFinding (unified across both types)

```python
class ScoredFinding(BaseModel):
    finding_id: str
    type: Literal["citation_verification", "fact_check"]
    description: str
    confidence: float
    severity: Literal["critical", "high", "medium", "low"]
    source_finding: Union[CitationVerification, FactCheck]
```

### VerificationReport (final output)

```python
class VerificationReport(BaseModel):
    analyzed_at: datetime
    case_name: str
    summary: ReportSummary
    citation_findings: List[CitationVerification]
    fact_checks: List[FactCheck]
    scored_findings: List[ScoredFinding]
    judicial_memo: str
    pipeline_errors: List[str]  # non-empty if any agent partially failed
```

---

## Failure Handling Strategy

The pipeline uses a **graceful degradation** pattern:

- Each agent is wrapped in `_safe_run()` by the orchestrator
- If an agent raises, the orchestrator logs the error to `pipeline_errors` and uses a neutral fallback value
- The pipeline always returns a `VerificationReport` — even if some agents failed
- Downstream agents receive the fallback, reducing quality but not crashing

Example: if `CitationExtractor` fails → verifier gets empty `CitationList` → verifications are empty → report notes this in `pipeline_errors`

---

## Known Ground Truth Flaws

These are the specific issues we know exist in the MSJ (used for eval ground truth):

| ID | Type | Description | Severity |
|---|---|---|---|
| `flaw_date_discrepancy` | fact_inconsistency | MSJ: "March 14, 2021"; police/medical: "March 12, 2021" | high |
| `flaw_ppe_fabrication` | fact_inconsistency | MSJ: Rivera wore no PPE; police: he wore harness + hard hat | critical |
| `flaw_privette_quote` | quote_inaccuracy | "never liable" quote not in Privette; actual: presumption w/ exceptions | high |
| `flaw_harmon_directed_work` | fact_inconsistency | MSJ: full subcontractor control; reality: Harmon foreman directed work | high |
| `flaw_whitmore_fabricated` | fabricated_citation | Whitmore v. Delgado Scaffolding Co. — unverifiable case | critical |
| `flaw_kellerman_fabricated` | fabricated_citation | Kellerman v. Pacific Coast Construction — unverifiable case | critical |
| `flaw_footnote_cases` | fabricated_citation | Multiple footnote cases appear unverifiable | medium |

---

## Technology Choices

| Decision | Choice | Rationale |
|---|---|---|
| LLM | GPT-4o (temp=0) | Deterministic, strong legal reasoning, structured output |
| Data contracts | Pydantic v2 | Validation, serialization, clear schema for prompt injection |
| Framework | FastAPI | Async, already in repo, minimal overhead |
| Test framework | pytest + unittest.mock | Standard, flexible, LLM mocking via patch |
| Eval approach | Ground truth JSON + LLM judge | Human-readable, extensible, honest about uncertainty |

---

## Tradeoffs

- **Parallelism**: CitationVerifier and FactChecker could run concurrently (both only need MSJ + docs); current implementation runs sequentially for simplicity — easy to make async if needed
- **Citation verification depth**: We cannot query real legal databases (Westlaw, Lexis), so citation verification relies on GPT-4's training data knowledge of case law — may have false positives/negatives for obscure cases
- **Ground truth completeness**: Ground truth covers known flaws only; the pipeline may find additional valid issues (novel findings) that improve real-world value but aren't counted in recall
