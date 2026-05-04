---
name: BS Detector interview challenge
description: Context for the Amplify interview challenge — BS Detector multi-agent pipeline, known flaws, architecture decisions, and TDD mandate.
type: project
---

# BS Detector — Amplify Interview Challenge

Multi-agent pipeline detecting inaccuracies in legal briefs. Stack: Python/FastAPI backend, React/Vite frontend, OpenAI GPT-4o.

**Why:** Interview challenge from Amplify. 6-hour time box. Evaluated on agent decomposition, prompt precision, eval quality, and honesty.

**How to apply:** Use this context to pick up the task from any point in the conversation without re-reading the documents.

## Known Ground Truth Flaws in the MSJ

1. **Date discrepancy** — MSJ says "March 14, 2021"; police report + medical records say "March 12, 2021"
2. **PPE fabrication** — MSJ: Rivera NOT wearing PPE; police report: he WAS wearing harness + hard hat matching site requirements
3. **Privette quote fabrication** — MSJ: "A hirer is never liable..." — actual case establishes a *presumption*, not absolute rule; word "never" not in the opinion
4. **Harmon directed workers** — MSJ claims full subcontractor control; police report + witness Diane Tran show Harmon foreman Ray Donner directed crew to the unsafe section and dismissed safety concerns about the base plate
5. **Whitmore v. Delgado Scaffolding Co., 334 F. Supp. 2d 1189** — appears fabricated
6. **Kellerman v. Pacific Coast Construction, 887 F.2d 1204** — appears fabricated
7. **Multiple footnote cases** — Torres, Blackwell, Dixon, Okafor, Nguyen, Reeves — several appear unverifiable

## Agent Architecture (5 agents)

1. `CitationExtractor` — parses citations + quotes from MSJ (no verification)
2. `CitationVerifier` — verifies each citation against GPT-4 legal knowledge
3. `FactChecker` — cross-references MSJ facts against police report, medical records, witness statement
4. `ConfidenceScorer` — rates each finding 0.0–1.0
5. `JudicialMemo` — synthesizes top findings into 1-paragraph judge memo

## TDD Mandate

All code written in this project must be TDD: test written first (Red), then implement (Green), then present for user review before proceeding.

## Key Files

- `CLAUDE.md` — project directives + TDD mandate
- `docs/ARCHITECTURE.md` — full architecture with data models
- `docs/TASKS.md` — phased task breakdown (6 phases)
- `docs/PROGRESS.md` — live progress tracker
- `.claude/skills/tdd-python.md` — TDD workflow
- `.claude/skills/multi-agent-pipeline.md` — agent patterns
- `.claude/skills/eval-harness.md` — eval metrics design
- `.claude/skills/react-report-ui.md` — UI component spec
