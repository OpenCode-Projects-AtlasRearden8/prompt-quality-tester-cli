"""Prompt quality tester for local LLMs via Ollama/OpenAI-compatible endpoints."""

from .tester import PromptTester, TestResult

__all__ = ["PromptTester", "TestResult"]
