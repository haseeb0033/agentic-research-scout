"""Command-line interface."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from research_scout.agent import ResearchAgent
from research_scout.ollama import OllamaClient
from research_scout.openalex import search_works
from research_scout.report import format_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search OpenAlex and synthesize a cited research brief with a local Ollama model.")
    parser.add_argument("question", help="Research question in plain language")
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"), help="Local Ollama model (default: qwen2.5:7b)")
    parser.add_argument("--ollama-url", default=os.getenv("OLLAMA_URL", "http://localhost:11434"), help="Ollama base URL")
    parser.add_argument("--limit", type=int, default=8, help="Maximum papers in the final brief (1-20)")
    parser.add_argument("--output", type=Path, help="Optional path for a Markdown report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not 1 <= args.limit <= 20:
        print("Error: --limit must be between 1 and 20.", file=sys.stderr)
        return 2
    try:
        agent = ResearchAgent(OllamaClient(args.ollama_url, args.model), search_works, args.limit)
        result = agent.run(args.question)
        report = format_report(result)
        print(report)
        if args.output:
            args.output.write_text(report, encoding="utf-8")
            print(f"\nSaved report to {args.output}", file=sys.stderr)
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0
