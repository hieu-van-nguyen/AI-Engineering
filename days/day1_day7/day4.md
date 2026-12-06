# Day 4: NumPy

[Roadmap](../../README.md) · Previous: [Day 3](day3.md) · Next: [Day 5](day5.md)

**Focus:** NumPy
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook reimplementing dot product, norm, cosine similarity without loops

## Goal

Think in vectors. Embeddings, attention, and similarity search are all NumPy-style math underneath.

## Checklist

### 1. Setup (~5 min)

- [ ] `uv add numpy matplotlib` (if not already installed).
- [ ] Create `m1-foundations/day4_numpy.ipynb`.

### 2. Arrays and indexing (~25 min)

- [ ] Create arrays with `np.array`, `np.zeros`, `np.ones`, `np.arange`, `np.linspace`, `np.random.default_rng(42).normal(...)`.
- [ ] Inspect `shape`, `dtype`, `ndim`; practice `reshape`, `T`, slicing, boolean masks, fancy indexing.
- [ ] Exercise: from a (6, 4) random array, pull out the 2nd column, the last two rows, and all values > 0.

### 3. Broadcasting and vectorization (~25 min)

- [ ] Write down the broadcasting rule in your own words (compare shapes right to left; dims must match or be 1).
- [ ] Subtract the column means from a (100, 5) matrix without a loop.
- [ ] Time a Python loop vs a vectorized sum over 1M elements with `%timeit`; record the speedup.
- [ ] Predict (before running) the result shape of `(5,1) + (1,4)`, `(3,) + (3,1)`; then verify.

### 4. Linear algebra (~20 min)

- [ ] Matrix multiply with `@`; verify `(A @ B).shape` for a few shape combos.
- [ ] Use `np.linalg.norm`, `np.linalg.inv` (and note why you'd avoid explicit inverses), `np.linalg.eig` on a small matrix.
- [ ] Solve `Ax = b` with `np.linalg.solve` and verify with `np.allclose(A @ x, b)`.

### 5. Main deliverable: similarity from scratch (~30 min)

- [ ] Implement WITHOUT Python loops (use only basic NumPy ops such as `*`, `sum`, `sqrt`):
  - [ ] `dot(a, b)`
  - [ ] `norm(a)` (L2)
  - [ ] `cosine_similarity(a, b)`
- [ ] Compare each against `np.dot`, `np.linalg.norm`, and a reference computed by hand; assert with `np.allclose`.
- [ ] Extend to batch: `cosine_similarity_matrix(A, B)` returning shape `(len(A), len(B))` via matrix multiplication of normalized rows.
- [ ] Sanity tests: identical vectors → 1.0, orthogonal → 0.0, opposite → -1.0.
- [ ] Bonus: for 1,000 random 384-dim vectors, find the top-5 nearest to a query vector.

### 6. Wrap-up (~10 min)

- [ ] Write 3 bullets in `notes/numpy.md`: what is broadcasting, why vectorize, what cosine similarity measures.
- [ ] Journal entry.

## Definition of Done

- [ ] Notebook runs top to bottom with all assertions passing.
- [ ] No `for` loops in the dot/norm/cosine implementations.
- [ ] You can explain why normalizing vectors turns cosine similarity into a dot product.

Next: [Day 5: Pandas](day5.md)
