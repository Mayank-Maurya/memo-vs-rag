# 06 · Can the two be combined?

## Question

Can the trained Memory model plan the search while RAG supplies the evidence and citations?

## Design

1. The Memory model reads the question and proposes the likely entity (person, project, incident) and 2–3 rewritten search queries.
2. Those queries hit the Q&A-in-index store and the raw-chunk store.
3. The Executive answers **only** from retrieved text, with citations.

The Memory model's own answers are never shown to the user, so a hallucination can only send the search the wrong way, not reach the answer.

## Compared against

The best rows from projects 01 and 03.

## Metrics

Accuracy by question type, checkability (from project 03), model calls and seconds per question.

## Expectation (to be checked)

Close to MeMo's accuracy on `reverse` and `cross` questions, with RAG's citations and fewer rounds than the full 3-stage protocol.

## Status

Planned. Optional; depends on results from 01 and 03.
