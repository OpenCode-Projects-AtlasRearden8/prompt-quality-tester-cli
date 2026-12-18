Problem: Prompt engineers and AI hobbyists testing prompts across multiple local LLMs (via Ollama) have no way to systematically measure consistency, instruction adherence, and output quality across repeat runs. They manually copy-paste results into spreadsheets, losing track of which prompt version performed best, and cannot detect when a model's responses degrade over time. Example: A user writes a medical-administration prompt for a local LLM and runs it 5 times; they cannot reliably tell if the LLM consistently follows the "never exceed 10mg dosage" constraint or if output quality varies significantly between runs.

Who: AI prompt engineers, researchers, and developers working with local LLMs via Ollama or OpenAI-compatible endpoints who need to evaluate prompt effectiveness for projects, books, or automation workflows. Specifically: Dylan Asdale, nurse-turned-AI-author and founder of Asdale Dynamics, LLC, who tests prompts for "The Massive AI Manual" and needs reproducible quality metrics without API keys.

Today: They run prompts manually 3-5 times, copy results into a spreadsheet, and try to remember which variations worked best. This is time-consuming, error-prone, and they often give up after a few runs because the manual tracking is too heavy. Some use Ollama's console for one-off tests, but there's no systematic consistency or adherence measurement.

Alternatives: 
1. Promptfoo - widely used but requires API keys, doesn't focus on local LLMs primarily, and the free tier has limitations for local endpoint testing; also lacks built-in adherence scoring and consistency tracking across repeat runs.
2. Ollama's built-in test console - basic one-off testing only, no systematic consistency measurement, adherence scoring, or quality metrics across repeat runs; cannot output a score or improvement suggestions.

Why this wins: Automated consistency and adherence measurement on repeat runs without needing API keys; configurable for any OpenAI-compatible local endpoint; pytest-based test structure means no secrets in config; outputs a numerical score plus specific improvement suggestions per prompt; built specifically for the local-LLM / Ollama workflow that prompt engineers actually use; small enough to finish properly and integrate into beginner-friendly AI education tools.

VERDICT: BUILD