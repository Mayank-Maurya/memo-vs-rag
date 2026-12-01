# MeMo vs RAG

Six small experiments that test one practical question:

> **If you already run RAG, should you also do MeMo, part of MeMo, or nothing?**

MeMo ("Memory as a Model", [arXiv 2605.15156](https://arxiv.org/abs/2605.15156), NUS / MIT / A*STAR, May 2026) stores a corpus inside a small fine-tuned model instead of a vector index. The paper reports wins over strong RAG systems. This repo checks where those wins come from and what they cost, on a corpus small enough to run on a laptop.

Every number in the "What the paper shows" section comes from the paper. Nothing in this repo has been run yet; each project folder gets its own results as it is built.

---

## 1. What MeMo is

### The one-line version

**RAG looks things up when a question arrives. MeMo does the lookup work ahead of time:** it turns your documents into hundreds of thousands of question-and-answer pairs, fine-tunes a small model on them, and at question time a large LLM interviews that small model.

### Three models, three jobs

| Role | What it does | In the paper |
|---|---|---|
| **Generator** | Reads the corpus and writes the training Q&A pairs | Qwen2.5-32B-Instruct |
| **Memory model** | Small model fine-tuned on those pairs; answers short questions from its weights, never sees the documents at question time | Qwen2.5-14B-Instruct (1.5B also tested) |
| **Executive** | The big LLM the user talks to; never fine-tuned, can be a closed API | Qwen2.5-32B-Instruct or Gemini-3-Flash |

### Build time: the 5-step "reflection" pipeline

Run once per corpus. The paper calls the generated Q&A pairs **reflections**.

0. **Chunking.** Short documents are one chunk. Long documents use a sliding window of 6,400 words with 640 words of overlap.
1. **Fact extraction.** Two passes per chunk: *direct* (facts stated in the text) and *indirect* (facts that can be inferred).
2. **Consolidation.** Pairs about the same entity, time period or relationship are merged into questions that need several facts.
3. **Verify and rewrite.** Each pair must make sense on its own ("What did *they* propose?" fails). Failing pairs are rewritten using the source chunk, or dropped.
4. **Entity surfacing (reverse questions).** For each named entity, write questions that *describe* it and make its *name* the answer. This targets the "reversal curse": a model trained on "A is B's father" often can't answer "Who is B's father?"
5. **Cross-document synthesis.** Within a group of related documents, write:
   - *converging clues*: several documents together identify one entity;
   - *parallel properties*: different entities share an attribute, so they can be compared.

No document IDs go into the pairs, so the Memory model can't shortcut by memorising sources.

**Scale:** 0.66M to 1.64M Q&A pairs per corpus.

### Training

- Full supervised fine-tuning: question in, answer out. Loss is on answer tokens only, and no source text is ever in the input.
- Settings: fused AdamW, LR 2e-5 (constant after 5% warmup), weight decay 0.01, grad clip 1.0, max sequence 8,096, BF16, 3 epochs. Accuracy usually peaks at epoch 2.
- LoRA was clearly worse than full fine-tuning (see the table below).

### Question time: the 3-stage protocol

| Stage | What the Executive does | Budget (rounds) | Temperature (Executive / Memory) |
|---|---|---|---|
| 1. Grounding | Splits the question into small sub-questions, each probing one clue; the Memory model answers each independently | 1 | 0.4 / 0.1 |
| 2. Entity identification | Narrows down which person / thing / place the question is about, with follow-ups | 7 | 0.4 / 0.1 |
| 3. Answer seeking | Asks targeted follow-ups about that entity | 8 | 1.0 / 0.3 |
| Final synthesis | Writes the answer from everything gathered | 1 | 0.3 / – |

Helper rules: a per-candidate tally of "the Memory model couldn't confirm this"; a fallback to the top-ranked candidate if Stage 2 doesn't settle; and Stage 3 may switch entity if the evidence points elsewhere.

### Updating: model merging

To add a new corpus without retraining on everything, train a separate Memory model on the new corpus (same base model), then merge the weight changes. TIES merging at density 0.3 worked best.

---

## 2. How MeMo differs from RAG

| | Simple RAG | Advanced RAG (GraphRAG, HippoRAG2, agentic multi-hop) | MeMo |
|---|---|---|---|
| Where knowledge lives | Text chunks + vector index | Chunks + an LLM-built graph or summaries | Weights of a small fine-tuned model |
| Work at build time | Chunk and embed (cheap) | LLM extracts entities and relations | LLM writes ~1M Q&A pairs, then full fine-tuning: **390–420 H200 GPU-hours per corpus** in the paper |
| Questions spanning documents | Works only if retrieval returns every piece | Links stored as graph edges | Links pre-written as Q&A pairs, then trained in |
| What the answering LLM reads | Raw chunks (thousands of tokens) | Raw chunks or graph paths | Short answers from the Memory model |
| Cost per question | 1 search + 1 LLM call | A few | Up to ~17 sequential calls |
| Adding a document | Insert a row | Insert + update graph | Regenerate Q&A and retrain, or merge (loses accuracy) |
| Deleting a document | Delete a row | Delete + prune | No practical way |
| Citations | Yes | Yes | No (by design) |
| Irrelevant documents in the corpus | Accuracy drops | Accuracy drops | Barely affected (tested up to 1× noise) |
| Ceiling | Context window | Context window | Size of the Memory model |

Analogy: RAG reads the raw tables at query time. MeMo pre-computes every join into a materialized view and stores that view, lossily, in a model. Reads get cheaper and stop tripping over junk rows; writes get very expensive, and you lose the pointer back to the source row.

What is genuinely new: MeMo's build step resembles GraphRAG-style LLM extraction, and its query step resembles agentic multi-hop retrieval. The new part is **storing the extracted knowledge in weights instead of an index**, behind a plain text interface, so any LLM (even a closed API) can use it.

---

## 3. What the paper shows

### Setup

| Benchmark | What it tests | Questions | Corpus |
|---|---|---|---|
| BrowseComp-Plus | Deep research, multi-hop across documents | 300 | 3,541 docs (1,775 evidence + 1,766 distractors) |
| NarrativeQA | Understanding whole books and scripts | 293 | 10 long documents (median ~66k tokens) |
| MuSiQue | 2–4 hop reasoning over Wikipedia paragraphs | 1,000 | 5,296 docs (2,648 evidence + 2,648 distractors) |

Grading: binary accuracy judged by Gemini-2.5-Flash-Lite (via DeepEval). Qwen runs are mean ± std over 3 runs; Gemini runs are single runs.

Baselines: BM25 (keyword), NV-Embed-V2 (dense vectors), HippoRAG2 (graph RAG, state of the art), Cartridges (a trained KV-cache; needs white-box access, so no Gemini number). **Perfect Retrieval** = the right documents pasted into the prompt (upper bound).

### Main result (accuracy %, Executive = Qwen2.5-32B / Gemini-3-Flash)

| Method | BrowseComp-Plus | NarrativeQA | MuSiQue |
|---|---|---|---|
| No context (model alone) | 0.00 / 1.33 | 5.35 / 26.62 | 17.03 / 41.80 |
| BM25 | 1.11 / 27.00 | 10.24 / 14.33 | 20.00 / 23.20 |
| NV-Embed-V2 | 50.67 / 57.00 | 20.59 / 26.62 | 37.47 / 46.60 |
| HippoRAG2 | **56.11** / 66.33 | 21.39 / 23.21 | 42.17 / 57.00 |
| Cartridges | 0.00 / – | 3.75 / – | 8.57 / – |
| **MeMo** (14B Memory model) | 54.22 / **66.67** | **26.85 / 53.58** | **48.30 / 60.20** |
| Perfect Retrieval (ceiling) | 79.67 / 88.33 | 51.42 / 60.41 | 62.83 / 73.00 |

What this shows:
- MeMo wins 5 of 6 columns. The only loss is BrowseComp-Plus with Qwen, where HippoRAG2 leads by ~2 points.
- The largest win is NarrativeQA with Gemini: 53.6 vs 26.6 for the best baseline. Whole-book questions are where chunk retrieval struggles most.
- **A stronger Executive helps a lot without retraining anything:** swapping Qwen for Gemini adds 12.5, 26.7 and 11.9 points with the same Memory model.
- MeMo is still 15–25 points (Qwen) below Perfect Retrieval. Getting the right documents into the prompt remains the higher bar.

### Robustness to irrelevant documents (Qwen Executive)

Distractors added as a multiple N of the number of evidence documents.

| Method | Dataset | 0×N | 1×N | 2×N |
|---|---|---|---|---|
| NV-Embed-V2 | BrowseComp-Plus | 56.89 | 50.67 (−6.2) | 49.44 (−7.5) |
| NV-Embed-V2 | MuSiQue | 42.30 | 37.47 (−4.8) | 33.03 (−9.3) |
| HippoRAG2 | BrowseComp-Plus | 62.33 | 56.11 (−6.2) | 50.78 (−11.6) |
| HippoRAG2 | MuSiQue | 47.33 | 42.17 (−5.2) | 41.70 (−5.6) |
| **MeMo** | BrowseComp-Plus | 53.67 | 54.22 (+0.6) | not tested |
| **MeMo** | MuSiQue | 50.07 | 48.30 (−1.8) | not tested |

MeMo barely moves; RAG loses 5–12 points. Note that **with no distractors, both RAG systems beat MeMo on BrowseComp-Plus** (56.9 and 62.3 vs 53.7). MeMo's lead there comes from RAG's sensitivity to noise.

### Which build step matters (leave-one-out, 1.5B Memory model, Qwen Executive)

| Step removed | NarrativeQA | MuSiQue |
|---|---|---|
| None (all steps) | 24.00 | 42.90 |
| 1a direct extraction | 20.48 | 30.00 |
| 1b indirect extraction | 22.98 | 37.33 |
| 2 consolidation | 24.69 | 37.10 |
| 3 verify and rewrite | **28.90** (better) | 41.70 |
| 4 entity surfacing | 23.21 | 39.10 |
| **5 cross-document synthesis** | **6.37** | **24.17** |

Step 5 does most of the work: without it accuracy collapses, and it also produces most of the training pairs. Step 3 *hurt* on long narrative text, because rewriting corrupted pairs whose pronouns legitimately span many paragraphs.

### Does the questioning protocol matter? (14B Memory model, Qwen Executive)

| How the Executive asks | BrowseComp-Plus | NarrativeQA | MuSiQue |
|---|---|---|---|
| Single round | 32.56 | 24.80 | 37.57 |
| Free-form, 15 rounds | 47.33 | 26.73 | 40.13 |
| Free-form, 50 rounds | 48.67 | 27.19 | 40.57 |
| **3-stage, 7 + 8 rounds** | **54.22** | 26.39 | **48.30** |
| 3-stage, 7 + 15 rounds | 51.44 | **27.76** | 47.57 |

The structure matters, and so does the number of rounds: **asked only once, MeMo scores below HippoRAG2** on BrowseComp-Plus (32.6 vs 56.1) and MuSiQue (37.6 vs 42.2).

### Memory model size and family

| Memory model | BrowseComp-Plus | NarrativeQA | MuSiQue |
|---|---|---|---|
| Qwen2.5-1.5B | 44.11 / 61.00 | 24.00 / 47.44 | 42.90 / 59.70 |
| Gemma3-1B | 41.67 / 59.00 | 22.30 / 48.81 | 41.17 / 56.20 |
| LFM2.5-1.2B (hybrid conv + attention) | 37.33 / 59.67 | 21.96 / 46.42 | 45.23 / 58.30 |
| Qwen2.5-14B | 54.22 / 66.67 | 26.85 / 53.58 | 48.30 / 60.20 |

Bigger helps, and the model family matters little at the ~1–2B scale. With Gemini as Executive, a 1.5B Memory model already beats every RAG baseline on NarrativeQA and MuSiQue.

### Full fine-tuning vs LoRA (14B, Qwen Executive)

| | BrowseComp-Plus | NarrativeQA | MuSiQue |
|---|---|---|---|
| LoRA (rank 16) | 48.78 | 23.78 | 43.94 |
| Full fine-tuning | 54.22 | 26.85 | 50.07 |

At 1B scale the gap is much larger (e.g. LFM2.5 with LoRA: 0.78 on BrowseComp-Plus).

### Adding a second corpus: merging vs retraining (NarrativeQA, 14B)

| Method | Compute (as reported) | Qwen | Gemini |
|---|---|---|---|
| Retrain on everything | ~72 GPU-h | 26.85 | 53.58 |
| Merge (TIES, density 0.3) | ~48 GPU-h | 15.81 (−11.0) | 34.47 (−19.1) |

Merging saves 33% compute at 2 corpora (the paper projects 5.5× at 10) but loses 11–19 points. Across 14 merge settings, accuracy ranged from 7.85 to 15.81 with Qwen.

### Cost

| | BrowseComp-Plus | NarrativeQA | MuSiQue |
|---|---|---|---|
| Q&A pairs generated | 1,639,995 | 1,276,676 | 664,762 |
| Q&A generation (H200 GPU-hours) | ~240 | ~200 | ~150 |
| Training 14B, one run (H200 GPU-hours) | ~180 | ~150 | ~90 |

Step 5 cost grows with the square of the document-group size, which is why the authors capped distractors at 1×N.

---

## 4. What the paper does *not* show

These are our reading of the paper, and they are what the projects below test.

1. **The comparison changes three things at once.** MeMo gets (a) pre-written Q&A, (b) a ~16-round questioning protocol and (c) storage in weights. RAG baselines get one retrieval pass. Nobody tested **the same Q&A pairs in a vector index with the same protocol**, so we can't tell how much of the gain is from the weights.
2. **Checkpoints were chosen on the test set** ("best training epoch"), which flatters MeMo slightly.
3. **Some baselines look broken.** BM25 at 1.1% and Cartridges at 0.0% on BrowseComp-Plus; HippoRAG2 + Gemini on NarrativeQA (23.21) is below Gemini with no documents at all (26.62), and NV-Embed-V2 + Gemini exactly ties it. The biggest headline win is measured against these.
4. **"The merged model still beats every retrieval baseline"** holds only with Gemini. With Qwen, merged MeMo (15.81) is below HippoRAG2 (21.39).
5. **No citations, no deletion, no abstention test.** The authors note in their impact statement that provenance becomes harder to trace. Unanswerable questions were not tested.
6. **Small corpora.** At most 5,296 documents (or 10 books). The authors expect large corpora to exceed what a fixed-size model can hold, but didn't find the limit.
7. **Prompts are not in the paper text** (they are said to be in the supplementary material).

---

## 5. The experiments

All projects share one corpus and one question set (see [`shared/`](shared/)), so results can be compared across folders.

| # | Folder | Question | Decision it informs | Status |
|---|---|---|---|---|
| 1 | [`01-where-the-gain-comes-from`](01-where-the-gain-comes-from/) | Is the gain from weights, from the pre-written Q&A, or from the questioning protocol? | Does anyone need to train a model? | planned |
| 2 | [`02-index-enrichment`](02-index-enrichment/) | Is MeMo's Q&A generation better per dollar than doc2query or contextual retrieval for enriching a RAG index? | Which piece of MeMo to borrow | planned |
| 3 | [`03-trust`](03-trust/) | What happens when the answer isn't in the documents? | Is it usable where answers must be checkable? | planned |
| 4 | [`04-living-corpus`](04-living-corpus/) | What happens when documents are edited or deleted? | Is it usable for changing or personal data? | planned |
| 5 | [`05-scale-and-cost`](05-scale-and-cost/) | When does the small model run out of room, and when does the build cost pay back? | Does it make sense at your size and speed? | planned |
| 6 | [`06-hybrid`](06-hybrid/) | Can the trained model plan the search while RAG supplies cited evidence? | Is there a best-of-both version? | planned |

Suggested order: 1 → 2 → 3 → 4 → 5 → 6.

### Working answer (to be confirmed or overturned by the experiments)

For most RAG users: **don't train a Memory model.** First close the gap to Perfect Retrieval (hybrid BM25 + vector search, a reranker, multi-round retrieval). Then borrow MeMo's offline Q&A generation, especially reverse and cross-document questions, and **store the results in the index**, which keeps citations, updates and deletion. Train weights only for a corpus that is stable, not personal, doesn't need citations, needs mostly cross-document answers, and gets enough queries to pay back the build cost.

---

## Stack (planned)

- Python with [`uv`](https://github.com/astral-sh/uv)
- [`chromadb`](https://www.trychroma.com/) for the vector index
- [OpenRouter](https://openrouter.ai) through the [`openai`](https://github.com/openai/openai-python) client for Generator, Executive and judge (one key for Claude and open models)
- [`mlx-lm`](https://github.com/ml-explore/mlx-lm) to fully fine-tune a small Memory model on Apple Silicon (Qwen2.5-0.5B fits in 16 GB; the paper's smallest was 1.5B)

## Citation

Quek, Lee, Leong, Verma, Prakash, Chen, Low, Rus, Solar-Lezama. *MeMo: Memory as a Model.* arXiv:2605.15156 (v2, 20 May 2026). Paper licensed CC BY 4.0. Tables above are reproduced from the paper for reference; any error in transcription is ours.
