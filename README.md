# BS Detector

Legal briefs lie. Not always intentionally — but they do. They cite cases that don't say what they claim. They quote authority with words quietly removed. They state facts that contradict the documents sitting right next to them.

Your task: build an AI pipeline that catches it.

## Setup

### Docker (recommended)

```bash
cp .env.example .env      # Add your OpenAI API key and review OPENAI_MODEL
docker compose up --build
```

The API runs at `http://localhost:8002`. The UI runs at `http://localhost:5175`.

Both services hot-reload — edit files on your host and changes appear automatically.

By default the pipeline uses `OPENAI_MODEL=gpt-5.5`, which is the recommended default for this project because the orchestrator needs strong reasoning for evaluating tool outputs, deciding whether agent results are sufficient, and preserving uncertainty. You can switch to `gpt-5.4` or `gpt-5.4-mini` in `.env` if you want lower cost.

Run the analysis from the UI by opening `http://localhost:5175` and clicking **Run Analysis**. You can also call the API directly:

```bash
curl -X POST http://localhost:8002/analyze
```

To monitor the pipeline step-by-step while an analysis runs:

```bash
docker compose logs -f backend
# or for the detailed pipeline log:
docker compose exec backend tail -f logs/pipeline.log
```

To stop the services:

```bash
docker compose down
```

### Evals

The eval harness is part of the backend container and can be run with one command:

```bash
docker compose exec backend python evals/run_evals.py
```

The current eval suite measures recall, precision, and hallucination rate against `backend/evals/ground_truth.json`.
It also enforces regression gates from `.env`: `EVAL_MIN_RECALL`, `EVAL_MIN_PRECISION`, and `EVAL_MAX_HALLUCINATION`. The command exits with code `1` if a gate fails.

### Static report

To generate a standalone HTML report without using the frontend:

```bash
docker compose exec backend python generate_report.py
```

This writes:

- `backend/reports/report_<timestamp>.json`
- `backend/reports/report_latest.html`

### Manual Setup

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..
cp .env.example .env      # Add your OpenAI API key
cd backend
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

The API runs at `http://localhost:8002`.

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5175`.

## The Task

Inside `backend/documents/` you'll find a small case file: a Motion for Summary Judgment in a personal injury lawsuit (*Rivera v. Harmon Construction Group*), along with a police report, medical records, and a witness statement.

Build a multi-agent pipeline that analyzes these documents and produces a structured verification report. Your pipeline should:

**Core (Tier 1)**
- Extract all citations from the Motion for Summary Judgment
- For each citation, assess whether the cited authority actually supports the proposition as stated
- Flag direct quotes for accuracy
- Produce structured output (JSON) — not a wall of prose

**Expected (Tier 2)**
- Build an eval harness that measures your pipeline's output quality. It must be runnable via a single command (e.g., `python run_evals.py`). At minimum, measure precision (avoiding false flags), recall (catching known flaws), and hallucination rate (not fabricating findings). You choose the approach — there's no prescribed framework or tooling.
- Cross-document consistency check: compare facts stated in the MSJ against the police report, medical records, and witness statement
- Express uncertainty appropriately — "could not verify" rather than fabricating a finding
- Pass structured data between agents, not raw text blobs

**Stretch (Tier 3)**
- At least 4 well-defined agents with distinct, non-overlapping roles
- A confidence scoring layer: each flag rated by how certain the pipeline is, with reasoning
- A judicial memo agent: synthesizes the top findings into a one-paragraph summary written for a judge
- Agent orchestration that handles failures gracefully
- A UI that displays the report in a structured, readable way — not just raw JSON
- A reflection document explaining the tradeoffs you made and what you'd do differently

## Deliverables

1. A working `POST /analyze` endpoint that returns a structured verification report
2. Agent code with clear, named agents and explicit prompts
3. A runnable eval suite with instructions in your README on how to run it
4. A brief reflection (in the repo or as a separate file) on your design decisions and tradeoffs

## Implementation Status

This repo implements the requested multi-agent pipeline:

- `backend/agents/citation_extractor.py` extracts citations and direct quotes from the MSJ.
- `backend/agents/citation_verifier.py` verifies existence, support, and quote accuracy.
- `backend/agents/fact_checker.py` compares MSJ factual claims against the supporting documents.
- `backend/agents/confidence_scorer.py` rates flagged findings by confidence and deterministic severity.
- `backend/agents/judicial_memo.py` synthesizes the top findings into a one-paragraph judicial memo.
- `backend/pipeline/orchestrator.py` coordinates the agents with OpenAI function calling and returns a `VerificationReport`.
- `frontend/src/App.jsx` displays the report as structured cards instead of raw JSON.
- `docs/REFLECTION.md` documents decomposition choices, limitations, and next steps.

Current local eval result:

- Recall: 100.0% (6/6 known flaws caught)
- Precision: 87.5%
- Hallucination rate: 0.0%

## Time

6 hours. This is intentionally scoped beyond what most candidates will finish. Where you invest your time matters more than finishing everything. A well-tested pipeline that catches 3 flaws is stronger than an untested one that attempts 10.

## Evals

We run your eval suite as part of our review. Document how to run it in your README. We care more about thoughtful metric design than perfect scores — an eval that honestly reports 60% recall tells us more than one that reports 100% on cherry-picked cases.

## AI Usage

Use everything. That's the job. We want to see how you use it, not whether you do.

## Evaluation

We are evaluating:

1. How you decompose the problem into agents
2. How precisely you write prompts
3. The quality of your eval approach — do you measure what matters?
4. How far you get through the spec
5. How honest your reflection is

Not lines of code.
