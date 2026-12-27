"""Bounded agent workflow: plan, retrieve, reflect, refine, synthesize."""

from __future__ import annotations

import re
from typing import Any, Callable

from research_scout.ollama import OllamaClient

TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)
STOP_WORDS = {"about", "after", "against", "among", "and", "are", "for", "from", "have", "into", "that", "the", "their", "them", "there", "these", "this", "through", "using", "what", "when", "where", "which", "with"}


def tokens(text: str) -> set[str]:
    return {token.lower() for token in TOKEN_RE.findall(text) if len(token) > 2 and token.lower() not in STOP_WORDS}


def rank_work(work: dict[str, Any], question: str) -> float:
    query_terms = tokens(question)
    document_terms = tokens(" ".join((work.get("title", ""), work.get("abstract", ""))))
    lexical = len(query_terms & document_terms) / max(1, len(query_terms))
    year = work.get("year")
    recency = max(0, min(1, ((year or 2000) - 2000) / 26))
    citations = min(1, (work.get("cited_by_count", 0) or 0) / 500)
    return lexical * 0.82 + recency * 0.10 + citations * 0.08


def validate_queries(value: Any, question: str) -> list[str]:
    raw_queries = value.get("queries") if isinstance(value, dict) else None
    if not isinstance(raw_queries, list):
        return [question]
    result: list[str] = []
    for candidate in raw_queries:
        if not isinstance(candidate, str):
            continue
        candidate = " ".join(candidate.split())
        if candidate and len(candidate) <= 180 and candidate not in result:
            result.append(candidate)
        if len(result) == 3:
            break
    return result or [question]


def validate_refinement(value: Any) -> str | None:
    if not isinstance(value, dict) or value.get("search_more") is not True:
        return None
    query = value.get("query")
    if not isinstance(query, str):
        return None
    query = " ".join(query.split())
    return query if query and len(query) <= 180 else None


class ResearchAgent:
    def __init__(self, model: OllamaClient, search: Callable[[str, int], list[dict[str, Any]]], limit: int = 8):
        if not 1 <= limit <= 20:
            raise ValueError("Result limit must be between 1 and 20.")
        self.model = model
        self.search = search
        self.limit = limit

    def run(self, question: str) -> dict[str, Any]:
        question = " ".join(question.split())
        if not question:
            raise ValueError("Research question cannot be empty.")

        plan = self.model.chat_json(
            "Create a search plan for this academic research question. Return JSON only with a 'queries' array of 1 to 3 concise OpenAlex search strings. Keep the question's meaning; do not answer it.\n"
            f"Question: {question}"
        )
        queries = validate_queries(plan, question)
        records = self._retrieve(queries)
        ranked = self._rank(records, question)
        coverage = self.model.chat_json(
            "You are checking search coverage, not answering the research question. Given the question and retrieved paper titles/abstract snippets, decide whether one additional focused search could fill a major gap. Return JSON only: {\"search_more\": boolean, \"query\": string, \"reason\": string}. Set search_more false if evidence is adequate or papers are too sparse. A query must be relevant and at most 180 characters.\n"
            f"Question: {question}\nRetrieved papers:\n{self._evidence_text(ranked[:self.limit], include_abstract=False)}"
        )
        refinement = validate_refinement(coverage)
        refinement_reason = str(coverage.get("reason", ""))[:300] if isinstance(coverage, dict) else ""
        if refinement and refinement not in queries:
            queries.append(refinement)
            records = self._retrieve([refinement], existing=records)
            ranked = self._rank(records, question)

        selected = ranked[:self.limit]
        if not selected:
            synthesis = "No papers were returned for these searches. Try a broader or differently worded research question."
        else:
            synthesis = self.model.chat(
                "Write a concise, balanced literature-scanning brief that answers the research question using ONLY the evidence below. Cite each substantive claim inline using the exact source IDs, e.g. [S1]. Never invent a citation, finding, author, or bibliographic detail. Distinguish reported evidence from uncertainty; mention when abstracts are missing or evidence is limited. Do not claim this is a systematic review.\n"
                f"Question: {question}\nEvidence:\n{self._evidence_text(selected, include_abstract=True)}"
            )
        return {"question": question, "queries": queries, "refinement_reason": refinement_reason, "papers": selected, "synthesis": synthesis}

    def _retrieve(self, queries: list[str], existing: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
        records = list(existing or [])
        seen = {record.get("id") for record in records}
        for query in queries:
            for record in self.search(query, self.limit):
                identifier = record.get("id")
                if identifier and identifier not in seen:
                    seen.add(identifier)
                    records.append(record)
        return records

    @staticmethod
    def _rank(records: list[dict[str, Any]], question: str) -> list[dict[str, Any]]:
        ordered = sorted(records, key=lambda work: rank_work(work, question), reverse=True)
        return [{**work, "source_id": f"S{index}"} for index, work in enumerate(ordered, start=1)]

    @staticmethod
    def _evidence_text(papers: list[dict[str, Any]], *, include_abstract: bool) -> str:
        blocks = []
        for paper in papers:
            abstract = paper.get("abstract") or "Abstract unavailable."
            if not include_abstract:
                abstract = abstract[:450]
            blocks.append(f"[{paper['source_id']}] {paper.get('title', 'Untitled')} ({paper.get('year') or 'year unknown'}). Abstract: {abstract}")
        return "\n".join(blocks) or "No papers retrieved."
