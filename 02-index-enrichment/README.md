# 02 · Which index enrichment is worth paying for?

## Question

MeMo's Q&A generation is a heavier version of older ideas for improving a RAG index. Is it worth its extra cost?

## Methods compared (all stored in the same Chroma index, asked the same way)

| Method | What gets indexed |
|---|---|
| Raw chunks | The chunks as written |
| doc2query (Nogueira et al., 2019) | Each chunk plus questions it could answer |
| Contextual retrieval (Anthropic, 2024) | Each chunk with a short LLM-written note placing it in its document |
| MeMo full pipeline | All Q&A pairs from steps 1–5 |
| MeMo steps 4 + 5 only | Only reverse questions and cross-document questions |

Check both prior-art methods against their original write-ups before implementing.

## Metrics

- Accuracy by question type.
- **Build cost in $ and LLM tokens per document.**
- Accuracy gained per $ of build cost, relative to raw chunks.
- Index size (rows).

## Expectation (to be checked)

Steps 4 + 5 alone capture most of MeMo's gain on `reverse` and `cross` questions at a fraction of the cost; the full pipeline adds little on `fact` questions.

## Status

Planned. Reuses the corpus, questions and Q&A pairs from project 01.
