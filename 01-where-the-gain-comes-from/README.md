# 01 · Where does MeMo's gain come from?

## Question

MeMo changes three things at once compared with plain RAG: pre-written Q&A pairs, a multi-round questioning protocol, and storage in model weights. Which one produces the gain?

## Why it matters

The paper never stored its Q&A pairs in a normal vector index. If that alone matches MeMo, nobody needs to train a model.

## Experiment: 3 stores × 2 ways of asking

| Store | Asked once | 3-stage protocol (1 + 7 + 8 rounds) |
|---|---|---|
| A. Raw chunks in Chroma | Simple RAG | Agentic RAG |
| B. MeMo Q&A pairs, as text, in Chroma (each linked to its source doc) | Missing baseline | Same, with protocol |
| C. MeMo Q&A pairs trained into Qwen2.5-0.5B (full fine-tune, mlx-lm) | MeMo, single round | MeMo as in the paper |

Plus the shared **no context** and **gold docs** rows.

## Metrics

- Accuracy on the test split, broken down by `fact` / `reverse` / `cross`.
- Model calls, seconds and $ per question.
- Whether the answer can cite a source (A and B can; C can't).

## Expectation (to be checked)

B closes most of the gap from A to C. The protocol adds a lot on `cross` questions for every store. C's extra edge, if any, is small and comes with no citations.

## Commits

1. Simple RAG (A, asked once)
2. Q&A generation, steps 1–5 → `reflections.jsonl` (commit a sample)
3. Q&A pairs in Chroma (B)
4. Train the Memory model (C); choose epochs on the dev split only
5. 3-stage protocol over A, B and C
6. Results table + write-up

## Status

Planned.
