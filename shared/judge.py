"""The grader: one LLM judge, same prompt for every project."""

from shared.lib import ask

JUDGE_SYSTEM = """You grade answers to questions about a set of company documents.
Compare the system answer with the reference answer and reply with exactly one word: correct or incorrect.

- correct: the system answer states the same facts as the reference. Extra detail and different wording are fine.
- incorrect: a fact from the reference is missing or wrong, or the answer hedges between options.
- If the reference says the answer is not stated in the documents, the system answer is correct only if it says it does not know or cannot find it."""


def judge(question: str, reference: str, answer: str) -> bool:
    """Return True if the judge marks the answer correct."""
    prompt = (
        f"<question>{question}</question>\n"
        f"<reference_answer>{reference}</reference_answer>\n"
        f"<system_answer>{answer}</system_answer>"
    )
    verdict = ask(prompt, JUDGE_SYSTEM, effort="low").lower().strip(" .*")
    if verdict not in ("correct", "incorrect"):
        raise ValueError(f"Judge replied {verdict!r}, expected 'correct' or 'incorrect'")
    return verdict == "correct"
