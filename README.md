# Prompt Quality Tester CLI

Test prompt effectiveness across local LLMs (via Ollama/OpenAI-compatible endpoints),
measure consistency, adherence, and quality on repeat runs, and get scores and
improvement suggestions.

## Installation

```bash
python -m pip install -e .
```

## Usage

Test a single prompt:

```bash
python -m prompt_tester.cli "Summarize the topic in under 10 words."
```

Test multiple prompts:

```bash
python -m prompt_tester.cli "List three risks" "Answer yes or no: Is this safe?"
```

Customize the model, endpoint, number of runs, and temperature:

```bash
python -m prompt_tester.cli --model llama3.2 --endpoint http://localhost:11434/api/generate --runs 5 --temperature 0.3 "Your prompt here"
```

Run the test suite offline (no API keys required):

```bash
python -m pytest
```

## What it does

For each prompt, the tool:

- Sends the prompt to your local LLM endpoint multiple times (default: 3)
- Measures **consistency** (how similar the outputs are across runs via Jaccard similarity)
- Measures **adherence** (whether the output respects constraints in the prompt, e.g. word limits, bullet points, yes/no answers)
- Measures **quality** (non-empty output, reasonable length, varied vocabulary, sentence punctuation)
- Computes an **overall score** (average of consistency, adherence, and quality)
- Outputs **human-readable improvement suggestions**

Output example:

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

- **endpoint**: OpenAI-compatible or Ollama endpoint URL (default: `http://localhost:11434/api/generate`)
- **model**: Model name to use for generation (default: `llama3.2`)
- **runs**: Number of repeat runs per prompt (default: 3)
- **temperature**: Sampling temperature (default: 0.7)

The tool works entirely offline — no API keys are required. It auto-detects
whether the endpoint uses an Ollama `/api/generate` format or an OpenAI-compatible
`/v1/chat/completions` format.

## Project goals

- Beginner-friendly AI tool for prompt evaluation
- Local-first: no secrets, no API keys needed
- Configurable for any local LLM endpoint
- pytest-based test suite for CI and offline verification
- Small enough to finish properly and maintain

---

Built by **Asdale Dynamics, LLC** for beginner-friendly AI education and practical tools.