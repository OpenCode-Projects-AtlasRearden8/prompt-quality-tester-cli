"""Pytest tests for prompt-quality-tester — offline, no API keys required."""

from prompt_tester.tester import (
    _adherence,
    _consistency,
    _quality,
    _suggestions,
    TestResult,
    PromptTester,
    format_result,
)


def test_consistency_identical_runs() -> None:
    """Identical runs should yield perfect consistency."""
    result = _consistency(["hello world", "hello world"])
    assert result == 1.0


def test_consistency_different_runs() -> None:
    """Different runs should yield lower consistency."""
    result = _consistency(["hello world", "goodbye world"])
    assert 0.0 <= result < 1.0


def test_consistency_single_run() -> None:
    """A single run should return perfect consistency by convention."""
    result = _consistency(["hello world"])
    assert result == 1.0


def test_adherence_word_limit() -> None:
    """Prompt with 'under 10 words' constraint should be enforced."""
    prompt = "Summarize the topic in under 10 words."
    runs = [
        "The cat sits.",
        "A small cat perches.",
    ]
    score = _adherence(prompt, runs)
    assert score == 1.0, f"Expected 1.0, got {score}"


def test_adherence_exceeds_word_limit() -> None:
    """Prompt with 'under 5 words' constraint should fail when output is longer."""
    prompt = "Say something in under 5 words."
    runs = ["The quick brown fox jumps over the lazy dog."]
    score = _adherence(prompt, runs)
    assert score == 0.0, f"Expected 0.0, got {score}"


def test_adherence_bullets() -> None:
    """Prompt asking for bullets should be detected and scored."""
    prompt = "List your favorites using bullet points."
    runs = ["- apple\n- banana\n- cherry"]
    score = _adherence(prompt, runs)
    assert score == 1.0, f"Expected 1.0, got {score}"


def test_adherence_yes_no() -> None:
    """Prompt asking for yes/no should detect yes/no answers."""
    prompt = "Answer yes or no: Is the sky blue?"
    runs = ["Yes", "No", "yes"]
    score = _adherence(prompt, runs)
    assert score == 1.0, f"Expected 1.0, got {score}"


def test_quality_basic() -> None:
    """Quality should be >0 for non-empty, reasonable-length output."""
    runs = ["The quick brown fox jumps over the lazy dog."]
    score = _quality(runs)
    assert 0.0 < score <= 1.0


def test_quality_empty() -> None:
    """Quality should be 0 for empty output."""
    runs = [""]
    score = _quality(runs)
    assert score == 0.0


def test_suggestions_all_good() -> None:
    """When all scores are good, suggestion should indicate prompt is performing well."""
    sugg = _suggestions("Some prompt", consistency=0.8, adherence=0.9, quality=0.7)
    assert any("performing well" in s for s in sugg)


def test_suggestions_low_consistency() -> None:
    """Low consistency should suggest stabilizing the prompt."""
    sugg = _suggestions("Some prompt", consistency=0.3, adherence=0.8, quality=0.8)
    assert any("Consistency is low" in s for s in sugg)


def test_suggestions_low_adherence() -> None:
    """Low adherence should suggest restating constraints."""
    sugg = _suggestions("Some prompt", consistency=0.8, adherence=0.3, quality=0.8)
    assert any("Adherence is low" in s for s in sugg)


def test_suggestions_low_quality() -> None:
    """Low quality should suggest shortening/adding examples."""
    sugg = _suggestions("Some prompt", consistency=0.8, adherence=0.8, quality=0.3)
    assert any("Quality is low" in s for s in sugg)


def test_suggestions_low_all() -> None:
    """All low scores should generate multiple suggestions."""
    sugg = _suggestions("Some prompt", consistency=0.3, adherence=0.3, quality=0.3)
    assert len(sugg) >= 2


def test_result_fields() -> None:
    """TestResult should have all expected fields."""
    result = TestResult(
        prompt="Test prompt",
        model="test-model",
        endpoint="http://localhost:11434/api/generate",
        consistency_score=0.8,
        adherence_score=0.7,
        quality_score=0.9,
        overall_score=0.8,
        suggestions=["Test suggestion"],
    )
    assert result.prompt == "Test prompt"
    assert result.consistency_score == 0.8
    assert result.adherence_score == 0.7
    assert result.quality_score == 0.9
    assert result.overall_score == 0.8
    assert result.suggestions == ["Test suggestion"]


def test_format_result() -> None:
    """format_result should produce a non-empty string."""
    result = TestResult(
        prompt="Test prompt",
        model="test-model",
        endpoint="http://localhost:11434/api/generate",
        consistency_score=0.8,
        adherence_score=0.7,
        quality_score=0.9,
        overall_score=0.8,
        suggestions=["Test suggestion"],
    )
    text = format_result(result)
    assert isinstance(text, str)
    assert len(text) > 0


def test_prompt_tester_initialization() -> None:
    """PromptTester should initialize with sensible defaults."""
    tester = PromptTester()
    assert tester.endpoint == "http://localhost:11434/api/generate"
    assert tester.model == "llama3.2"
    assert tester.runs == 3
    assert tester.temperature == 0.7


def test_prompt_tester_custom() -> None:
    """PromptTester should accept custom parameters."""
    tester = PromptTester(
        endpoint="http://localhost:8080/v1/chat/completions",
        model="my-model",
        runs=5,
        temperature=0.5,
    )
    assert tester.endpoint == "http://localhost:8080/v1/chat/completions"
    assert tester.model == "my-model"
    assert tester.runs == 5
    assert tester.temperature == 0.5


def test_jaccard_identical() -> None:
    """Jaccard similarity of a string with itself should be 1.0."""
    from prompt_tester.tester import _word_overlap
    result = _word_overlap("hello world hello", "hello world hello")
    assert result == 1.0


def test_jaccard_disjoint() -> None:
    """Jaccard similarity of disjoint strings should reflect shared words."""
    from prompt_tester.tester import _word_overlap
    # "hello world" and "goodbye world" share "world": Jaccard = 1/3
    result = _word_overlap("hello world", "goodbye world")
    assert abs(result - 1 / 3) < 1e-9
