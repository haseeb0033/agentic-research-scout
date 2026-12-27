"""Small standard-library client for OpenAlex works search."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

OPENALEX_URL = "https://api.openalex.org/works"
SELECT_FIELDS = "id,doi,title,authorships,publication_year,abstract_inverted_index,cited_by_count,primary_location"


def reconstruct_abstract(index: dict[str, list[int]] | None) -> str:
    if not index:
        return ""
    words: list[tuple[int, str]] = []
    for word, positions in index.items():
        if isinstance(word, str) and isinstance(positions, list):
            words.extend((position, word) for position in positions if isinstance(position, int) and position >= 0)
    return " ".join(word for _, word in sorted(words))


def search_works(query: str, limit: int = 20, timeout: int = 25) -> list[dict[str, Any]]:
    if not 1 <= limit <= 20:
        raise ValueError("OpenAlex result limit must be between 1 and 20.")
    params = {"search": query, "per-page": limit, "select": SELECT_FIELDS}
    mailto = os.getenv("OPENALEX_MAILTO")
    if mailto:
        params["mailto"] = mailto
    request = Request(f"{OPENALEX_URL}?{urlencode(params)}", headers={"User-Agent": "AgenticResearchScout/1.0 (research discovery tool)"})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"OpenAlex returned HTTP {exc.code}.") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach OpenAlex: {exc.reason}") from exc
    except (TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"OpenAlex response could not be read: {exc}") from exc

    results = payload.get("results")
    if not isinstance(results, list):
        raise RuntimeError("OpenAlex response did not contain a results list.")
    return [normalize_work(item) for item in results if isinstance(item, dict)]


def normalize_work(item: dict[str, Any]) -> dict[str, Any]:
    authors = []
    for authorship in item.get("authorships") or []:
        author = (authorship.get("author") or {}).get("display_name")
        if author:
            authors.append(author)
    location = item.get("primary_location") or {}
    source = location.get("source") or {}
    return {
        "id": str(item.get("id") or ""),
        "doi": item.get("doi") or "",
        "title": item.get("title") or "Untitled work",
        "authors": authors,
        "year": item.get("publication_year"),
        "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
        "cited_by_count": int(item.get("cited_by_count") or 0),
        "venue": source.get("display_name") or "",
    }
