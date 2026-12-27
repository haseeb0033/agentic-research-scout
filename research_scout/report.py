"""Citation-preserving Markdown report output."""

from __future__ import annotations

from typing import Any


def format_report(result: dict[str, Any]) -> str:
    lines = [f"# Research brief: {result['question']}", "", "## Search plan", ""]
    lines.extend(f"- {query}" for query in result["queries"])
    lines.extend(["", "## Evidence-based synthesis", "", result["synthesis"], "", "## Sources", ""])
    if not result["papers"]:
        lines.append("No source records were returned.")
    for paper in result["papers"]:
        authors = ", ".join(paper.get("authors", [])[:3]) or "Author information unavailable"
        if len(paper.get("authors", [])) > 3:
            authors += " et al."
        year = paper.get("year") or "n.d."
        venue = f" *{paper['venue']}*" if paper.get("venue") else ""
        link = paper.get("doi") or paper.get("id")
        link_markdown = f" [{link}]({link})" if link else ""
        lines.append(f"- **[{paper['source_id']}]** {authors} ({year}). {paper.get('title', 'Untitled')}.{venue}{link_markdown} Cited by: {paper.get('cited_by_count', 0)}.")
    lines.extend(["", "---", "Generated with Agentic Research Scout. Verify sources and claims; this is not a systematic review.", ""])
    return "\n".join(lines)
