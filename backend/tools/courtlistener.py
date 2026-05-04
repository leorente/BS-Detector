"""CourtListener API client for citation verification.

All functions return None / False on any error so callers can fall back
to model-only verification when the API is unavailable or not configured.

Set COURTLISTENER_API_TOKEN in .env to enable. Without a token every
function returns a graceful no-match result.
"""

import logging
import os
import re

import requests
from dotenv import load_dotenv

load_dotenv()

_TOKEN = os.getenv("COURTLISTENER_API_TOKEN", "")
_BASE = "https://www.courtlistener.com/api/rest/v4"
_TIMEOUT = 8
_logger = logging.getLogger("courtlistener")


def _headers() -> dict[str, str]:
    h = {"Content-Type": "application/json"}
    if _TOKEN:
        h["Authorization"] = f"Token {_TOKEN}"
    return h


def _get(path: str, params: dict | None = None) -> dict | None:
    if not _TOKEN:
        return None
    try:
        resp = requests.get(
            f"{_BASE}{path}",
            headers=_headers(),
            params=params or {},
            timeout=_TIMEOUT,
        )
        if resp.status_code == 200:
            return resp.json()
        _logger.debug("CourtListener %s → %s", path, resp.status_code)
    except Exception as exc:
        _logger.debug("CourtListener error: %s", exc)
    return None


def search_case(case_name: str, citation_string: str) -> dict | None:
    """Search for a case by name and/or citation string.

    Returns the first matching cluster result dict, or None.
    """
    query = f'"{case_name}"' if case_name else citation_string
    data = _get("/search/", {"q": query, "type": "o", "format": "json"})
    if not data:
        return None
    results = data.get("results") or []
    if results:
        return results[0]
    return None


def fetch_opinion_text(cluster_id: str | int) -> str | None:
    """Fetch the plain text of the first opinion in a cluster.

    Returns None if the cluster or opinion is not found.
    """
    data = _get(f"/clusters/{cluster_id}/")
    if not data:
        return None
    sub_opinions = data.get("sub_opinions") or []
    if not sub_opinions:
        return None
    opinion_url = sub_opinions[0]
    opinion_id = re.search(r"/(\d+)/?$", str(opinion_url))
    if not opinion_id:
        return None
    opinion_data = _get(f"/opinions/{opinion_id.group(1)}/")
    if not opinion_data:
        return None
    return (
        opinion_data.get("plain_text")
        or opinion_data.get("html_with_citations")
        or opinion_data.get("html")
        or None
    )


def quote_in_opinion(quote: str, opinion_text: str) -> bool:
    """Return True if a cleaned version of the quote appears in the opinion text."""
    if not quote or not opinion_text:
        return False
    clean = re.sub(r"\s+", " ", quote.strip().lower())
    text = re.sub(r"\s+", " ", opinion_text.lower())
    return clean in text


def verify_citation(case_name: str | None, citation_string: str, direct_quote: str | None) -> dict:
    """Attempt to verify a citation via CourtListener.

    Returns a dict with:
      - found (bool): whether the case was located
      - cluster_id (str | None)
      - case_name_found (str | None)
      - quote_in_text (bool | None): None if no quote to check or text unavailable
      - source_url (str | None)
    """
    result: dict = {
        "found": False,
        "cluster_id": None,
        "case_name_found": None,
        "quote_in_text": None,
        "source_url": None,
    }

    cluster = search_case(case_name or "", citation_string)
    if not cluster:
        return result

    result["found"] = True
    result["cluster_id"] = str(cluster.get("cluster_id") or cluster.get("id") or "")
    result["case_name_found"] = cluster.get("caseName") or cluster.get("case_name")
    result["source_url"] = cluster.get("absolute_url")

    if direct_quote and result["cluster_id"]:
        opinion_text = fetch_opinion_text(result["cluster_id"])
        if opinion_text:
            result["quote_in_text"] = quote_in_opinion(direct_quote, opinion_text)

    return result
