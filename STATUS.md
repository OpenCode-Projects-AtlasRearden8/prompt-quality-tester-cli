# STATUS: Prompt Quality Tester CLI

## What was built

A Python CLI tool that tests prompt effectiveness across local LLMs (via Ollama or
OpenAI-compatible endpoints). It measures consistency, adherence, and quality on
repeat runs, outputs a numerical score, and provides improvement suggestions —
all without needing API keys.

### Core modules

- **`prompt_tester/tester.py`** — Core scoring logic:
  - Consistency: Jaccard similarity between word sets across repeat runs
  - Adherence: Detection of word limits, bullet points, yes/no, boolean, and list
    constraints in prompt outputs
  - Quality: Heuristic scoring based on non-empty output, reasonable length,
    vocabulary variety, sentence punctuation, and absence of refusal patterns
  - Suggestions: Human-readable improvement tips based on score profiles
  - `__test__ = False` on `TestResult` dataclass to prevent pytest collection warnings

- **`prompt_tester/cli.py`** — CLI entry point with argparse:
  - `--endpoint`, `--model`, `--runs`, `--temperature` flags
  - Accepts one or more prompts as positional arguments
  - Outputs formatted score table with suggestions

- **`prompt_tester/__main__.py`** — Convenience entry point:
  - Run `python3 -m prompt_tester` (equivalent to `python3 -m prompt_tester.cli`)

- **`prompt_tester/__init__.py`** — Package init, exports

- **`tests/test_prompt_tester.py`** — 20 offline pytest tests (no API keys):
  - Consistency scoring (identical/different/single runs)
  - Adherence scoring (word limits, bullets, yes/no, boolean, list)
  - Quality scoring (basic, empty output)
  - Suggestion generation (all good, individual low, all low)
  - TestResult dataclass field verification
  - format_result output formatting
  - PromptTester initialization (defaults and custom)
  - Jaccard similarity (identical and disjoint strings)

### File inventory

| File | Purpose |
|------|---------|
| `idea.md` | Quality-gate idea specification (VERDICT: BUILD) |
| `LICENSE` | MIT license, Copyright (c) 2026 Asdale Dynamics, LLC |
| `README.md` | Warm, beginner-friendly usage docs with copy-paste commands |
| `pyproject.toml` | Package config, `prompt-quality-tester` CLI script entry point |
| `prompt_tester/__init__.py` | Package init |
| `prompt_tester/__main__.py` | Convenience module for `python -m prompt_tester` |
| `prompt_tester/cli.py` | CLI entry point |
| `prompt_tester/tester.py` | Core scoring logic |
| `tests/test_prompt_tester.py` | 20 offline pytest tests |

## How to run it

### Install

```bash
pip install -e .
```

Or explicitly:

```bash
python3 -m pip install -e .
```

### Test a single prompt

```bash
python3 -m prompt_tester "Summarize the topic in under 10 words."
```

### Test multiple prompts

```bash
python3 -m prompt_tester "List three risks" "Answer yes or no: Is this safe?"
```

### Custom endpoint, model, runs, temperature

```bash
python3 -m prompt_tester \
  --model llama3.2 \
  --endpoint http://localhost:11434/api/generate \
  --runs 5 \
  --temperature 0.3 \
  "Your prompt here"
```

### Run the offline test suite

```bash
python3 -m pytest
```

All 20 tests pass offline — no API keys, no network required.

## Verification results

- **20/20 pytest tests pass** (consistency, adherence, quality, suggestions,
  TestResult, format_result, PromptTester init/custom, Jaccard similarity)
- **CLI `python3 -m prompt_tester --help`** works correctly
- **CLI `python3 -m prompt_tester.cli --help`** works correctly
- **No pytest collection warnings** (clean test output)
- **No API keys or secrets** anywhere in the codebase
- **Fully functional offline** — all scoring logic works without an LLM running
  (`_call_endpoint` is the only network-dependent function)
- **MIT LICENSE** with exact copyright: `Copyright (c) 2026 Asdale Dynamics, LLC`
- **README** credits Asdale Dynamics, LLC; written in plain, warm English per
  the LLC's beginner-friendly style

## Known gaps

- No live LLM endpoint required for tests — all scoring functions are verified
  offline
- `_call_endpoint` in `tester.py` requires a running local LLM (Ollama or
  OpenAI-compatible) to test end-to-end, but all other logic is fully covered
- No coverage of edge cases like network timeouts or malformed JSON from the
  endpoint (handled via RuntimeError)
- The tool currently supports word-limit adherence detection for a few common
  patterns (under N words, bullets, yes/no, boolean, numbered list); additional
  constraint patterns can be added