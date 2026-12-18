"""Core prompt testing logic: consistency, adherence, and quality metrics."""

from __future__ import annotations

import json
import urllib.request
import urllib.error
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TestResult:
    """Result of testing a single prompt against an LLM endpoint."""
    __test__ = False

    prompt: str
    model: str
    endpoint: str
    runs: list[str] = field(default_factory=list)
    consistency_score: float = 0.0
    adherence_score: float = 0.0
    quality_score: float = 0.0
    overall_score: float = 0.0
    suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "prompt": self.prompt,
            "model": self.model,
            "endpoint": self.endpoint,
            "runs": self.runs,
            "consistency_score": self.consistency_score,
            "adherence_score": self.adherence_score,
            "quality_score": self.quality_score,
            "overall_score": self.overall_score,
            "suggestions": self.suggestions,
        }


def _call_endpoint(endpoint: str, model: str, prompt: str, temperature: float = 0.7) -> str:
    """Send a prompt to an OpenAI-compatible / Ollama chat endpoint and return the text.

    Supports both Ollama /api/generate and OpenAI-compatible /v1/chat/completions
    response formats. No API keys are required for local endpoints.
    """
    if endpoint.rstrip("/").endswith("/api/generate"):
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        url = endpoint
    else:
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "stream": False,
        }
        url = endpoint.rstrip("/") + "/v1/chat/completions"

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Failed to reach endpoint {url}: {exc}") from exc

    parsed = json.loads(body)

    if "response" in parsed:
        return str(parsed.get("response", ""))
    choices = parsed.get("choices", [])
    if choices:
        message = choices[0].get("message", {})
        return str(message.get("content", ""))
    text = parsed.get("text", "")
    if text:
        return str(text)
    return ""


def _word_overlap(a: str, b: str) -> float:
    """Return Jaccard similarity between the word sets of two strings."""
    set_a = set(a.lower().split())
    set_b = set(b.lower().split())
    if not set_a and not set_b:
        return 1.0
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


def _consistency(runs: list[str]) -> float:
    """Measure how consistent outputs are across repeat runs (0.0 to 1.0).

    Computes average pairwise Jaccard similarity across all runs.
    """
    n = len(runs)
    if n < 2:
        return 1.0
    total = 0.0
    pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            total += _word_overlap(runs[i], runs[j])
            pairs += 1
    return total / pairs if pairs else 0.0


def _adherence(prompt: str, runs: list[str]) -> float:
    """Measure instruction adherence (0.0 to 1.0).

    Looks for common constraint keywords in the prompt (e.g. "under 50 words",
    "no more than", "list", "bullet", "numbered", "yes/no", "boolean") and
    checks whether each run's output respects them.
    """
    prompt_lower = prompt.lower()
    constraints: list[tuple[str, str]] = []

    import re

    m = re.search(r"under\s+(\d+)\s+words", prompt_lower)
    if m:
        limit = int(m.group(1))
        constraints.append(("word_limit", f"under {limit} words"))

    m = re.search(r"no more than\s+(\d+)\s+words", prompt_lower)
    if m:
        limit = int(m.group(1))
        constraints.append(("word_limit", f"no more than {limit} words"))

    m = re.search(r"in\s+(\d+)\s+words", prompt_lower)
    if m:
        limit = int(m.group(1))
        constraints.append(("word_limit", f"in {limit} words"))

    if "bullet" in prompt_lower or "bulleted" in prompt_lower:
        constraints.append(("bullets", "use bullet points"))
    if "numbered" in prompt_lower or "number list" in prompt_lower:
        constraints.append(("numbered", "use numbered list"))
    if "yes or no" in prompt_lower or "yes/no" in prompt_lower:
        constraints.append(("yes_no", "answer yes or no"))
    if "true or false" in prompt_lower:
        constraints.append(("boolean", "answer true or false"))
    if "list" in prompt_lower:
        constraints.append(("list", "provide a list"))

    if not constraints:
        return 1.0

    met = 0
    for _kind, _desc in constraints:
        satisfied = False
        for run in runs:
            run_lower = run.lower()
            if _kind == "word_limit":
                m2 = re.search(r"(\d+)", _desc)
                if m2:
                    limit = int(m2.group(1))
                    word_count = len(run.split())
                    if word_count <= limit:
                        satisfied = True
                        break
            elif _kind == "bullets":
                if "-" in run or "•" in run or "*" in run:
                    satisfied = True
                    break
            elif _kind == "numbered":
                if re.search(r"^\s*\d+\.", run, re.MULTILINE):
                    satisfied = True
                    break
            elif _kind == "yes_no":
                if run.strip().lower() in ("yes", "no") or (
                    "yes" in run_lower[:5] or "no" in run_lower[:5]
                ):
                    satisfied = True
                    break
            elif _kind == "boolean":
                if run.strip().lower() in ("true", "false"):
                    satisfied = True
                    break
            elif _kind == "list":
                if "-" in run or "•" in run or "*" in run or re.search(
                    r"^\s*\d+\.", run, re.MULTILINE
                ):
                    satisfied = True
                    break
        if satisfied:
            met += 1

    return met / len(constraints)


def _quality(runs: list[str]) -> float:
    """Measure output quality (0.0 to 1.0) based on heuristics.

    Factors: non-empty output, reasonable length, not repetitive,
    ends with sentence punctuation, contains varied vocabulary.
    """
    if not runs:
        return 0.0

    scores: list[float] = []
    for run in runs:
        score = 0.0
        text = run.strip()
        if text:
            score += 0.3
        if 10 <= len(text.split()) <= 500:
            score += 0.3
        words = text.split()
        if words and len(set(w.lower() for w in words)) / len(words) > 0.5:
            score += 0.2
        if text and text[-1] in ".!?":
            score += 0.1
        if len(text) > 0 and not text.lower().startswith(("i'm sorry", "i cannot", "i can't")):
            score += 0.1
        scores.append(score)

    return sum(scores) / len(scores)


def _suggestions(
    prompt: str,
    consistency: float,
    adherence: float,
    quality: float,
) -> list[str]:
    """Generate human-readable improvement suggestions based on scores."""
    suggestions: list[str] = []

    if consistency < 0.6:
        suggestions.append(
            "Consistency is low: try lowering temperature or adding more "
            "specific constraints to the prompt so outputs are stable across runs."
        )
    if adherence < 0.7:
        suggestions.append(
            "Adherence is low: restate constraints more clearly at the end "
            "of the prompt, e.g. 'Answer only with yes or no.'"
        )
    if quality < 0.6:
        suggestions.append(
            "Quality is low: shorten overly long outputs or add examples "
            "of the desired format to the prompt."
        )
    if consistency >= 0.6 and adherence >= 0.7 and quality >= 0.6:
        suggestions.append(
            "Prompt is performing well: consistency, adherence, and quality "
            "are all within acceptable ranges."
        )

    return suggestions


class PromptTester:
    """Test prompt effectiveness across repeat runs against a local LLM endpoint.

    Measures consistency, adherence, and quality, then outputs an overall
    score with improvement suggestions.
    """

    def __init__(
        self,
        endpoint: str = "http://localhost:11434/api/generate",
        model: str = "llama3.2",
        runs: int = 3,
        temperature: float = 0.7,
    ) -> None:
        self.endpoint = endpoint
        self.model = model
        self.runs = runs
        self.temperature = temperature

    def test(self, prompt: str) -> TestResult:
        """Run the prompt against the endpoint multiple times and score it."""
        raw_runs: list[str] = []
        for _ in range(self.runs):
            try:
                text = _call_endpoint(
                    self.endpoint, self.model, prompt, self.temperature
                )
            except RuntimeError:
                text = ""
            raw_runs.append(text)

        consistency = _consistency(raw_runs)
        adherence = _adherence(prompt, raw_runs)
        quality = _quality(raw_runs)

        overall = round((consistency + adherence + quality) / 3.0, 3)

        return TestResult(
            prompt=prompt,
            model=self.model,
            endpoint=self.endpoint,
            runs=raw_runs,
            consistency_score=round(consistency, 3),
            adherence_score=round(adherence, 3),
            quality_score=round(quality, 3),
            overall_score=overall,
            suggestions=_suggestions(prompt, consistency, adherence, quality),
        )

    def test_batch(self, prompts: list[str]) -> list[TestResult]:
        """Test multiple prompts and return results for each."""
        return [self.test(p) for p in prompts]


def format_result(result: TestResult) -> str:
    """Format a TestResult as a human-readable string."""
    lines: list[str] = [
        f"Prompt: {result.prompt}",
        f"Model: {result.model}  Endpoint: {result.endpoint}",
        f"Runs: {len(result.runs)}",
        f"Consistency: {result.consistency_score}",
        f"Adherence:   {result.adherence_score}",
        f"Quality:     {result.quality_score}",
        f"Overall:     {result.overall_score}",
        "",
        "Suggestions:",
    ]
    for s in result.suggestions:
        lines.append(f"  - {s}")
    return "\n".join(lines)
