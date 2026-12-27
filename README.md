# Agentic Research Scout

An evidence-first research assistant for the real-world problem of finding and synthesizing relevant academic work without trusting an LLM to invent its sources. It plans literature searches, retrieves papers from OpenAlex, reflects on coverage, optionally expands the search once, then drafts a cited synthesis with a local Ollama model.

**AI areas:** agentic AI (plan → tool use → reflect → refine → synthesize), NLP (natural-language query planning and evidence synthesis), and responsible retrieval-augmented generation (RAG).

## Interface preview

![Illustrative Agentic Research Scout report interface mockup](assets/research-scout-ui-mockup.svg)

This is an illustrative report-view mockup. The current project is a command-line tool that prints the cited research brief in Markdown; it does not include a graphical dashboard.

## What it does

1. Takes a research question in plain language.
2. Uses a local language model to suggest up to three search queries.
3. Calls the OpenAlex works API and deduplicates/ranks papers using transparent lexical relevance, year, and citation signals.
4. Asks the model whether the retrieved set has an important coverage gap. If so, it runs at most one validated refinement search.
5. Gives the model only retrieved titles and abstracts to synthesize, with stable source IDs such as `[S1]`.
6. Prints the answer and full bibliographic links, and optionally writes a Markdown report.

The agent never executes model-proposed code or arbitrary tools. Search refinement and network scope are bounded. Source records remain visible so a researcher can verify claims.

## Requirements

- Python 3.10 or newer (standard library only).
- [Ollama](https://ollama.com/) running locally with a model pulled, for example `ollama pull qwen2.5:7b`.
- Network access to OpenAlex and the local Ollama service.

No cloud LLM key or Python package installation is needed. OpenAlex provides bibliographic metadata and, where available, abstracts. This project does not bypass paywalls or download full-text papers.

## Quick start

```sh
ollama pull qwen2.5:7b
ollama serve
```

In another terminal, from the project directory:

```sh
python -m research_scout "How are cities using computer vision to detect potholes, and what are the main limitations?" --output report.md
```

If Ollama runs on another local address or you use another model:

```sh
python -m research_scout "Your research question" --ollama-url http://127.0.0.1:11434 --model llama3.1:8b --limit 8
```

Set `OPENALEX_MAILTO` to your contact email to identify requests to OpenAlex (recommended). The default result count is 8; allowed range is 1–20. The report is written only if `--output` is provided.

## Project layout

- `research_scout/agent.py` — bounded plan/retrieve/reflect/refine/synthesize workflow and evidence ranking.
- `research_scout/openalex.py` — OpenAlex search client and abstract reconstruction.
- `research_scout/ollama.py` — local Ollama chat client and strict JSON response parsing.
- `research_scout/report.py` — Markdown report formatting.
- `research_scout/cli.py` — command-line interface.
- `tests/` — standard-library unit tests with mocked model and search responses.

## Tests

```sh
python -m unittest discover -s tests -v
```

The tests do not require Ollama or network access.

## Design and safety notes

- **Bounded autonomy:** one planning call, no more than one optional refinement search, and one synthesis call. No shell, browser, or arbitrary tool execution.
- **Evidence-first:** the model sees a fixed set of retrieved papers, each assigned an ID. The bibliography is generated from OpenAlex records, not from model output.
- **Transparent ranking:** lexical overlap is the primary relevance signal; citation counts and recency are weak tie-breakers, not measures of truth or quality.
- **Local inference:** prompts and abstracts are sent only to the configured Ollama endpoint. Search terms are sent to OpenAlex. Avoid sensitive or unpublished research questions unless you are comfortable with those services receiving them.
- **Limitations:** OpenAlex coverage and abstracts vary; ranking can miss relevant work; abstracts can be incomplete; a local model can still produce unsupported statements. Verify each cited paper and claim before using the report in academic or professional work.
- **Not a systematic review:** this is a discovery and drafting aid, not a reproducible systematic-review protocol or substitute for expert judgment.

## Contributing

Keep retrieval bounded, citations traceable, and external services explicit. See [CONTRIBUTING.md](CONTRIBUTING.md). Please use synthetic examples and never commit private or unpublished source material.

## License

MIT. See [LICENSE](LICENSE).
