# Contributing

Thanks for helping improve Research Scout. Keep contributions evidence-traceable, privacy-aware, and bounded in their use of external services.

## Development

- Python 3.10+; application code uses only the standard library.
- Run tests with `python -m unittest discover -s tests -v`.
- Use mocked OpenAlex and Ollama responses for tests; unit tests must not require network access or a running model.
- Keep model-generated query strings validated and bounded. Do not add arbitrary code execution or unbounded agent loops.

## Pull requests

Explain the user problem, behavior change, tests run, and any privacy or model limitations. Do not include real unpublished research, API credentials, or personal data in fixtures or logs.
