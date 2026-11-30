# 03 · Can you trust the answers?

## Question

What does each system do when the answer is not in the documents, and can a wrong answer be caught?

## Why it matters

In legal, finance or medical use, a confident wrong answer with no source is worse than "I don't know". The paper did not test unanswerable questions, and MeMo gives no citations by design.

## Experiment

- Add ~15 `unanswerable` questions to the shared set: plausible, about entities in the corpus, but with no answer in it (e.g. a budget that was never stated).
- Run the best configurations from project 01 (raw-chunk RAG, Q&A-in-index RAG, trained Memory model), each with the 3-stage protocol.

## Metrics

- **Abstention rate** on unanswerable questions (higher is better).
- **Confident-wrong rate**: answered, wrong, no hedge.
- **Checkability**: share of answers that point to a source document that actually supports them.
- False abstention on answerable questions.

## Expectation (to be checked)

The trained Memory model invents answers (numbers and dates especially) far more often than either RAG variant, and none of its answers are checkable.

## Status

Planned.
