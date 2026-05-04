from __future__ import annotations
from datetime import datetime
from typing import Literal, Optional, Union
from pydantic import BaseModel, Field


class Citation(BaseModel):
    id: str
    case_name: Optional[str] = None
    citation_string: str
    court: Optional[str] = None
    year: Optional[int] = None
    proposition: str
    direct_quote: Optional[str] = None
    location_in_doc: str


class CitationList(BaseModel):
    citations: list[Citation] = Field(default_factory=list)


class CitationVerification(BaseModel):
    citation_id: str
    case_name: Optional[str] = None
    citation_string: str
    proposition: str
    direct_quote: Optional[str] = None
    status: Literal["supports", "does_not_support", "partially_supports_but_overstated", "likely_fabricated", "could_not_verify"]
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    quote_accurate: Optional[bool] = None
    quote_issues: Optional[str] = None


class VerificationList(BaseModel):
    items: list[CitationVerification] = Field(default_factory=list)


class FactCheck(BaseModel):
    fact_id: str
    claim_in_msj: str
    source_document: str
    finding: Literal["consistent", "inconsistent", "partially_supported", "requires_legal_analysis", "could_not_verify"]
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: str
    reasoning: Optional[str] = None


class FactCheckList(BaseModel):
    items: list[FactCheck] = Field(default_factory=list)


class ScoredFinding(BaseModel):
    finding_id: str
    type: Literal["citation_verification", "fact_check"]
    description: str
    confidence: float = Field(ge=0.0, le=1.0)
    severity: Literal["critical", "high", "medium", "low"]
    reasoning: str
    source_finding: Union[CitationVerification, FactCheck]


class ScoredReport(BaseModel):
    items: list[ScoredFinding] = Field(default_factory=list)


class ReportSummary(BaseModel):
    total_citations_analyzed: int
    citations_flagged: int          # all non-"supports" citation findings
    fact_checks_run: int
    inconsistencies_found: int      # "inconsistent" fact findings only
    avg_confidence: float
    # Clearer breakdown buckets
    verified_citation_issues: int   # does_not_support + partially_supports_but_overstated
    unverified_citations: int       # could_not_verify citation findings
    likely_fabricated: int          # likely_fabricated citation findings
    fact_inconsistencies: int       # "inconsistent" fact findings
    legal_analysis_required: int    # "requires_legal_analysis" fact findings
    critical_findings: int          # scored findings with severity == "critical"
    verified_avg_confidence: float  # avg confidence of high/critical findings only


class VerificationReport(BaseModel):
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    case_name: str = "Rivera v. Harmon Construction Group"
    summary: ReportSummary
    citation_findings: list[CitationVerification]
    fact_checks: list[FactCheck]
    scored_findings: list[ScoredFinding]
    judicial_memo: str
    pipeline_errors: list[str] = Field(default_factory=list)
