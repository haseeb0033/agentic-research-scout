# Security policy

## Supported version

The latest version on the default branch is supported.

## Reporting a concern

Please report security concerns privately to the repository owner through GitHub's private vulnerability reporting feature, if enabled. Do not include confidential research materials or credentials in a public issue.

## Data handling

Research questions and search queries are sent to OpenAlex. Prompts and retrieved abstracts are sent to the configured Ollama endpoint; by default that is a local service at `localhost`. If you configure a remote endpoint, that provider receives the prompts and evidence. This tool does not store reports or credentials. Review your model provider's data-handling terms before use with unpublished or sensitive research.
