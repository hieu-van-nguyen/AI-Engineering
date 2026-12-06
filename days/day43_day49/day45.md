# Day 45: Embeddings

[Roadmap](../../README.md) · Previous: [Day 44](day44.md) · Next: [Day 46](day46.md)

**Focus:** Embeddings
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook plotting embeddings of a small vocabulary

## Goal

Understand embeddings as learned vectors and see that distances between them carry meaning.

## Checklist

### Concepts (~30 min)

- [ ] Read or watch an intro to word2vec (skip-gram idea) and the distinction between one-hot vectors and dense embeddings; notes in `notes/embeddings.md`.
- [ ] Explain in your own words: what an `nn.Embedding` layer is (a lookup table, trained by gradient descent), what similarity means, and why dimension and training data matter.

### Train a tiny embedding (~45 min)

- [ ] In `m2-ml-dl/day45_embeddings.ipynb`, build a small corpus (a few hundred sentences from a public-domain text or generated synthetic sentences with clear groups: animals, foods, vehicles).
- [ ] Build a vocabulary and (center, context) pairs; train a small skip-gram or CBOW model with `nn.Embedding` and negative sampling or full softmax.
- [ ] Check nearest neighbors by cosine similarity (reuse Day 4 code) for 5 words and record the results.

### Visualize (~25 min)

- [ ] Reduce to 2-D with PCA and then UMAP or t-SNE (`uv add scikit-learn umap-learn`); plot with labels and color by group.
- [ ] Compare against pretrained vectors or an API embedding for the same words; note differences.
- [ ] Try a vector arithmetic example (king − man + woman style) and say honestly whether it worked on your small data.

## Definition of Done

- [ ] Notebook trains an embedding and shows nearest neighbors and a labeled 2-D plot.
- [ ] `notes/embeddings.md` explains lookup tables, similarity, and why plots distort distances.

## Gotchas

- 2-D projections (especially t-SNE) distort distances; never judge quality from a plot alone.

Next: [Day 46: Language modeling](day46.md)
