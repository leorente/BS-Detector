import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.5")
MODEL_ENV_BY_ROLE = {
    "orchestrator": "OPENAI_ORCHESTRATOR_MODEL",
    "citation_extractor": "OPENAI_CITATION_EXTRACTOR_MODEL",
    "citation_verifier": "OPENAI_CITATION_VERIFIER_MODEL",
    "fact_checker": "OPENAI_FACT_CHECKER_MODEL",
    "confidence_scorer": "OPENAI_CONFIDENCE_SCORER_MODEL",
    "judicial_memo": "OPENAI_JUDICIAL_MEMO_MODEL",
    "eval_judge": "OPENAI_EVAL_JUDGE_MODEL",
}

# --- logging setup ---
_log_dir = Path(__file__).parent / "logs"
_log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    filename=str(_log_dir / "llm.log"),
    level=logging.DEBUG,
    format="%(message)s",
)
_logger = logging.getLogger("llm")


def _log(label: str, content: str) -> None:
    ts = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    separator = "=" * 80
    _logger.debug("\n%s\n[%s] %s\n%s\n%s", separator, ts, label, separator, content)


def supports_temperature(model: str) -> bool:
    return not model.startswith("gpt-5")


def get_model(role: str) -> str:
    env_var = MODEL_ENV_BY_ROLE.get(role)
    if env_var:
        configured = os.getenv(env_var)
        if configured:
            return configured
    return DEFAULT_MODEL


def call_llm(
    messages: list[dict],
    model: str | None = None,
    temperature: float = 0,
) -> str:
    model = model or DEFAULT_MODEL
    _log("REQUEST", json.dumps(messages, indent=2, ensure_ascii=False))

    kwargs = {
        "model": model,
        "messages": messages,
    }
    if supports_temperature(model):
        kwargs["temperature"] = temperature

    response = client.chat.completions.create(**kwargs)
    content = response.choices[0].message.content

    _log(
        f"RESPONSE [model={model} tokens={response.usage.total_tokens}]",
        content,
    )

    return content


def call_llm_json(
    messages: list[dict],
    schema: dict,
    schema_name: str,
    model: str | None = None,
    temperature: float = 0,
) -> dict | list:
    """Call the LLM with a JSON schema response contract, falling back to parse_json."""
    model = model or DEFAULT_MODEL
    _log(
        f"REQUEST_JSON [schema={schema_name}]",
        json.dumps(messages, indent=2, ensure_ascii=False),
    )

    kwargs = {
        "model": model,
        "messages": messages,
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": schema_name,
                "schema": schema,
                "strict": False,
            },
        },
    }
    if supports_temperature(model):
        kwargs["temperature"] = temperature

    try:
        response = client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content or "{}"
        _log(
            f"RESPONSE_JSON [model={model} schema={schema_name} tokens={response.usage.total_tokens if response.usage else 'unknown'}]",
            content,
        )
        return parse_json(content)
    except Exception as exc:
        _log(
            f"RESPONSE_JSON_FALLBACK [model={model} schema={schema_name}]",
            str(exc),
        )
        raw = call_llm(messages=messages, model=model, temperature=temperature)
        return parse_json(raw)


def parse_json(raw: str) -> dict | list:
    """Parse JSON from LLM output, handling markdown fences and trailing commas."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip())
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return json.loads(cleaned)
