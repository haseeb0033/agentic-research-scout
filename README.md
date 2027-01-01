# Agentic Research Scout

An evidence-first research assistant for the real-world problem of finding and synthesizing relevant academic work without trusting an LLM to invent its sources. It plans literature searches, retrieves papers from OpenAlex, reflects on coverage, optionally expands the search once, then drafts a cited synthesis with a local Ollama model.

**AI areas:** agentic AI (plan → tool use → reflect → refine → synthesize), NLP (natural-language query planning and evidence synthesis), and responsible retrieval-augmented generation (RAG).

## Live browser demo

[Open the working demo](https://haseeb0033.github.io/agentic-research-scout/demo/)

The browser demo exercises the lexical ranking, deduplication, stable evidence IDs and Markdown drafting stages using fictional example data or your own normalized records. It does not call OpenAlex or Ollama or generate synthesis; the full agent remains the Python CLI. Verified in browser: four fixture records produce three unique ranked sources; changing question reorders evidence; two records with same ID produce a single result.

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

## Installation

1. Install Git, Python 3.10 or newer, and [Ollama](https://ollama.com/download) for your operating system.
2. Clone the project and open its root folder:

```sh
git clone https://github.com/haseeb0033/agentic-research-scout.git
cd agentic-research-scout
```

3. Pull a model that fits your hardware. Start Ollama if it is not already running (the desktop application may already have started it):

```sh
ollama pull qwen2.5:7b
ollama serve
```

The project uses the Python standard library; there are no Python packages to install. First model download and OpenAlex searches require connectivity; model inference runs on your configured Ollama endpoint.

## Quick start

In another terminal, from the project directory:

```sh
python -m research_scout "How are cities using computer vision to detect potholes, and what are the main limitations?" --output report.md
```

If Ollama runs on another local address or you use another model:

```sh
python -m research_scout "Your research question" --ollama-url http://127.0.0.1:11434 --model llama3.1:8b --limit 8
```

Set `OPENALEX_MAILTO` to your contact email to identify requests to OpenAlex (recommended). The default result count is 8; allowed range is 1–20. The report is written only if `--output` is provided.

## Expected results

A successful run prints Markdown with a research question, a search plan, an evidence-based synthesis and a source bibliography. If you provide `--output report.md`, the same content is saved to that file. The CLI prints a confirmation on standard error. With no retrieved records, the source section states that no source records were returned.

The following shortened **illustrative sample uses the fictional fixture from the mocked agent test**, not a real literature search:

```markdown
# Research brief: How does computer vision detect potholes?

## Search plan
- urban pothole detection computer vision
- pothole detection
- pothole detection sensor datasets

## Evidence-based synthesis
Studies report varied detection results [S1].

## Sources
- [S1] A. Researcher (2024). Pothole detection using computer vision.
  [Fictional test record; not a real citation.]
```

Actual source IDs, titles, links, search coverage and generated text vary with the question, corpus and model. A citation identifier alone does not verify that a claim is supported. Open the actual returned papers before using the brief.

**Offline validation:** the mocked regression in [tests/test_agent.py](tests/test_agent.py) checks that the workflow makes two planned searches and one refinement, deduplicates repeated papers, assigns one stable source ID and retains that ID in the report. It also checks that empty questions are rejected. It is not a live retrieval benchmark.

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
