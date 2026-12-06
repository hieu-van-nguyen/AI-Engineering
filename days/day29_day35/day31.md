# Day 31: Linear Algebra

[Roadmap](../../README.md) · Previous: [Day 30](day30.md) · Next: [Day 32](day32.md)

**Focus:** Linear algebra
**Time box:** ~1.5–2 hrs
**Deliverable:** notes + NumPy exercises

## Goal

Build working intuition for vectors, matrices, dot products, matrix multiplication, and eigenvectors, the language of embeddings, attention, and neural networks.

## Notes before you start

- Month 2 begins here: ML and deep learning fundamentals. Code goes in `m2-ml-dl/`, notes in `notes/`.
- Intuition first. You don't need to prove theorems; you need to predict shapes and explain what operations do.

## Checklist

### 1. Watch/read (~40 min)

- [ ] Watch the 3Blue1Brown *Essence of Linear Algebra* chapters on vectors, linear combinations and span, linear transformations and matrices, matrix multiplication, dot products, and eigenvectors (search for the current playlist).
- [ ] Take notes in `notes/linear-algebra.md`: one plain-English sentence per concept.

### 2. Concepts to explain (~20 min)

In your own words, with a small example each:

- [ ] A vector as a point, an arrow, and a list of numbers.
- [ ] Dot product: what it measures; why a positive/zero/negative sign matters.
- [ ] Matrix as a transformation; why matrix multiplication is composition.
- [ ] Why `(m×n) @ (n×p)` gives `(m×p)`, and what shape errors mean.
- [ ] Why batches of embeddings multiply by a weight matrix in a neural layer.
- [ ] Eigenvector and eigenvalue: what stays on its own line after the transformation.

### 3. NumPy exercises (~40 min)

Create `m2-ml-dl/day31_linear_algebra.ipynb` with assertions:

- [ ] Implement matrix–vector and matrix–matrix multiplication from loops, then compare to `@` with `np.allclose`.
- [ ] Rotate and scale 2-D points with a matrix and plot before/after.
- [ ] Show that applying two transformations equals multiplying their matrices (and that order matters).
- [ ] Compute eigenvalues and eigenvectors of a 2×2 matrix with `np.linalg.eig`; verify `A @ v == λ v`.
- [ ] Solve `Ax = b` with `np.linalg.solve`; show what happens with a singular matrix.
- [ ] Project one vector onto another using the dot product.
- [ ] Connect to Month 1: compute cosine similarity for a batch of embeddings as a normalized matrix product.

### 4. Wrap-up (~15 min)

- [ ] Write 5 flashcards (shape rules, dot product meaning, eigenvector definition, etc.) at the end of `notes/linear-algebra.md`.
- [ ] Journal entry, with the concept that was fuzziest.

## Definition of Done

- [ ] `notes/linear-algebra.md` covers the 6 concepts in your own words.
- [ ] Notebook runs top to bottom with all assertions passing.
- [ ] You can predict the result shape of a matrix product without running it.

## Gotchas

- `*` is element-wise; `@` is matrix multiplication.
- Floating point: compare with `np.allclose`, not `==`.

Next: [Day 32: Calculus & gradients](day32.md)
