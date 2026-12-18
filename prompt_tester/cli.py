"""CLI entry-point for the prompt-quality-tester package."""

import argparse
import sys

from .tester import PromptTester, TestResult, format_result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Test prompt effectiveness across local LLMs (via Ollama/OpenAI-compatible). "
        "Measures consistency, adherence, and quality on repeat runs, outputs score "
        "and improvement suggestions."
    )
    parser.add_argument(
        "--endpoint",
        default="http://localhost:11434/api/generate",
        help="OpenAI-compatible or Ollama endpoint URL",
    )
    parser.add_argument(
        "--model",
        default="llama3.2",
        help="Model name to use for generation",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=3,
        help="Number of repeat runs per prompt",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature",
    )
    parser.add_argument(
        "prompts",
        nargs="+",
        help="One or more prompts to test",
    )
    args = parser.parse_args(argv)

    tester = PromptTester(
        endpoint=args.endpoint,
        model=args.model,
        runs=args.runs,
        temperature=args.temperature,
    )

    results: list[TestResult] = tester.test_batch(args.prompts)

    for r in results:
        print(format_result(r))
        print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
