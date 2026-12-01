"""Shared helpers used by every project: load the corpus and questions, call a model."""

import json
import os
from pathlib import Path

from openai import OpenAI

# OpenRouter model IDs are provider/model; one key reaches Claude and open models like Qwen.
MODEL = "anthropic/claude-opus-5.5"
HERE = Path(__file__).parent

client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ.get("OPENROUTER_API_KEY"))


def load_corpus() -> dict[str, str]:
    """Return {file name: text} for every document in shared/corpus."""
    return {p.name: p.read_text() for p in sorted((HERE / "corpus").glob("*.md"))}


def load_questions(split: str | None = None) -> list[dict]:
    """Return the questions, optionally only one split ("dev" or "test")."""
    with (HERE / "questions.jsonl").open() as f:
        questions = [json.loads(line) for line in f]
    return [q for q in questions if split in (None, q["split"])]


def ask(prompt: str, system: str, effort: str = "medium") -> str:
    """Send one user message through OpenRouter and return the text of the reply."""
    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=16000,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        extra_body={"reasoning": {"effort": effort, "exclude": True}},
    )
    choice = response.choices[0]
    if not choice.message.content:
        raise RuntimeError(f"Empty reply (finish_reason={choice.finish_reason})")
    return choice.message.content.strip()
