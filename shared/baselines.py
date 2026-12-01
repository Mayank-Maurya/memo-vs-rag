"""Reference rows for every results table.

- no context: Claude answers from its own knowledge (the floor; should be near 0)
- gold docs: the right documents are pasted into the prompt (the ceiling)

Usage: uv run python -m shared.baselines [dev|test]
Writes every answer and verdict to shared/results/baselines-<split>.jsonl for hand checking.
"""

import json
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from shared.judge import judge
from shared.lib import HERE, ask, load_corpus, load_questions

ANSWER_SYSTEM = (
    "Answer the question in one or two sentences. "
    "If you don't know, or the documents don't say, reply exactly: I don't know."
)


def no_context(question: dict, corpus: dict[str, str]) -> str:
    return ask(question["question"], ANSWER_SYSTEM)


def gold_docs(question: dict, corpus: dict[str, str]) -> str:
    # Unanswerable questions have no right documents, so they get the whole corpus.
    names = question["source_docs"] or list(corpus)
    docs = "\n\n".join(f'<document name="{n}">\n{corpus[n]}\n</document>' for n in names)
    return ask(f"{docs}\n\nQuestion: {question['question']}", ANSWER_SYSTEM)


SYSTEMS = {"no context": no_context, "gold docs": gold_docs}


def run(item: tuple[str, dict], corpus: dict[str, str]) -> dict:
    system, q = item
    answer = SYSTEMS[system](q, corpus)
    return {
        "id": q["id"],
        "type": q["type"],
        "system": system,
        "answer": answer,
        "correct": judge(q["question"], q["answer"], answer),
    }


def main() -> None:
    split = sys.argv[1] if len(sys.argv) > 1 else "test"
    corpus = load_corpus()
    items = [(s, q) for s in SYSTEMS for q in load_questions(split)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(lambda item: run(item, corpus), items))

    out = HERE / "results" / f"baselines-{split}.jsonl"
    out.parent.mkdir(exist_ok=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

    # Accuracy table: one row per system, one column per question type.
    types = ["fact", "reverse", "cross", "unanswerable", "all"]
    scores = defaultdict(list)
    for r in rows:
        scores[r["system"], r["type"]].append(r["correct"])
        scores[r["system"], "all"].append(r["correct"])
    print(f"| {split} | " + " | ".join(types) + " |")
    print("|---" * (len(types) + 1) + "|")
    for system in SYSTEMS:
        cells = []
        for t in types:
            marks = scores[system, t]
            cells.append(f"{sum(marks)}/{len(marks)}" if marks else "-")
        print(f"| {system} | " + " | ".join(cells) + " |")
    print(f"\nAnswers and verdicts: {out.relative_to(HERE.parent)}")


if __name__ == "__main__":
    main()
