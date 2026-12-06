# Day 62: Embedding models

[Roadmap](../../README.md) · Previous: [Day 61](day61.md) · Next: [Day 63](day63.md)

**Focus:** Embedding models
**Time box:** ~1.5–2 hrs
**Deliverable:** script embedding 100 docs with two models

## Goal

Compare embedding models and similarity metrics on the same data.

## Checklist

### Concepts (~25 min)

- [ ] In `notes/embedding-models.md`, explain dense embeddings, dimensions, normalization, cosine vs dot product vs Euclidean, and asymmetric query/document models.

### Embed 100 documents with two models (~50 min)

- [ ] Pick 100 short documents from your corpus.
- [ ] Embed with one API embedding model (via your company-approved gateway) and one open model through `sentence-transformers` (`uv add sentence-transformers`); check each model's license and size.
- [ ] Store vectors as NumPy arrays with metadata (model name, dimensions, date) in `m3-rag/embeddings/`.
- [ ] Record time, cost, and dimensionality per model.

### Compare (~30 min)

- [ ] Write 15 queries with the expected document; compute top-1 and top-5 hit rates for each model.
- [ ] Check that normalization makes dot product equal cosine; test it.
- [ ] Inspect 3 misses and guess why.

## Definition of Done

- [ ] Script embeds the same 100 docs with two models and saves results with metadata.
- [ ] Comparison table (hit@1, hit@5, dimensions, time, cost) is written.

## Gotchas

- Never mix vectors from different models in one index.
- Embedding model choice and prices change; record the date.

Next: [Day 63: Similarity search](day63.md)
