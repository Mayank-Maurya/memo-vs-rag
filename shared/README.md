# Shared corpus, questions and grader

Every project uses the same inputs so results line up across folders.

## Corpus (`corpus/`)

- 12–15 documents about a **fictional** company: meeting notes, people bios, project specs, incident reports.
- Fictional on purpose: if a model already knows the facts, the "no documents" baseline scores well and every comparison becomes noise.
- Cross-linked on purpose: one person appears in 3 documents; a project's budget and its owner sit in different files.

## Questions (`questions.jsonl`)

About 40 hand-written questions, **written before any Q&A pairs are generated**, one JSON object per line:

```json
{"id": "q01", "type": "fact", "split": "dev", "question": "...", "answer": "...", "source_docs": ["doc03.md"]}
```

- `type`: `fact` (one document), `reverse` (describe it, ask its name), `cross` (needs 2+ documents), `unanswerable` (used by project 3).
- `split`: `dev` (~10, for tuning prompts and choosing epochs) or `test` (~30, only for final scores).

Rule: the Generator never sees `questions.jsonl`. After generating Q&A pairs, report how many test questions have a near-duplicate among them.

## Grader

One LLM judge, same prompt for every project: given question, reference answer and system answer, output `correct` / `incorrect`. Spot-check 20 judgments by hand and report the agreement rate.

## Reference rows

Every results table includes:
- **No context**: the Executive answers alone (floor; should be near 0).
- **Gold docs**: the right documents pasted into the prompt (ceiling).

## Status

- [x] Corpus: 15 documents about Kestrel Finance, a fictional lender, and its legal operations.
- [x] Questions: 40 total. Dev: 3 fact, 2 reverse, 3 cross, 2 unanswerable. Test: 11 fact, 6 reverse, 9 cross, 4 unanswerable. Project 3 will add more unanswerable questions.
- [x] Grader: `judge.py`. Not yet checked by hand against 20 answers.
- [x] No-context and gold-docs rows: `uv run python -m shared.baselines test` (needs `OPENROUTER_API_KEY`). Not run yet.
