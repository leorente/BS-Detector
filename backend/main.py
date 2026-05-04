import logging
import time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path

from pipeline.orchestrator import Pipeline

app = FastAPI(title="BS Detector", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DOCUMENTS_DIR = Path(__file__).parent / "documents"

_api_logger = logging.getLogger("api")
_api_logger.setLevel(logging.INFO)
_api_logger.propagate = False

if not _api_logger.handlers:
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    _api_logger.addHandler(stream_handler)


def load_documents() -> dict[str, str]:
    return {p.stem: p.read_text() for p in DOCUMENTS_DIR.glob("*.txt")}


@app.post("/analyze")
async def analyze():
    started = time.monotonic()
    _api_logger.info("analyze.start")
    documents = load_documents()
    _api_logger.info(
        "analyze.documents keys=%s chars=%s",
        sorted(documents.keys()),
        {key: len(value) for key, value in documents.items()},
    )
    pipeline = Pipeline()
    report = pipeline.run(documents)
    _api_logger.info(
        "analyze.finish elapsed_ms=%s summary=%s errors=%s",
        round((time.monotonic() - started) * 1000),
        report.summary.model_dump(),
        report.pipeline_errors,
    )
    return JSONResponse(content={"report": report.model_dump(mode="json")})


@app.get("/health")
async def health():
    return {"status": "ok"}
