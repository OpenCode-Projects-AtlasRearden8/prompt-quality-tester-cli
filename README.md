# Prompt Quality Tester CLI

A friendly tool that helps you test how well your prompts work across local LLMs
(like Ollama or any OpenAI-compatible endpoint). It runs your prompt several
times, checks whether the outputs stay consistent, follow your instructions, and
sound good, then gives you a score plus plain-English suggestions for making the
prompt better.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education and practical tools.

## Installation

```bash
pip install -e .
```

Or install with Python directly:

```bash
python -m pip install -e .
```

## Usage

### Test a single prompt

```bash
python -m prompt_tester "Summarize the topic in under 10 words."
```

### Test multiple prompts at once

```bash
python -m prompt_tester "List three risks" "Answer yes or no: Is this safe?"
```

### Use a different model or endpoint

```bash
python -m prompt_tester --model llama3.2 --endpoint http://localhost:11434/api/generate --runs 5 --temperature 0.3 "Your prompt here"
```

### Run the test suite (no API keys needed)

```bash
python -m pytest
```

## What it does, step by step

For each prompt you give it, this tool:

1. **Sends the prompt to your local LLM** endpoint a few times (default: 3 runs).
2. **Measures consistency**: Are the outputs similar across runs, or do they vary wildly?
3. **Measures adherence**: Did the LLM follow your constraints — word limits, bullet points, yes/no answers, numbered lists?
4. **Measures quality**: Is the output non-empty, reasonable in length, varied in vocabulary, and properly punctuated?
5. **Computes an overall score**: The average of consistency, adherence, and quality.
6. **Suggests improvements**: Plain-English tips like “lower the temperature” or “restate your constraints more clearly.”

### Example output

```
Prompt: Summarize the topic in under 10 words.
Model: llama3.2  Endpoint: http://localhost:11434/api/generate
Runs: 3
Consistency: 0.95
Adherence:   1.0
Quality:     0.9
Overall:     0.98

Suggestions:
  - Prompt is performing well: consistency, adherence, and quality are all within acceptable ranges.
```

## Configuration

| Option | Default | What it does |
|--------|---------|--------------|
| `--endpoint` | `http://localhost:11434/api/generate` | Ollama or OpenAI-compatible URL |
| `--model` | `llama3.2` | Model name to use |
| `--runs` | `3` | How many times to repeat each prompt |
| `--temperature` | `0.7` | Sampling temperature (lower = more consistent) |

The tool auto-detects whether your endpoint uses Ollama's `/api/generate` format
or an OpenAI-compatible `/v1/chat/completions` format.

## Project goals

- **Beginner-friendly**: plain English, step by step, never condescending
- **Local-first**: no secrets, no API keys needed, runs entirely offline
- **Configurable endpoints**: works with Ollama or any OpenAI-compatible endpoint
- **Tested**: pytest suite verifies all scoring logic offline

---

Copyright (c) 2026 Asdale Dynamics, LLC. Built for beginner-friendly AI education and practical tools.