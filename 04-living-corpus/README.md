# 04 · What happens when documents change?

## Question

Real corpora change: facts get corrected, documents get deleted (privacy requests under DPDP or GDPR). How does each system cope?

## Experiment

1. **Edit:** change 10% of the facts in the corpus. Update each system the cheapest way it allows:
   - RAG: re-embed the changed chunks.
   - Q&A-in-index: regenerate Q&A pairs for changed documents and replace their rows.
   - Memory model: (a) retrain on everything, (b) train on the changed documents only and merge (TIES, density 0.3, as in the paper).
2. **Delete:** remove one document and ask every question about it.

## Metrics

- Accuracy on changed facts after the update.
- **Stale answers**: the old value still returned.
- **Leakage after deletion**: facts from the deleted document still returned.
- Time and $ to apply the update.

## Expectation (to be checked)

Both index-based systems update cleanly and forget deleted documents. The Memory model keeps returning old and deleted facts unless fully retrained, and merging costs accuracy (the paper lost 11–19 points).

## Status

Planned.
