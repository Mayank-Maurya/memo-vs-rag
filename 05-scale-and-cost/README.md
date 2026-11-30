# 05 · How far does it scale, and when does it pay back?

## Questions

1. **Capacity:** at what corpus size does a small Memory model stop recalling facts?
2. **Break-even:** after how many queries does MeMo's build cost pay back, if ever?
3. **Latency:** how long does one answer take? (Matters for voice agents, where a turn has a few hundred milliseconds.)

## Experiment

- Grow the corpus 15 → 150 → 1,500 documents (generated with the same fictional world, plus a fixed probe set of facts).
- Train a Memory model at each size (0.5B; 1.5B with LoRA if memory allows) and measure fact recall on the probe set.
- Measure, per system: build cost, cost per question, p50 / p95 seconds per question.

## Outputs

- Recall vs corpus size, one line per model size.
- Break-even queries = (MeMo build cost − RAG build cost) ÷ (RAG cost per query − MeMo cost per query). If MeMo's per-query cost is higher, it never pays back.
- Latency table.

## Expectation (to be checked)

Recall falls well before 1,500 documents for a 0.5B model. MeMo's per-query cost is higher than single-shot RAG because of the ~16 sequential calls, so on cost alone it doesn't pay back. Latency rules it out for live voice turns.

## Status

Planned.
