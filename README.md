# prompt-compare

Local-first Python CLI that runs the same prompt against two OpenAI-compatible
endpoints (default Ollama on localhost) and diffs the outputs side by side.
Every run is saved locally as JSON and Markdown. No accounts, no API keys, and
no prompt data leaves your machine.

Built and published by Asdale Dynamics, LLC.

## Install

```bash
pip install .
```

Or run without installing:

```bash
python -m prompt_compare "your prompt" --model-a llama3.2 --model-b qwen2.5
```

## Usage

Compare two models on the same prompt (both endpoints default to
`http://localhost:11434`, Ollama's default):

```bash
prompt-compare "Explain what an API key is like I am five" --model-a llama3.2 --model-b qwen2.5
```

Use different endpoints:

```bash
prompt-compare "Explain what an API key is like I am five" \
  --endpoint-a http://localhost:11434 --model-a llama3.2 \
  --endpoint-b http://localhost:11434 --model-b qwen2.5
```

Read the prompt from a file:

```bash
prompt-compare "$(cat prompts/my-prompt.txt)" --model-a llama3.2 --model-b qwen2.5
```

Or pipe it in:

```bash
cat prompts/my-prompt.txt | prompt-compare --model-a llama3.2 --model-b qwen2.5
```

Change the side-by-side width and request timeout:

```bash
prompt-compare "your prompt" --model-a llama3.2 --model-b qwen2.5 --width 160 --timeout 120
```

Save runs to a different directory:

```bash
prompt-compare "your prompt" --model-a llama3.2 --model-b qwen2.5 --run-dir ./comparisons
```

## What happens

1. The prompt is POSTed to both endpoints' `/v1/chat/completions` (OpenAI-compatible, works with Ollama).
2. Both answers print side by side, with differences marked.
3. Each run is saved to `--run-dir` (default `prompt_compare_runs/`) as a
   timestamped `.json` (raw data) and `.md` (human-readable report).

## Requirements

Python 3.9 or newer. No third-party packages required.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credit

Created by Asdale Dynamics, LLC (Indiana, formed Oct 2026) — beginner-friendly
AI education, books, guides, and practical local-first tools. Dylan Asdale is a
registered nurse turned AI author; his book *The Massive AI Manual* and hub site
dylanasdale.github.io explain AI "like a friend would": plain English, step by
step, never condescending.
