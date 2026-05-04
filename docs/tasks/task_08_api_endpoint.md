# Task 08 — API Endpoint `/analyze`

**Status:** DONE  
**File:** `backend/main.py`  
**Depends on:** Task 07

## Responsibility

Expose the pipeline through `POST /analyze`. The endpoint loads case documents from disk, instantiates the orchestrator, and returns a serialized `VerificationReport`.

## API Contract

```http
POST /analyze
Content-Type: application/json
```

The request body is optional for the bundled demo case.

```json
{
  "report": {
    "analyzed_at": "...",
    "case_name": "Rivera v. Harmon Construction Group",
    "summary": {},
    "citation_findings": [],
    "fact_checks": [],
    "scored_findings": [],
    "judicial_memo": "...",
    "pipeline_errors": []
  }
}
```

## Requirements

- Reuse the existing document loader.
- Return `report.model_dump(mode="json")` so datetimes serialize correctly.
- Do not expose stack traces in the API response.
- Keep CORS compatible with the local frontend.
- Log analyze start, loaded documents, completion, and failures.
