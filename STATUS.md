# STATUS

## What was built

`prompt-compare` (version 0.1.0): a local-first Python CLI that runs the same
prompt against two configurable OpenAI-compatible endpoints (default Ollama at
http://localhost:11434), prints the answers side by side with differences
marked, and saves every run locally as timestamped JSON and Markdown files.
No accounts, no API keys, no prompt data leaves the machine.

Files:
- idea.md — idea validation with VERDICT: BUILD
- pyproject.toml — packaging (setuptools), `prompt-compare` console script, pytest config
- prompt_compare/__init__.py
- prompt_compare/__main__.py — `python -m prompt_compare` entry point
- prompt_compare/client.py — OpenAI-compatible `/v1/chat/completions` client
- prompt_compare/compare.py — dual-endpoint comparison, side-by-side diff, local save
- prompt_compare/cli.py — argparse CLI
- tests/test_client.py — client unit tests with mocked endpoints
- tests/test_compare.py — comparison/save unit tests with mocked endpoints
- tests/test_cli.py — CLI unit tests with mocked compare
- README.md — usage section with copy-paste commands; credits Asdale Dynamics, LLC
- LICENSE — MIT, Copyright (c) 2026 Asdale Dynamics, LLC

## How to run

```bash
# From source
python3 -m prompt_compare "Explain what an API key is like I am five" --model-a llama3.2 --model-b qwen2.5

# Different endpoints
python3 -m prompt_compare "your prompt" \
  --endpoint-a http://localhost:11434 --model-a llama3.2 \
  --endpoint-b http://localhost:11434 --model-b qwen2.5

# From stdin
cat prompts/my-prompt.txt | python3 -m prompt_compare --model-a llama3.2 --model-b qwen2.5

# Saved runs appear in prompt_compare_runs/ (timestamped .json and .md)
```

## Verification results

- `python3 -m pytest`: 11 passed, 0 failed (mocked endpoints; no network, no API keys)
- End-to-end smoke test against a mock local OpenAI-compatible server: return code 0, side-by-side output correct, `.json` and `.md` run files written with prompt, models, endpoints, and answers
- `pip install . --no-build-isolation --no-deps --target <dir>` succeeds; `python3 -m prompt_compare --help` works from the installed package
- No third-party runtime dependencies (stdlib only); tests require pytest

## Known gaps

- Single-turn only (no conversation history)
- No streaming; waits for full response (--timeout controls the limit, default 60s)
- No system prompt option
- Ollama must be running locally with the requested models pulled; endpoints default to localhost:11434
- Packaged install requires `--break-system-packages` or `--target` on PEP 668 systems; running from source with `python3 -m prompt_compare` works without install
