# prompt-compare

A small, local-first Python CLI that runs the **same prompt against two
OpenAI-compatible endpoints** (Ollama by default) and shows the two answers
side by side so you can see which model explains things more clearly.

Every run is saved to your computer as a timestamped JSON file and a
human-readable Markdown report. Nothing is sent to a cloud service, no account
is needed, and no API key is required — your prompts stay on your machine.

Built and published by **Asdale Dynamics, LLC**.

## Who this is for

This is for anyone who runs local models (for example through Ollama) and wants
to compare how two models answer the same question — without retyping the
prompt into two different browser tabs or chat windows.

It was built for Dylan Asdale, a registered nurse turned AI author and founder
of Asdale Dynamics, LLC. His book *The Massive AI Manual* and hub site
dylanasdale.github.io explain AI "like a friend would": plain English, step by
step, never condescending.

## Install

```bash
pip install .
```

Or run straight from the folder without installing:

```bash
python3 -m prompt_compare "your prompt" --model-a llama3.2 --model-b qwen2.5
```

## Usage

Both endpoints default to `http://localhost:11434`, which is Ollama's default.
The two `--model` options are required; everything else is optional.

Compare two models on the same prompt:

```bash
prompt-compare "Explain what an API key is like I am five" \
  --model-a llama3.2 --model-b qwen2.5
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

Pipe a prompt in:

```bash
cat prompts/my-prompt.txt | prompt-compare --model-a llama3.2 --model-b qwen2.5
```

Change the side-by-side width and request timeout:

```bash
prompt-compare "your prompt" --model-a llama3.2 --model-b qwen2.5 \
  --width 160 --timeout 120
```

Save runs to a different folder:

```bash
prompt-compare "your prompt" --model-a llama3.2 --model-b qwen2.5 \
  --run-dir ./comparisons
```

See all options:

```bash
prompt-compare --help
```

## What it looks like

Running:

```bash
prompt-compare "what is an api key" --model-a model-a --model-b model-b
```

prints a side-by-side diff like this:

```
model-a                                       | model-b                                       
----------------------------------------------------------------------------------------------------
This is model-a answering: what is an api key | This is model-b answering: what is an api key
```

Each run is also saved to `prompt_compare_runs/` as:

- `run-20261218T111609Z.json` — the raw request/response data for both models
- `run-20261218T111609Z.md` — a human-readable Markdown report

## How it works

1. Your prompt is POSTed to both endpoints' `/v1/chat/completions`
   (the OpenAI-compatible format Ollama and similar tools use).
2. Both answers are printed side by side, line by line.
3. The prompt, both answers, and the run metadata are saved locally so you can
   review or share them later.

## Requirements

- Python 3.9 or newer
- No third-party packages required (uses only the Python standard library)
- A running OpenAI-compatible endpoint (Ollama is the default) with the models
  you want to compare already available

## Troubleshooting

**Connection refused** — Make sure Ollama (or your endpoint) is running and
reachable at the URL you passed with `--endpoint-a` / `--endpoint-b`.

**Model not found** — Pull the model first, e.g. `ollama pull llama3.2`, then
pass its exact name with `--model-a` / `--model-b`.

**Empty answers** — Check that the model name is spelled exactly as the
endpoint reports it (Ollama is case-sensitive).

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credit

Created by **Asdale Dynamics, LLC** (Indiana, formed Oct 2026) — beginner-friendly
AI education, books, guides, and practical local-first tools. Dylan Asdale is a
registered nurse turned AI author; his book *The Massive AI Manual* and hub site
dylanasdale.github.io explain AI "like a friend would": plain English, step by
step, never condescending.
