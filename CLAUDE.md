# BS Detector — Claude Code Project Guide

## Project Overview

An AI multi-agent pipeline that analyzes a Motion for Summary Judgment (`Rivera v. Harmon Construction Group`) and detects legal inaccuracies, fabricated citations, misquotes, and cross-document inconsistencies.

- **Backend**: Python/FastAPI, OpenAI GPT-4o, multi-agent pipeline
- **Frontend**: React/Vite, structured report UI
- **Eval harness**: `python backend/evals/run_evals.py`
- **Ports**: API `localhost:8002`, UI `localhost:5175`

## Development Protocol

- One agent at a time — present code, wait for user approval before moving to the next
- No auto-proceeding: each piece is reviewed before the next begins
- Pass Pydantic models between agents, never raw strings

## Architecture Summary

Five agents, each with a single responsibility:

| Agent | File | Role |
|---|---|---|
| CitationExtractor | `agents/citation_extractor.py` | Parses all legal citations and quotes from the MSJ |
| CitationVerifier | `agents/citation_verifier.py` | Verifies each citation actually supports its proposition |
| FactChecker | `agents/fact_checker.py` | Cross-checks MSJ facts against police report, medical records, witness statement |
| ConfidenceScorer | `agents/confidence_scorer.py` | Rates each finding with confidence score + reasoning |
| JudicialMemo | `agents/judicial_memo.py` | Synthesizes top findings into a judge-readable one-paragraph memo |

Data flows through the pipeline as Pydantic models — never raw text blobs.

## Known Ground Truth (used in evals)

Critical flaws that MUST be caught:

1. **Date discrepancy** — MSJ says incident was "March 14, 2021"; police report + medical records say "March 12, 2021"
2. **PPE fabrication** — MSJ says Rivera was NOT wearing PPE; police report says he WAS wearing harness + hard hat consistent with site requirements
3. **Privette quote fabrication** — MSJ quotes "A hirer is never liable..." — the actual case establishes a *presumption*, not an absolute rule; "never" is not in the opinion
4. **Harmon directed workers** — MSJ implies full subcontractor control; police report + witness statement show Harmon's foreman Ray Donner directed the crew to work on the unsafe section and dismissed safety concerns
5. **Whitmore v. Delgado Scaffolding Co.** (334 F. Supp. 2d 1189) — appears to be a fabricated case
6. **Kellerman v. Pacific Coast Construction** (887 F.2d 1204) — appears to be a fabricated case
7. **Footnote citations** — Multiple footnote cases may be fabricated (Torres, Blackwell, Dixon, Okafor, Nguyen, Reeves)

## Directory Structure

```
backend/
├── agents/              # One file per agent
├── models/              # Pydantic schemas
├── pipeline/            # Orchestrator
├── evals/               # run_evals.py, ground_truth.json, metrics
├── tests/               # All pytest tests
├── documents/           # Source documents (do not modify)
├── main.py              # FastAPI app
└── llm.py               # LLM wrapper

frontend/
└── src/
    └── App.jsx          # React UI

docs/
├── ARCHITECTURE.md      # Detailed architecture decisions
├── TASKS.md             # Phased task breakdown
├── PROGRESS.md          # Live progress tracker
└── REFLECTION.md        # Tradeoffs and decisions (deliverable)
```

## Development Workflow

1. Check `docs/TASKS.md` for the current task
2. Write test → implement → present for user review
3. Mark task complete in `docs/PROGRESS.md` after user approves
4. Move to next task

## Running the Project

```bash
# Backend
cd backend && uvicorn main:app --reload --port 8002

# Frontend
cd frontend && npm run dev

# Tests
cd backend && pytest tests/ -v

# Evals
cd backend && python evals/run_evals.py
```
