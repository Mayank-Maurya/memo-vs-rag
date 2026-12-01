"""Shared helpers used by every project: load the corpus and questions, call Claude."""

import json
from pathlib import Path

import anthropic

MODEL = "claude-opus-5-5"
HERE = Path(__file__).parent

client = anthropic.Anthropic()


def load_corpus() -> dict[str, str]:
    """Return {file name: text} for every document in shared/corpus."""
    return {p.name: p.read_text() for p in sorted((HERE / "corpus").glob("*.md"))}


def load_questions(split: str | None = None) -> list[dict]:
    """Return the questions, optionally only one split ("dev" or "test")."""
    with (HERE / "questions.jsonl").open() as f:
        questions = [json.loads(line) for line in f]
    return [q for q in questions if split in (None, q["split"])]


def ask(prompt: str, system: str, effort: str = "medium") -> str:
    """Send one user message to Claude and return the text of the reply."""
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=system,
        output_config={"effort": effort},
        # If a safety classifier declines, the API retries on a fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError(f"Claude declined: {response.stop_details}")
    return "".join(b.text for b in response.content if b.type == "text").strip()
