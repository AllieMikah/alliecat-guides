---
title: "Local RAG Pipeline That Doesn't Lie: Chunking, Embedding, and Retrieval Settings That Work"
date: "2026-12-16"
lane: "06"
slug: "local-rag-chunking-recipes"
author: "AllieCat Productions"
description: "Copy-paste chunking sizes, hybrid BM25 + vector retrieval configs, and a 50-question eval checklist for a local-first RAG stack with zero cloud calls."
tags: ["local-rag", "embeddings", "chunking", "bm25", "vector-search"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# Local RAG Pipeline That Doesn't Lie: Chunking, Embedding, and Retrieval Settings That Work

Most RAG posts throw benchmark percentages at you with no source attached. This one ties every number to a document you can open, so you can re-check it yourself in ten seconds. Everything below runs locally: SQLite, one embedding model, and a vector store. No cloud calls required.

Sources (all accessed 2026-12-16):

- SQLite FTS5 and the `bm25()` ranking function: https://www.sqlite.org/fts5.html (section 5.1, "The bm25() function")
- `nomic-embed-text-v1.5` config: https://huggingface.co/nomic-ai/nomic-embed-text-v1.5/resolve/main/config.json
- `nomic-embed-text-v1.5` model card README (Matryoshka Representation Learning): https://huggingface.co/nomic-ai/nomic-embed-text-v1.5 (section "Resizable Production Embeddings with Matryoshka Representation Learning")
- `embeddinggemma-300m` model record: https://huggingface.co/api/models/google/embeddinggemma-300m and paper "EmbeddingGemma: Powerful and Lightweight Text Representations", arXiv:2509.20354
- Chroma embedding functions source tree: https://github.com/chroma-core/chroma (`chromadb/utils/embedding_functions/`)
- Chroma embeddings docs (default embedding function): https://docs.trychroma.com/docs/embeddings
- Qdrant hybrid search example: https://github.com/qdrant/qdrant (`lib/edge/python/examples/hybrid_search_dbsf.py`)

## Quick Copy-Paste Summary / Deliverable

**Chunking recipe (prose-heavy docs):**

```python
TARGET_CHUNK_TOKENS = 400      # 256-512 is the working band
OVERLAP_TOKENS      = 64       # ~15% of target
# 1) Split on markdown headings first, then sentences.
# 2) Never cut mid-sentence; carry the tail into the next chunk.
# 3) Store (doc_id, chunk_id, heading_path, text) so retrieval
#    can show WHERE an answer came from.
```

**Embedding model shortlist (documented specs):**

| Model | Dims | Context | Note |
|---|---|---|---|
| `all-MiniLM-L6-v2` | 384 | short | Chroma's default embedding function per docs.trychroma.com/docs/embeddings; ships as ONNX (`onnx_mini_lm_l6_v2.py`) |
| `nomic-ai/nomic-embed-text-v1.5` | 768 | `n_positions=8192` in config.json; base `max_position_embeddings=2048` | Matryoshka-friendly per model card README (MRL: trade embedding size for a negligible performance reduction); test long chunks at both sizes |
| `google/embeddinggemma-300m` | see config after login | per paper, long-context | Gated: HF login + Google license agreement required before download |

**Hybrid retrieval, local-first (SQLite FTS5 + vectors, fused with RRF):**

```sql
CREATE VIRTUAL TABLE chunks_fts USING fts5(
  chunk_id UNINDEXED,
  doc_id UNINDEXED,
  text,
  tokenize = 'porter unicode61'
);

-- BM25 leg (per-column weights: text column weighted highest):
SELECT chunk_id FROM chunks_fts
WHERE chunks_fts MATCH ?
ORDER BY bm25(chunks_fts, 0.0, 0.0, 1.0)
LIMIT 20;
```

```python
# Reciprocal Rank Fusion across the two legs (k=60 is the standard constant):
def rrf(rankings, k=60):
    scores = {}
    for ranks in rankings:          # one list per retriever
        for rank, chunk_id in enumerate(ranks, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)
```

**Qdrant Edge Python example shape for the same idea (dense + sparse in one collection):**

```python
config = EdgeConfig(
    vectors={"dense": EdgeVectorParams(size=768, distance=Distance.Cosine)},
    sparse_vectors={"sparse": EdgeSparseVectorParams(modifier=Modifier.Idf)},
)
bm25 = Bm25(Bm25Config(language="english"))
# then Prefetch each leg and fuse with Fusion at query time
# (source: qdrant/qdrant, lib/edge/python/examples/hybrid_search_dbsf.py)
```

These names come from the `qdrant_edge` example module -- the example imports `EdgeConfig`, `EdgeShard`, `EdgeVectorParams`, `EdgeSparseVectorParams`, `Bm25`, `Fusion`, `Modifier`, and `Prefetch` from `qdrant_edge`. This is Qdrant's Edge/local example shape, not the standard `qdrant-client` API: pasting it into a `qdrant-client` project raises ImportError on `EdgeConfig` unless you vendor the example module.

## Exact Configuration / Step-by-Step Walkthrough

1. **Chunk the corpus.** Split markdown/code docs on headings, then sentences. Target 400 tokens per chunk with 64 tokens of overlap. Keep `heading_path` on every chunk -- it is what makes answers traceable later.
2. **Index both legs.** BM25 goes into SQLite FTS5 (one `fts5` virtual table, `porter unicode61` tokenizer). Vectors go into whatever local store you like; Chroma runs fully local and its default embedding function is `all-MiniLM-L6-v2` over ONNX, 384 dims (default documented at https://docs.trychroma.com/docs/embeddings).
3. **Pick the embedding model on your actual text.** For short chunks, MiniLM-L6-v2 (384 dims) is fast and small. For longer chunks, `nomic-embed-text-v1.5` reports 768 hidden dims in its `config.json`, with `n_positions=8192` while the base `max_position_embeddings` is 2048 -- so run your own long-chunk check before trusting the bigger number. `embeddinggemma-300m` is built on Gemma 3 text components (its HF record carries the `gemma3_text` tag) and has a dedicated paper (arXiv:2509.20354), but the HF repo is gated: you must accept Google's license while logged in before `config.json` or weights download.
4. **Fuse the legs.** Run BM25 top-20 and vector top-20, merge with RRF (k=60). BM25 catches exact terms and names; the vector leg catches paraphrase. Neither alone is enough on real docs.
5. **Generate with source citations.** Pass the fused top-k chunks plus their `doc_id`/`heading_path` to the generator, and require it to cite which chunk backed each claim. That is the whole point of "doesn't lie": every answer points at a retrievable source.
6. **Eval before you ship.** Run the 50-question harness below against the pipeline; fix chunking and fusion until recall stops improving, not until it feels good.

## Common Failure Modes & Practical Fixes

- **Chunks too large.** Context gets diluted and answers drift. Fix: drop target chunk size toward 256 tokens and re-run the eval.
- **BM25 misses synonyms.** Exact-term search fails on paraphrased questions. Fix: keep the vector leg; do not run keyword-only retrieval.
- **Dims mismatch after swapping models.** Old vectors are 384-dim, new model emits 768. Fix: re-embed the entire corpus in one pass; never mix dims in one collection.
- **Assuming context length blindly.** `nomic-embed-text-v1.5` config carries both `n_positions=8192` and `max_position_embeddings=2048`. Fix: benchmark chunk lengths at both settings on your own docs before committing.
- **Gated-model surprise.** `embeddinggemma-300m` returns an "access restricted" error until you log in and accept the license. Fix: do the HF gate step in your setup script, not at 2 a.m. during a demo.
- **No source traceability.** Answers arrive without pointing at chunks. Fix: store `doc_id` and `heading_path` per chunk and force citations in the prompt.

## The 50-Question Eval Harness Checklist

Build the harness in this order; each question carries a gold `chunk_id` so scoring is mechanical.

1. Write 50 questions across these ten categories, five each:
   - **Lookup:** "What is the default value of X?"
   - **Paraphrase:** same question, different words.
   - **Multi-hop:** "What does the doc say about X that depends on Y?"
   - **Table/structure:** questions about lists, tables, config blocks.
   - **Negative:** questions whose answer is genuinely absent from the corpus.
   - **Exact-term:** rare identifiers, error codes, version numbers.
   - **Cross-document:** needs two docs fused.
   - **Long-chunk:** answer sits deep in a long section.
   - **Typo-tolerant:** question with a misspelled key term.
   - **Citation:** "Which section says X?" -- tests traceability, not just recall.
2. Gold-label the correct `chunk_id` for each of the 50.
3. Score retrieval: recall@5 and recall@10 per category.
4. Score fusion: run BM25-only, vector-only, and RRF; record the delta.
5. Record chunk size (256/400/512) as the variable under test.
6. Re-run after every chunking or fusion change; keep the log.
7. Stop tuning when recall@10 stops improving across two consecutive runs.
8. Check the negative-answer questions: the pipeline should say "not in corpus", not hallucinate.
9. Check citation correctness on the citation category by hand.
10. Freeze the winning config and timestamp it; any model swap restarts the harness.

*Published by AllieCat Productions (online digital publishing & tools).*
