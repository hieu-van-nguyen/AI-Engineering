# NumPy for AI Engineers

NumPy is the array library underneath almost all Python AI tooling: embeddings, similarity search, batching, metrics, preprocessing, and the tensors in PyTorch, JAX, and pandas all follow its model. For an AI engineer the goal is not to memorise the API but to hold a correct mental model of **shape, dtype, memory layout, and broadcasting**, because nearly every NumPy bug is a mistake in one of those four.

Audience: a senior software engineer who already programs well in another language.
Reading time: about 60 minutes. The exercises at the end take about 30 more.

Examples were run against NumPy 2.5 (this repo pins `numpy>=2.5.4`). Install with `uv add numpy`, run with `uv run python`.

## Time plan

| # | Section | Minutes |
| --- | --- | --- |
| 1 | Mental model and memory layout | 5 |
| 2 | Creating arrays | 3 |
| 3 | dtypes and type promotion | 4 |
| 4 | Indexing, views, and copies | 6 |
| 5 | Broadcasting | 5 |
| 6 | ufuncs and vectorization | 3 |
| 7 | Reductions | 3 |
| 8 | Shapes and joining | 3 |
| 9 | Linear algebra and `einsum` | 6 |
| 10 | Numerical stability | 3 |
| 11 | Random numbers | 2 |
| 12 | Sorting, top-k, counting | 3 |
| 13 | AI recipes | 7 |
| 14 | I/O and typing | 2 |
| 15 | Performance | 2 |
| 16 | NumPy 2 notes | 1 |
| 17 | Pitfalls | 2 |

Snippets assume this setup and reuse names defined earlier in the document (for example `rng`, `softmax`, `logsumexp`, `docs`, `emb`), so run them in order:

```python
import numpy as np

rng = np.random.default_rng(0)
print(np.__version__)
```

---

## 1. Mental model and memory layout

An `ndarray` is two things:

1. A **flat, contiguous block of memory** holding elements of one type.
2. **Metadata** describing how to interpret it: `shape`, `dtype`, and `strides`.

A Python `list` of floats is an array of pointers to separately allocated float objects. A NumPy array stores raw 8-byte (or 4-byte) numbers back to back. That is why NumPy is compact, cache-friendly, and can hand the buffer straight to C, BLAS, and GPUs.

```python
a = np.arange(12, dtype=np.int64).reshape(3, 4)

a.shape        # (3, 4)
a.ndim         # 2
a.size         # 12
a.dtype        # dtype('int64')
a.itemsize     # 8   bytes per element
a.nbytes       # 96  = size * itemsize
a.strides      # (32, 8)   bytes to step along each axis
```

**Strides** are the key idea. Moving one step along axis 0 skips 32 bytes (a whole row of 4 × 8 bytes); one step along axis 1 skips 8 bytes. Transposing does not move any data, it just swaps the strides:

```python
a.T.shape                       # (4, 3)
a.T.strides                     # (8, 32)
a.flags["C_CONTIGUOUS"]         # True   row-major: last axis is contiguous
a.T.flags["C_CONTIGUOUS"]       # False  same buffer, different walk order
np.shares_memory(a, a.T)        # True
```

Consequences you will meet in practice:

- **Many operations are free** (transpose, slicing, `reshape`, `ravel` on contiguous data) because they only change metadata. They return **views**.
- **Some operations must copy** (boolean and fancy indexing, `flatten`, `astype`, reshaping a non-contiguous array).
- Iterating along the last axis of a C-contiguous array is fastest. A transposed array may need `np.ascontiguousarray(x)` before heavy work.
- Memory is easy to estimate: `size * itemsize`. One million 768-dimensional float32 embeddings:

```python
n_docs, dim = 1_000_000, 768
gb = n_docs * dim * np.dtype(np.float32).itemsize / 1e9
print(f"{gb:.2f} GB")     # 3.07 GB
```

Row-major ("C order") is the default. Fortran order (`order="F"`) is column-major and appears when interfacing with LAPACK or Fortran libraries.

---

## 2. Creating arrays

```python
np.array([1, 2, 3])                     # from a list
np.array([[1, 2], [3, 4]])              # nested lists make 2-D
np.zeros((2, 3))                        # float64 zeros
np.ones((2, 3), dtype=np.float32)
np.full((2, 3), 7)                      # filled with a constant
np.eye(3)                               # identity matrix
np.diag([1, 2, 3])                      # diagonal matrix
np.empty((2, 3))                        # UNINITIALISED memory: contents are garbage

np.arange(5)                            # [0 1 2 3 4]
np.arange(2, 10, 3)                     # [2 5 8]
np.linspace(0, 1, 5)                    # [0.   0.25 0.5  0.75 1.  ] endpoints included
np.logspace(0, 3, 4)                    # [   1.   10.  100. 1000.]

x = np.arange(6)
np.zeros_like(x)                        # same shape and dtype as x
np.full_like(x, 9)
np.ones((2, 2)) * 5                     # arithmetic returns new arrays
```

Repetition and grids:

```python
np.tile([1, 2], 3)                      # [1 2 1 2 1 2]
np.repeat([1, 2], 3)                    # [1 1 1 2 2 2]
xs, ys = np.meshgrid(np.arange(3), np.arange(2), indexing="ij")
xs.shape                                # (3, 2)
np.triu(np.ones((3, 3), dtype=bool), k=1)   # strictly upper triangle: used for causal masks
```

Converting:

```python
lst = [1.0, 2.0, 3.0]
np.asarray(lst)                         # converts; returns the SAME object if it is already an ndarray
np.array(lst)                           # always copies
np.fromiter((i * i for i in range(5)), dtype=np.int64, count=5)   # [ 0  1  4  9 16]
a = np.arange(3)
a.tolist()                              # [0, 1, 2]  back to plain Python
```

Rules of thumb:

- Prefer `np.asarray(x)` in functions that accept "array-like" input: no copy when you already have an array.
- Use `np.empty` only when you will overwrite every element.
- Do **not** use `np.arange` with float steps when the exact length matters; floating error can add an extra element. Use `np.linspace` and give the count:

```python
len(np.arange(1, 1.3, 0.1))             # 4 (the last value is 1.3000000000000003, past the stop)
len(np.linspace(1, 1.3, 4))             # 4, endpoints exact
```

---

## 3. dtypes and type promotion

Every array has one dtype. Choosing it controls memory, speed, and accuracy.

```python
np.array([1, 2, 3]).dtype               # int64
np.array([1.0, 2, 3]).dtype             # float64   ints are upcast to float
np.array([True, False]).dtype           # bool
np.array([1, 2.5, "a"]).dtype           # <U32      everything becomes a string
np.array([1, 2], dtype=np.float32).dtype    # float32
```

Typical dtypes in AI work:

| dtype | Use |
| --- | --- |
| `float32` | embeddings, model weights, most ML data: half the memory of float64 |
| `float64` | NumPy default; use for statistics and accumulation where precision matters |
| `float16` | compact storage and some inference; low precision and range |
| `int8` / `uint8` | quantized weights, image pixels (0-255) |
| `int32` / `int64` | token ids and indices |
| `bool` | masks |

`bfloat16`, common on modern accelerators, is not in core NumPy. Use `ml_dtypes`, PyTorch, or JAX for it.

### Casting

```python
x = np.array([1.9, -1.9, 2.5])
x.astype(np.int64)                      # [ 1 -1  2]   truncates toward zero, not rounding
np.round(x)                             # [ 2. -2.  2.]   round-half-to-even: 2.5 -> 2.0
x.astype(np.float32).dtype              # float32
```

`astype` always copies by default. A numeric cast does not complain about lossy conversion: it silently truncates or wraps.

### Overflow is silent for integer arrays

```python
np.array([200], dtype=np.uint8) + 100   # [44]   wrapped around modulo 256
np.iinfo(np.int32).max                  # 2147483647
np.finfo(np.float32).eps                # 1.1920929e-07   smallest relative step near 1.0
np.finfo(np.float32).max                # 3.4028235e+38
```

Large sums of small integer types (for example summing `uint8` pixels) can overflow; pass `dtype=` to the reduction:

```python
pixels = np.full(1000, 255, dtype=np.uint8)
pixels.sum()                            # 255000   NumPy reductions on small ints use a wider accumulator
pixels.sum(dtype=np.float64)            # 255000.0
(pixels + pixels).max()                 # 254   elementwise addition wraps: 255 + 255 = 510 = 254 mod 256
```

### Promotion rules (NumPy 2, "NEP 50")

When dtypes mix, NumPy picks a common type. In NumPy 2, plain Python numbers are "weak": they adopt the array's dtype instead of upgrading it.

```python
f32 = np.arange(3, dtype=np.float32)
(f32 + 1.5).dtype                       # float32   Python float is weak
(f32 * np.float64(2)).dtype             # float64   a NumPy float64 is NOT weak
(f32 / 2).dtype                         # float32

i32 = np.arange(3, dtype=np.int32)
(i32 + 1).dtype                         # int32
(i32 + 1.5).dtype                       # float64   int + float -> default float
(i32 / 2).dtype                         # float64   true division always yields float
(i32 // 2).dtype                        # int32     floor division stays integer
```

Practical advice: keep embeddings in `float32` end to end. A single stray `float64` array (from `np.random.rand`, a pandas column, or a Python float list) silently doubles memory and slows matrix multiplication. Check with `x.dtype` when results are unexpectedly slow or large.

---

## 4. Indexing, views, and copies

### Basic indexing and slicing (returns views)

```python
a = np.arange(20).reshape(4, 5)
# [[ 0  1  2  3  4]
#  [ 5  6  7  8  9]
#  [10 11 12 13 14]
#  [15 16 17 18 19]]

a[1, 2]                 # 7
a[1]                    # [5 6 7 8 9]      row 1
a[:, 1]                 # [ 1  6 11 16]    column 1
a[1:3, ::2]             # [[ 5  7  9] [10 12 14]]
a[..., -1]              # [ 4  9 14 19]    Ellipsis: "all leading axes", last column
a[::-1, 0]              # [15 10  5  0]    reversed rows, first column
a[:, None, :].shape     # (4, 1, 5)        np.newaxis (None) inserts an axis
```

Slices are **views**: they share memory with the original.

```python
b = a[:, ::2]
b[0, 0] = 99
a[0, 0]                         # 99   the original changed
np.shares_memory(a, b)          # True
```

### Boolean (mask) indexing (returns a copy)

```python
a = np.arange(20).reshape(4, 5)
mask = a % 2 == 0
a[mask]                         # [ 0  2  4  6  8 10 12 14 16 18]   1-D result
a[(a > 5) & (a < 12)]           # [ 6  7  8  9 10 11]   combine with & | ~ and parentheses
a[a > 15] = -1                  # assignment through a mask writes into a
np.where(a > 10, a, 0)          # elementwise if/else; returns a new array
np.nonzero(a == -1)             # tuple of index arrays: rows then columns
```

Use `&`, `|`, `~` (not `and`, `or`, `not`) and wrap each comparison in parentheses, because `&` binds tighter than `>`.

### Fancy (integer-array) indexing (returns a copy)

```python
a = np.arange(20).reshape(4, 5)
a[[0, 2]]                       # rows 0 and 2
a[[0, 2], [1, 3]]               # [ 1 13]   pairs: (0,1) and (2,3), NOT a 2x2 block
a[np.ix_([0, 2], [1, 3])]       # [[ 1  3] [11 13]]   the 2x2 block of those rows and columns
```

Gather per-row values with `take_along_axis`, which is how you pick top-k scores for every query at once:

```python
scores = np.array([[0.1, 0.9, 0.3], [0.8, 0.2, 0.5]])
best = scores.argmax(axis=1)                         # [1 0]
scores[np.arange(len(scores)), best]                 # [0.9 0.8]   one value per row
order = np.argsort(-scores, axis=1)[:, :2]           # top-2 column indices per row
np.take_along_axis(scores, order, axis=1)            # [[0.9 0.3] [0.8 0.5]]
```

### Views vs copies

| Operation | Result |
| --- | --- |
| Basic slice `a[1:3]`, `a[:, ::2]` | view |
| `a.T`, `transpose`, `swapaxes` | view |
| `reshape`, `ravel` | view if memory layout allows, otherwise copy |
| `squeeze`, `expand_dims`, `a[:, None]` | view |
| Boolean mask `a[mask]`, fancy `a[[0, 2]]` | copy |
| `flatten()`, `copy()`, `astype()` | copy |

```python
x = np.arange(6)
v = x[2:4]
v[:] = 0
x                               # [0 1 0 0 4 5]   the slice wrote through to x

c = x[[0, 1]]
c[:] = 7
x                               # [0 1 0 0 4 5]   unchanged: fancy indexing copied
```

To make a safe independent array use `x[2:4].copy()`. Check sharing with `np.shares_memory(a, b)`.

### Chained indexing writes to a temporary

```python
x = np.arange(5)
x[x > 2][0] = 99                # x[x > 2] is a COPY; the assignment hits the copy
x                               # [0 1 2 3 4]   silently unchanged
x[np.flatnonzero(x > 2)[0]] = 99   # correct: one indexing step
x                               # [ 0  1  2 99  4]
```

### Repeated indices in in-place updates

```python
idx = np.array([1, 1, 2, 3, 3, 3])
counts = np.zeros(4, dtype=int)
counts[idx] += 1                # buffered: duplicates are collapsed
counts                          # [0 1 1 1]   not what you wanted

counts = np.zeros(4, dtype=int)
np.add.at(counts, idx, 1)       # unbuffered: every occurrence counts
counts                          # [0 2 1 3]
np.bincount(idx, minlength=4)   # [0 2 1 3]   faster for plain counting
```

---

## 5. Broadcasting

Broadcasting lets arrays of different shapes combine without copying data. This is the single most important NumPy idea after shape and dtype.

**Rule:** align the shapes from the **right**. Each pair of dimensions must be equal, or one of them must be 1 (or missing). Dimensions of size 1 are stretched virtually.

```text
(3, 4) + (4,)    -> (4,) becomes (1, 4) -> result (3, 4)    ok
(3, 1) + (1, 4)  ->                        result (3, 4)    ok (outer-sum pattern)
(3, 4) + (3,)    -> trailing dims 4 vs 3                    ERROR
(3, 4) + (3, 1)  ->                        result (3, 4)    ok
```

```python
X = np.arange(6).reshape(2, 3)            # [[0 1 2] [3 4 5]]
X + np.array([10, 20, 30])                # [[10 21 32] [13 24 35]]   row vector added to every row
X * np.array([[1], [100]])                # [[  0   1   2] [300 400 500]]   column scales each row

x = np.arange(3)                          # shape (3,)
y = np.arange(3)[:, None]                 # shape (3, 1)
x + y                                     # [[0 1 2] [1 2 3] [2 3 4]]   outer sum, shape (3, 3)
```

### Errors and accidental explosions

```python
try:
    np.ones(3) + np.ones(4)
except ValueError as e:
    print(type(e).__name__)               # ValueError: operands could not be broadcast together ...

a = np.array([1, 2, 3])                   # (3,)
b = np.array([[10], [20], [30]])          # (3, 1), looks innocent
(a + b).shape                             # (3, 3)   a silent outer product, not an elementwise sum
```

The second case is the classic bug: a `(n,)` array combined with an `(n, 1)` array gives `(n, n)` without any error. When a result has an unexpected shape, print the shapes of both operands first.

### Standardising columns and normalising rows

```python
X = rng.normal(loc=5.0, scale=2.0, size=(100, 3))
mu = X.mean(axis=0)                       # (3,)
sigma = X.std(axis=0)                     # (3,)
Z = (X - mu) / sigma                      # (100, 3) - (3,) broadcasts across rows
np.allclose(Z.mean(axis=0), 0)            # True
np.allclose(Z.std(axis=0), 1)             # True

rows = np.abs(X)
probs = rows / rows.sum(axis=1, keepdims=True)    # (100, 3) / (100, 1): each row sums to 1
np.allclose(probs.sum(axis=1), 1)         # True
```

`keepdims=True` keeps the reduced axis as size 1 so the result broadcasts back correctly. Forgetting it is the most common cause of `(n,)` vs `(n, 1)` surprises.

### Pairwise differences with a new axis

```python
A = rng.random((4, 2))                    # 4 points
B = rng.random((3, 2))                    # 3 points
diff = A[:, None, :] - B[None, :, :]      # (4,1,2) - (1,3,2) -> (4,3,2)
dist = np.linalg.norm(diff, axis=-1)      # (4, 3) Euclidean distances
dist.shape                                # (4, 3)
```

Broadcasting builds a temporary array of size `4 * 3 * 2`. For `n` and `m` in the thousands with `d` in the hundreds this is huge. Section 13 shows the memory-friendly matrix-multiply formulation.

`np.broadcast_to(x, shape)` gives a read-only view when you need the stretched array explicitly.

---

## 6. ufuncs and vectorization

A **ufunc** (universal function) applies an operation elementwise over whole arrays in compiled code, with broadcasting.

```python
x = np.array([-2.0, -0.5, 0.0, 0.5, 2.0])

np.abs(x)                       # [2.  0.5 0.  0.5 2. ]
np.exp(x)                       # e**x
np.log(np.abs(x) + 1)           # natural log
np.sqrt(np.abs(x))
np.clip(x, -1, 1)               # [-1.  -0.5  0.   0.5  1. ]
np.maximum(0, x)                # ReLU: [0.  0.  0.  0.5 2. ]
np.maximum(x, x[::-1])          # elementwise max of two arrays (NOT np.max)
np.isnan(x)                     # boolean mask
```

Arithmetic operators (`+ - * / ** %`, comparisons) are ufuncs too: `x * 2` is `np.multiply(x, 2)`.

### ufunc methods

```python
np.add.reduce(np.arange(5))             # 10          same as sum
np.add.accumulate(np.arange(5))         # [ 0  1  3  6 10]   same as cumsum
np.multiply.outer([1, 2, 3], [10, 20])  # [[10 20] [20 40] [30 60]]
```

### `out=` and `where=`

```python
x = rng.random(5)
y = np.empty_like(x)
np.multiply(x, 2, out=y)                # write into an existing array: no new allocation
np.sqrt(x, out=x)                       # in-place on x itself

z = np.array([4.0, -1.0, 9.0])
np.sqrt(np.abs(z), where=z > 0, out=np.zeros_like(z))   # only compute where True; others keep the out value
```

### Why vectorize

```python
import timeit

x = rng.random(1_000_000)
slow = timeit.timeit(lambda: sum(v * v for v in x.tolist()), number=3)
fast = timeit.timeit(lambda: np.dot(x, x), number=3)
print(f"loop is {slow / fast:.0f}x slower")      # usually 50x or more
```

The loop pays Python interpreter overhead and object boxing for every element; `np.dot` runs one tight loop in C or BLAS. Typical speedups are one to three orders of magnitude.

`np.vectorize(f)` is a convenience wrapper that still runs a Python loop. It does **not** speed anything up. If you need speed and cannot express the work with ufuncs, consider `numba`, `jax`, or restructuring the algorithm.

Rewrite loops as array expressions:

```python
x = rng.normal(size=1000)
out_loop = np.array([v if v > 0 else 0.0 for v in x])
out_vec = np.where(x > 0, x, 0.0)
np.array_equal(out_loop, out_vec)       # True
```

---

## 7. Reductions

Reductions collapse one or more axes: `sum`, `mean`, `std`, `var`, `min`, `max`, `argmin`, `argmax`, `prod`, `any`, `all`, `median`, `percentile`.

```python
X = np.array([[1, 2, 3],
              [4, 5, 6]])

X.sum()                         # 21         all elements
X.sum(axis=0)                   # [5 7 9]    collapse rows: one value per column
X.sum(axis=1)                   # [ 6 15]    collapse columns: one value per row
X.sum(axis=1, keepdims=True)    # [[ 6] [15]]   shape (2, 1)
X.mean(axis=0)                  # [2.5 3.5 4.5]
X.max(axis=1)                   # [3 6]
X.argmax(axis=1)                # [2 2]      column index of each row's max
X.argmax()                      # 5          index into the flattened array
```

**Axis rule:** `axis=k` means "remove axis k". For shape `(batch, time, features)`, `x.mean(axis=1)` averages over time and returns `(batch, features)`. `axis=(0, 1)` reduces both.

```python
x = np.arange(24, dtype=np.float64).reshape(2, 3, 4)    # (batch, time, features)
x.mean(axis=1).shape            # (2, 4)
x.mean(axis=(0, 1)).shape       # (4,)
x.max(axis=-1).shape            # (2, 3)   negative axes count from the end
```

### Statistics details

```python
v = np.array([1.0, 2.0, 3.0, 4.0])
v.std()                         # 1.118033988749895    population std (ddof=0, the default)
v.std(ddof=1)                   # 1.2909944487358056   sample std
np.median(v)                    # 2.5
np.percentile(v, [25, 75])      # [1.75 3.25]
np.cumsum(v)                    # [ 1.  3.  6. 10.]
np.average(v, weights=[1, 1, 1, 5])    # 3.25   weighted mean: (1 + 2 + 3 + 4 * 5) / 8
```

Note the `ddof` default differs from pandas, whose `.std()` uses `ddof=1`.

### Masked and NaN-aware reductions

```python
w = np.array([1.0, np.nan, 3.0])
w.sum()                         # nan   one NaN poisons the result
np.nansum(w)                    # 4.0
np.nanmean(w)                   # 2.0

x = np.array([1.0, 2.0, 3.0, 4.0])
keep = np.array([True, False, True, True])
x.mean(where=keep)              # 2.6666666666666665   mean over selected entries only
np.any(x > 3), np.all(x > 0)    # (True, True)
(x > 2).sum()                   # 2    counting True values: booleans sum as 0/1
(x > 2).mean()                  # 0.5  fraction of True
```

---

## 8. Shapes and joining

```python
a = np.arange(12)

a.reshape(3, 4)                 # explicit shape
a.reshape(3, -1).shape          # (3, 4)   -1 means "infer this dimension"
a.reshape(2, 2, 3).shape        # (2, 2, 3)

m = a.reshape(3, 4)
m.T.shape                       # (4, 3)
m.ravel().shape                 # (12,)   view when possible
m.flatten().shape               # (12,)   always a copy
np.expand_dims(a, 0).shape      # (1, 12)
a[None, :].shape                # (1, 12)  same thing
np.squeeze(np.zeros((1, 3, 1))).shape   # (3,)  drop all size-1 axes
```

`reshape` keeps the row-major element order and only regroups the elements. It raises if the sizes do not match: `a.reshape(5, 5)` fails because 25 is not 12.

### Reordering axes

```python
imgs = np.zeros((8, 32, 32, 3), dtype=np.uint8)     # NHWC: batch, height, width, channels
imgs.transpose(0, 3, 1, 2).shape                    # (8, 3, 32, 32)   NCHW, what PyTorch expects
np.moveaxis(imgs, -1, 1).shape                      # (8, 3, 32, 32)   same, clearer
np.swapaxes(imgs, 1, 2).shape                       # (8, 32, 32, 3)   swap two axes
```

### Joining and splitting

```python
a = np.array([[1, 2], [3, 4]])
b = np.array([[5, 6], [7, 8]])

np.concatenate([a, b], axis=0)  # (4, 2)   stack rows
np.concatenate([a, b], axis=1)  # (2, 4)   side by side
np.stack([a, b])                # (2, 2, 2)   NEW leading axis
np.stack([a, b], axis=1).shape  # (2, 2, 2)   new axis in position 1
np.vstack([a, b]).shape         # (4, 2)
np.hstack([a, b]).shape         # (2, 4)

np.split(np.arange(6), 3)       # [array([0, 1]), array([2, 3]), array([4, 5])]
np.array_split(np.arange(7), 3) # uneven split: sizes 3, 2, 2
np.flip(np.arange(4))           # [3 2 1 0]
np.roll(np.arange(4), 1)        # [3 0 1 2]
```

Use `concatenate` to extend an existing axis and `stack` to add a new one.

### Padding variable-length sequences into a batch

```python
seqs = [[5, 3, 9], [7], [2, 2]]
max_len = max(len(s) for s in seqs)
batch = np.zeros((len(seqs), max_len), dtype=np.int64)
attn_mask = np.zeros(batch.shape, dtype=bool)
for i, s in enumerate(seqs):
    batch[i, : len(s)] = s
    attn_mask[i, : len(s)] = True

batch       # [[5 3 9] [7 0 0] [2 2 0]]
attn_mask   # [[ True  True  True] [ True False False] [ True  True False]]
```

`np.pad(x, ((0, 0), (1, 1)))` pads existing arrays with zeros (or other modes such as `"edge"` and `"reflect"`).

---

## 9. Linear algebra and `einsum`

### Products

```python
A = rng.random((3, 4))
B = rng.random((4, 5))
v = rng.random(4)

(A @ B).shape                   # (3, 5)   matrix product: the @ operator
(A @ v).shape                   # (3,)     matrix times vector
(v @ v).shape                   # ()       dot product: a scalar
(A * A).shape                   # (3, 4)   * is ELEMENTWISE, not a matrix product
np.outer(v, v).shape            # (4, 4)
```

`@` (`np.matmul`) supports **batched** matrices: leading dimensions broadcast, and the last two are multiplied.

```python
Ab = rng.random((8, 3, 4))      # 8 matrices of shape (3, 4)
(Ab @ B).shape                  # (8, 3, 5)   B is broadcast across the batch
Bb = rng.random((8, 4, 5))
(Ab @ Bb).shape                 # (8, 3, 5)   pairwise batched product
```

Prefer `@` over `np.dot` for anything beyond 1-D and 2-D inputs; `np.dot` has different, confusing semantics for higher dimensions.

### Norms and normalisation

```python
x = np.array([3.0, 4.0])
np.linalg.norm(x)                       # 5.0     L2 norm
np.linalg.norm(x, ord=1)                # 7.0     L1 norm
np.linalg.norm(x, ord=np.inf)           # 4.0     max norm

M = rng.normal(size=(5, 3))
norms = np.linalg.norm(M, axis=1, keepdims=True)    # (5, 1) row norms
unit = M / norms
np.allclose(np.linalg.norm(unit, axis=1), 1)        # True
```

### Solving and fitting

```python
A = np.array([[3.0, 1.0], [1.0, 2.0]])
b = np.array([9.0, 8.0])
x = np.linalg.solve(A, b)               # [2. 3.]
np.allclose(A @ x, b)                   # True
```

Use `solve` rather than `np.linalg.inv(A) @ b`: it is faster and numerically better. Avoid explicit inverses.

Least squares (linear regression) with `lstsq`:

```python
X = rng.normal(size=(100, 3))
w_true = np.array([2.0, -1.0, 0.5])
y = X @ w_true + 0.01 * rng.normal(size=100)

w, residuals, rank, sv = np.linalg.lstsq(X, y, rcond=None)
np.allclose(w, w_true, atol=0.01)       # True
rank                                    # 3
```

### SVD and PCA

```python
X = rng.normal(size=(200, 5)) @ rng.normal(size=(5, 5))   # correlated features
Xc = X - X.mean(axis=0)                                   # centre first
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)

explained = S**2 / (S**2).sum()         # fraction of variance per component
np.isclose(explained.sum(), 1.0)        # True
Z = Xc @ Vt[:2].T                       # project onto the top 2 components
Z.shape                                 # (200, 2)
```

Other tools: `np.linalg.eigh` (eigen-decomposition of symmetric matrices), `np.linalg.qr`, `np.linalg.matrix_rank`, `np.linalg.pinv`, `np.linalg.cond` (condition number: large values mean unstable solves), `np.trace`.

### `einsum`: index notation for tensor operations

`np.einsum` names each axis with a letter. Axes repeated across inputs are multiplied; axes missing from the output are summed.

```python
A = rng.random((3, 4))
B = rng.random((4, 5))
x, y = rng.random(4), rng.random(4)
M = rng.random((4, 4))

np.allclose(np.einsum("ij,jk->ik", A, B), A @ B)        # True   matrix product
np.isclose(np.einsum("i,i->", x, y), x @ y)             # True   dot product
np.einsum("ij->ji", A).shape                            # (4, 3)   transpose
np.allclose(np.einsum("ii->i", M), np.diag(M))          # True   diagonal
np.isclose(np.einsum("ii", M), np.trace(M))             # True   trace
np.allclose(np.einsum("ij,ij->i", A, A), (A * A).sum(1))   # True   row-wise dot products
```

Batched attention scores for `(batch, heads, query_len, head_dim)` tensors:

```python
Q = rng.random((2, 4, 6, 8))            # batch=2, heads=4, queries=6, d=8
K = rng.random((2, 4, 7, 8))            # keys=7
scores = np.einsum("bhqd,bhkd->bhqk", Q, K)
scores.shape                            # (2, 4, 6, 7)
np.allclose(scores, Q @ K.swapaxes(-1, -2))     # True   same as batched matmul
```

`einsum` is clear and avoids manual reshaping, but for plain matrix products `@` is usually faster. Pass `optimize=True` for multi-operand contractions.

---

## 10. Numerical stability

Floating-point numbers are finite and inexact. Three habits prevent most numerical bugs in ML code.

### Never compare floats with `==`

```python
0.1 + 0.2 == 0.3                        # False
np.isclose(0.1 + 0.2, 0.3)              # True
np.allclose([1.0, 2.0], [1.0 + 1e-9, 2.0])   # True   rtol=1e-5, atol=1e-8 by default
np.array_equal([1, 2], [1, 2])          # True   exact equality for arrays (ints, bools)
```

In tests use `np.testing.assert_allclose(actual, expected, rtol=...)`, which prints a helpful difference.

### Stable softmax and log-sum-exp

`exp` overflows quickly: `exp(1000)` is `inf`. Subtract the maximum first. The result is mathematically identical.

```python
with np.errstate(over="ignore"):
    np.exp(1000.0)                      # inf   the naive softmax would give inf / inf = nan


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    z = x - x.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def logsumexp(x: np.ndarray, axis: int = -1) -> np.ndarray:
    m = x.max(axis=axis, keepdims=True)
    return (m + np.log(np.exp(x - m).sum(axis=axis, keepdims=True))).squeeze(axis)


p = softmax(np.array([1000.0, 1001.0, 1002.0]))
np.round(p, 3)                          # [0.09  0.245 0.665]
np.isclose(p.sum(), 1.0)                # True   the raw sum is 0.9999999999999999: use isclose, not ==
```

### Work in log space for products of small probabilities

```python
probs = np.full(400, 0.01)
np.prod(probs)                          # 0.0   underflow: true value is 1e-800
np.log(probs).sum()                     # -1842.0680743952366   fine in log space
```

Related helpers: `np.log1p(x)` (accurate `log(1 + x)` for tiny `x`), `np.expm1(x)`, and `scipy.special.expit` for a stable sigmoid.

### NaN and inf

```python
np.nan == np.nan                        # False   NaN is never equal to anything
np.isnan(np.array([1.0, np.nan]))       # [False  True]
np.isfinite(np.array([1.0, np.inf, np.nan]))    # [ True False False]
np.nan_to_num(np.array([np.nan, np.inf]), nan=0.0, posinf=1e9)   # [0.e+00 1.e+09]
```

To find the source of a NaN during debugging, make NumPy raise instead of warning:

```python
with np.errstate(all="raise"):
    try:
        np.log(0.0)
    except FloatingPointError as e:
        print(e)                        # divide by zero encountered in log
```

Validate model inputs and outputs with `np.isfinite(x).all()` at pipeline boundaries.

---

## 11. Random numbers

Use the modern `Generator` API. Avoid the legacy global `np.random.seed` / `np.random.rand`, which share hidden state across the whole program.

```python
rng = np.random.default_rng(42)         # seeded generator object

rng.random(3)                           # uniform [0, 1)
rng.normal(loc=0.0, scale=1.0, size=(2, 3))    # Gaussian
rng.standard_normal(5)
rng.integers(0, 10, size=5)             # ints in [0, 10)
rng.choice(10, size=3, replace=False)   # sample without replacement
rng.choice(["a", "b", "c"], p=[0.7, 0.2, 0.1])  # weighted choice
rng.permutation(10)                     # shuffled 0..9

x = np.arange(5)
rng.shuffle(x)                          # in-place shuffle
```

Same seed gives the same stream, which makes experiments reproducible:

```python
a = np.random.default_rng(1).random(3)
b = np.random.default_rng(1).random(3)
np.array_equal(a, b)                    # True
```

### Independent streams for parallel workers

Do not reuse one seed across processes or threads. Spawn child seeds:

```python
children = np.random.SeedSequence(7).spawn(3)
workers = [np.random.default_rng(s) for s in children]
[w.random() for w in workers]           # three independent, reproducible streams
```

### Train/test split and bootstrap

```python
n = 10
idx = rng.permutation(n)
n_train = int(0.8 * n)
train_idx, test_idx = idx[:n_train], idx[n_train:]
len(train_idx), len(test_idx)           # (8, 2)

data = rng.normal(size=50)
boot = rng.choice(data, size=(1000, data.size), replace=True)   # 1000 bootstrap resamples
boot.mean(axis=1).std()                 # standard error estimate of the mean
```

### Sampling from model logits with temperature

The same idea an LLM sampler uses:

```python
def sample_token(logits: np.ndarray, temperature: float, rng: np.random.Generator) -> int:
    if temperature == 0:
        return int(logits.argmax())             # greedy
    p = softmax(logits / temperature)
    return int(rng.choice(len(p), p=p))


logits = np.array([2.0, 1.0, 0.1])
sample_token(logits, 0.0, rng)                  # 0   always the argmax
draws = [sample_token(logits, 1.0, rng) for _ in range(1000)]
np.bincount(draws, minlength=3) / 1000          # approx softmax(logits) = [0.66 0.24 0.10]
```

Lower temperature sharpens the distribution toward the maximum; higher temperature flattens it.

---

## 12. Sorting, top-k, counting

```python
x = np.array([3, 1, 2, 5, 4])

np.sort(x)                      # [1 2 3 4 5]   returns a sorted copy
x.sort()                        # sorts IN PLACE
x = np.array([3, 1, 2, 5, 4])
np.argsort(x)                   # [1 2 0 4 3]   indices that would sort x
np.argsort(-x)                  # [3 4 0 2 1]   descending order
np.argsort(x, kind="stable")    # stable sort: ties keep their original order
x[np.argsort(x)[::-1]]          # [5 4 3 2 1]
```

For descending order use `-x` for signed numbers or reverse with `[::-1]`. Negating an unsigned dtype wraps around.

### Top-k without a full sort

`argpartition` finds the k largest in O(n) instead of O(n log n):

```python
def top_k(scores: np.ndarray, k: int) -> np.ndarray:
    idx = np.argpartition(-scores, k - 1)[:k]       # the k best, in arbitrary order
    return idx[np.argsort(-scores[idx])]            # sort just those k


scores = np.array([0.1, 0.9, 0.3, 0.7, 0.5])
top_k(scores, 2)                # [1 3]
```

Batched version, one top-k per row (for many queries at once):

```python
S = rng.random((4, 1000))                           # 4 queries x 1000 documents
k = 5
part = np.argpartition(-S, k - 1, axis=1)[:, :k]
vals = np.take_along_axis(S, part, axis=1)
order = np.argsort(-vals, axis=1)
top_idx = np.take_along_axis(part, order, axis=1)   # (4, 5) document ids, best first
top_idx.shape                   # (4, 5)
```

### Searching, uniqueness, counting

```python
np.searchsorted([10, 20, 30], [5, 10, 25])          # [0 0 2]   insertion points in a sorted array
np.isin([1, 2, 3], [2, 3])                          # [False  True  True]

labels = np.array([2, 0, 2, 1, 0, 2])
vals, counts = np.unique(labels, return_counts=True)
vals, counts                    # (array([0, 1, 2]), array([2, 1, 3]))
np.bincount(labels)             # [2 1 3]   fast counts for small non-negative ints
np.unique(["b", "a", "b"])      # ['a' 'b']

np.diff([1, 4, 9, 16])          # [3 5 7]
np.histogram([1, 2, 1, 3, 4, 4, 4], bins=[0, 2, 4, 5])[0]   # [2 2 3]
np.digitize([0.5, 2.5, 7.0], bins=[1, 3, 5])        # [0 1 3]   which bin each value falls in
```

---

## 13. AI recipes

### Cosine-similarity search (the core of an embedding index)

Normalise vectors to unit length once. Then cosine similarity is just a dot product, so searching is a single matrix-vector product.

```python
docs = rng.normal(size=(1000, 64)).astype(np.float32)
docs /= np.linalg.norm(docs, axis=1, keepdims=True)          # unit vectors, in place

query = docs[42] + 0.05 * rng.normal(size=64).astype(np.float32)    # a noisy copy of doc 42
query /= np.linalg.norm(query)

scores = docs @ query                                        # (1000,) cosine similarities
top = np.argsort(-scores)[:3]
top[0]                                                       # 42
scores.dtype                                                 # float32
```

Many queries at once, using the batched top-k from section 12:

```python
queries = docs[[5, 17, 99]]                                  # (3, 64)
S = queries @ docs.T                                         # (3, 1000)
best = S.argmax(axis=1)                                      # [ 5 17 99]   each query finds itself
```

For indexes too big for exact search, move to an approximate index library (FAISS, ScaNN, or a vector database), but the NumPy version is the correct baseline for tests and small corpora.

### Pairwise distances without a giant temporary

Expand `‖a − b‖² = ‖a‖² + ‖b‖² − 2 a·b` so the heavy work is one matrix multiply:

```python
def pairwise_sq_dists(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    d = (A**2).sum(axis=1)[:, None] + (B**2).sum(axis=1)[None, :] - 2.0 * (A @ B.T)
    return np.maximum(d, 0.0)       # rounding can produce tiny negatives


A, B = rng.normal(size=(500, 32)), rng.normal(size=(400, 32))
D = pairwise_sq_dists(A, B)                                  # (500, 400), no (500, 400, 32) temporary
brute = ((A[:3, None, :] - B[None, :, :]) ** 2).sum(-1)      # check a few rows by brute force
np.allclose(D[:3], brute)                                    # True
```

### A k-means step

```python
def kmeans_step(X: np.ndarray, C: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    assign = pairwise_sq_dists(X, C).argmin(axis=1)          # nearest centroid per point
    new_C = np.stack(
        [X[assign == k].mean(axis=0) if np.any(assign == k) else C[k] for k in range(len(C))]
    )
    return assign, new_C


blob_a = rng.normal(loc=-3.0, size=(50, 2))
blob_b = rng.normal(loc=+3.0, size=(50, 2))
X = np.vstack([blob_a, blob_b])
C = np.array([[-1.0, 0.0], [1.0, 0.0]])
for _ in range(5):
    assign, C = kmeans_step(X, C)
np.round(C, 0)                  # approx [[-3. -3.] [ 3.  3.]]
np.bincount(assign)             # [50 50]
```

### Mini-batches

```python
from collections.abc import Iterator


def batches(
    X: np.ndarray, y: np.ndarray, size: int, rng: np.random.Generator
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    order = rng.permutation(len(X))                          # reshuffle every epoch
    for start in range(0, len(X), size):
        pick = order[start : start + size]
        yield X[pick], y[pick]


X = rng.normal(size=(10, 3))
y = np.arange(10)
[xb.shape for xb, yb in batches(X, y, 4, rng)]               # [(4, 3), (4, 3), (2, 3)]
```

### One-hot encoding and cross-entropy loss

```python
labels = np.array([2, 0, 1, 2])
num_classes = 3
onehot = np.eye(num_classes)[labels]                         # (4, 3)
onehot.argmax(axis=1)                                        # [2 0 1 2]


def cross_entropy(logits: np.ndarray, labels: np.ndarray) -> float:
    log_probs = logits - logsumexp(logits, axis=-1)[:, None]         # log-softmax
    return float(-log_probs[np.arange(len(labels)), labels].mean())  # pick each row's true class


logits = rng.normal(size=(4, 3))
loss = cross_entropy(logits, labels)
perfect = cross_entropy(np.eye(3)[labels] * 50.0, labels)    # confident and correct
loss > perfect                                               # True
perfect < 1e-6                                               # True
```

### Scaled dot-product attention with a causal mask

```python
def attention(
    Q: np.ndarray, K: np.ndarray, V: np.ndarray, causal: bool = True
) -> tuple[np.ndarray, np.ndarray]:
    d = Q.shape[-1]
    scores = Q @ K.swapaxes(-1, -2) / np.sqrt(d)             # (..., T, T)
    if causal:
        T = scores.shape[-1]
        future = np.triu(np.ones((T, T), dtype=bool), k=1)   # True above the diagonal
        scores = np.where(future, -np.inf, scores)           # block attention to later tokens
    weights = softmax(scores, axis=-1)
    return weights @ V, weights


B, T, d = 2, 5, 8
Q, K, V = (rng.normal(size=(B, T, d)) for _ in range(3))
out, w = attention(Q, K, V)
out.shape                                # (2, 5, 8)
np.allclose(w.sum(axis=-1), 1.0)         # True   each row is a probability distribution
np.allclose(np.triu(w[0], k=1), 0.0)     # True   no weight on future positions
```

### Sinusoidal positional encoding

```python
def positional_encoding(T: int, d: int) -> np.ndarray:
    pos = np.arange(T)[:, None]                              # (T, 1)
    i = np.arange(d // 2)[None, :]                           # (1, d/2)
    angle = pos / (10000.0 ** (2 * i / d))                   # (T, d/2) by broadcasting
    pe = np.zeros((T, d))
    pe[:, 0::2] = np.sin(angle)
    pe[:, 1::2] = np.cos(angle)
    return pe


pe = positional_encoding(10, 16)
pe.shape                                 # (10, 16)
pe[0, :4]                                # [0. 1. 0. 1.]   position 0: sin(0)=0, cos(0)=1
```

### Evaluation metrics: accuracy and a confusion matrix

```python
y_true = np.array([0, 1, 1, 2, 2, 2])
y_pred = np.array([0, 1, 2, 2, 2, 1])

(y_true == y_pred).mean()                                    # 0.6666666666666666


def confusion(y_true: np.ndarray, y_pred: np.ndarray, n: int) -> np.ndarray:
    return np.bincount(y_true * n + y_pred, minlength=n * n).reshape(n, n)


confusion(y_true, y_pred, 3)             # [[1 0 0] [0 1 1] [0 1 2]]   rows = true class, columns = predicted
```

### Standardisation without data leakage

Compute statistics on the training set only, then apply them to the test set. Fitting on all the data leaks test information into training.

```python
X_train = rng.normal(loc=10, scale=3, size=(80, 4))
X_test = rng.normal(loc=10, scale=3, size=(20, 4))

mu, sigma = X_train.mean(axis=0), X_train.std(axis=0)
sigma = np.where(sigma == 0, 1.0, sigma)                     # guard constant columns
Z_train = (X_train - mu) / sigma
Z_test = (X_test - mu) / sigma                               # same mu and sigma as training
np.allclose(Z_train.mean(axis=0), 0)                         # True
```

### Symmetric int8 quantization

```python
def quantize_int8(x: np.ndarray) -> tuple[np.ndarray, float]:
    scale = float(np.abs(x).max()) / 127.0
    q = np.clip(np.round(x / scale), -127, 127).astype(np.int8)
    return q, scale


w = rng.normal(size=1000).astype(np.float32)
q, scale = quantize_int8(w)
restored = q.astype(np.float32) * scale
q.dtype, q.nbytes, w.nbytes              # (dtype('int8'), 1000, 4000)   4x smaller
np.abs(w - restored).max() <= scale      # True   error is at most about half a quantization step
```

---

## 14. I/O and typing

### Saving and loading

```python
import tempfile
from pathlib import Path

emb = rng.normal(size=(1000, 64)).astype(np.float32)
ids = np.arange(1000)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)

    np.save(root / "emb.npy", emb)                           # one array, binary .npy
    back = np.load(root / "emb.npy")
    np.array_equal(emb, back)                                # True

    np.savez_compressed(root / "index.npz", emb=emb, ids=ids)    # several named arrays
    with np.load(root / "index.npz") as z:
        z["emb"].shape, z["ids"].shape                       # ((1000, 64), (1000,))

    lazy = np.load(root / "emb.npy", mmap_mode="r")          # memory-map: not read until touched
    lazy[10:12].shape                                        # (2, 64)
    del lazy                                                 # release the file before cleanup
```

- `.npy` / `.npz` preserve dtype and shape exactly. Prefer them to CSV for numeric data.
- `np.load` defaults to `allow_pickle=False`. **Never** enable `allow_pickle=True` for files you did not create: unpickling executes arbitrary code.
- `mmap_mode="r"` lets you index a file larger than RAM, loading only the slices you touch.
- `np.savetxt` / `np.loadtxt` handle small text tables; use pandas for messy CSVs.

### Converting to JSON and to other libraries

NumPy scalars and arrays are not JSON-serialisable (except `float64`, which subclasses Python `float`):

```python
import json

arr = np.array([1.5, 2.5], dtype=np.float32)
try:
    json.dumps({"score": arr[0]})
except TypeError as e:
    print(e)                             # Object of type float32 is not JSON serializable

json.dumps({"score": arr[0].item()})     # '{"score": 1.5}'   .item() gives a Python float
json.dumps({"emb": arr.tolist()})        # '{"emb": [1.5, 2.5]}'   .tolist() gives nested lists
```

Interop notes (not run here): `torch.from_numpy(a)` and `tensor.numpy()` share memory with no copy on CPU; `df.to_numpy()` and `pd.DataFrame(a)` convert to and from pandas; most scikit-learn APIs accept and return arrays.

### Type hints

```python
from numpy.typing import ArrayLike, NDArray

Embeddings = NDArray[np.float32]


def l2_normalize(x: ArrayLike, axis: int = -1) -> NDArray[np.floating]:
    arr = np.asarray(x, dtype=np.float32)
    return arr / np.linalg.norm(arr, axis=axis, keepdims=True)


def search(query: NDArray[np.float32], docs: Embeddings, k: int = 3) -> NDArray[np.intp]:
    return np.argsort(-(docs @ query))[:k]
```

`NDArray[np.float32]` documents the dtype for mypy and pyright, but **shape is not part of the type** and nothing is enforced at runtime. Add cheap runtime checks at the edges of your code:

```python
def check_embeddings(x: np.ndarray, dim: int) -> None:
    if x.ndim != 2 or x.shape[1] != dim:
        raise ValueError(f"expected shape (n, {dim}), got {x.shape}")
    if x.dtype != np.float32:
        raise TypeError(f"expected float32, got {x.dtype}")
    if not np.isfinite(x).all():
        raise ValueError("embeddings contain NaN or inf")


check_embeddings(emb, 64)                # passes silently
try:
    check_embeddings(emb.astype(np.float64), 64)
except TypeError as e:
    print(e)                             # expected float32, got float64
```

See `mypy.md` for configuring static checking of NumPy code.

---

## 15. Performance

Rules of thumb in rough order of payoff:

1. **Replace Python loops with array operations** (sections 5 and 6).
2. **Use `float32`** where precision allows: half the memory traffic, and faster BLAS calls.
3. **Use `@` / `einsum` for contractions** instead of `(A[:, :, None] * B).sum(...)`, which builds a large temporary.
4. **Avoid growing arrays in loops.** `np.append` and repeated `concatenate` copy the whole array every time (O(n²) overall). Preallocate, or collect in a list and convert once.
5. **Avoid temporaries.** `out=`, in-place operators (`x += 1`, `x *= 2`), and fused expressions reduce allocations.
6. **Keep data contiguous** along the axis you iterate. Call `np.ascontiguousarray` after a transpose that feeds a hot path.
7. **Chunk huge computations** to bound peak memory instead of materialising every pair.
8. **Measure** before optimising: `timeit`, `%timeit` in a notebook, or `cProfile`.

```python
# Preallocate instead of growing
n = 10_000
out = np.empty(n)
for i in range(n):
    out[i] = i * 0.5                    # fine for illustration; a vectorised form is `np.arange(n) * 0.5`

# Collect then convert once
rows = [rng.random(4) for _ in range(1000)]
arr = np.stack(rows)                    # (1000, 4), one allocation
```

### Chunked similarity search (bounded memory)

```python
def chunked_top1(queries: np.ndarray, docs: np.ndarray, chunk: int = 256) -> np.ndarray:
    best = np.empty(len(queries), dtype=np.intp)
    for start in range(0, len(queries), chunk):
        block = queries[start : start + chunk] @ docs.T      # (chunk, n_docs), not (all queries, n_docs)
        best[start : start + chunk] = block.argmax(axis=1)
    return best


all_best = chunked_top1(docs, docs, chunk=100)
np.array_equal(all_best, np.arange(1000))                    # True   each unit vector's nearest is itself
```

### Sliding windows without copying

```python
from numpy.lib.stride_tricks import sliding_window_view

x = np.arange(6)
sliding_window_view(x, 3)               # [[0 1 2] [1 2 3] [2 3 4] [3 4 5]]   a view, no copy
sliding_window_view(x.astype(float), 3).mean(axis=1)    # [1. 2. 3. 4.]   moving average, window 3
```

`sliding_window_view` returns a read-only view. Do not write to arrays built with raw `as_strided`: overlapping memory makes writes unsafe.

### Threads and BLAS

Matrix multiplication (`@`, `np.dot`, `linalg`) is multi-threaded by the underlying BLAS library (OpenBLAS, MKL, or Accelerate). Control it with environment variables **set before importing NumPy**: `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`. When you run several worker processes, set each to a small number, or the processes will oversubscribe the CPU and run slower than a single one.

### When NumPy is not enough

- Need GPU or automatic gradients: PyTorch or JAX (their APIs mirror NumPy's).
- Need compiled loops that cannot be vectorised: Numba or Cython.
- Data larger than memory: memory-mapped arrays, Dask, or a database.

---

## 16. NumPy 2 notes

NumPy 2.0 cleaned up the API. Older tutorials, notebooks, and some libraries still use the removed names.

```python
removed = [
    "float_", "complex_", "NaN", "Inf", "product", "cumproduct", "sometrue", "alltrue",
    "unicode_", "string_", "in1d", "trapz", "row_stack",
]
{name: hasattr(np, name) for name in removed}       # every value is False on NumPy 2.5
```

| Old name | Use instead |
| --- | --- |
| `np.float_`, `np.complex_` | `np.float64`, `np.complex128` |
| `np.NaN`, `np.Inf` | `np.nan`, `np.inf` |
| `np.product`, `np.cumproduct` | `np.prod`, `np.cumprod` |
| `np.sometrue`, `np.alltrue` | `np.any`, `np.all` |
| `np.unicode_`, `np.string_` | `np.str_`, `np.bytes_` |
| `np.in1d` (deprecated in 2.0, gone in 2.5) | `np.isin` |
| `np.trapz` (deprecated in 2.0, gone in 2.5) | `np.trapezoid` |
| `np.row_stack` (deprecated in 2.0, gone in 2.5) | `np.vstack` |

Behaviour changes worth knowing:

- **Weak Python scalars** (section 3): `float32_array + 1.5` stays `float32`.
- **Default integer is 64-bit on Windows too**, matching Linux and macOS.
- **`np.array(x, copy=False)`** now raises if a copy is unavoidable. Use `np.asarray(x)` for "copy only if needed".
- **`.mT`** is a handy matrix-transpose attribute that swaps only the last two axes:

```python
batch = rng.random((8, 3, 4))
batch.mT.shape                          # (8, 4, 3)
np.allclose(batch.mT, batch.swapaxes(-1, -2))        # True
```

When you pin old library versions, check they support NumPy 2 before upgrading: compiled extensions built against NumPy 1 can fail to import.

---

## 17. Pitfalls

- **Views mutate the original.** `b = a[1:3]; b[0] = 9` changes `a`. Use `.copy()` when you need independence. `b = a` does not copy at all.
- **In-place operators on views change the base:** `a[:, 0] += 1` edits `a`.
- **Chained fancy indexing writes to a copy:** `a[mask][0] = 1` does nothing (section 4).
- **Integer overflow wraps silently** in fixed-width integer arrays. Use a wider dtype or `dtype=` on reductions.
- **Integer division:** `/` is true division (float); `//` floors. `np.array([1, 2]) / 2` is `[0.5, 1.]`.
- **`==` on arrays is elementwise.** `if arr == other:` raises an "ambiguous truth value" error. Use `np.array_equal`, `np.allclose`, `.any()`, or `.all()`.

```python
a = np.array([1, 2, 3])
try:
    if a == np.array([1, 2, 3]):
        pass
except ValueError as e:
    print(e)                            # The truth value of an array with more than one element is ambiguous...
```

- **`and` / `or` do not work elementwise.** Use `&` / `|` with parentheses.
- **Ragged lists cannot become arrays.** `np.array([[1, 2], [3]])` raises `ValueError` ("inhomogeneous shape"). Pad first (section 8) or keep a list of arrays.
- **Shape bugs hide behind broadcasting.** `(n,)` combined with `(n, 1)` gives `(n, n)` with no error. Assert shapes in tests: `assert scores.shape == (n_docs,)`.
- **`axis` confusion.** `axis=0` reduces *down* the rows (one result per column). When unsure, print `x.shape` and the result's shape.
- **Float equality and NaN.** Compare with `np.isclose`; remember `nan != nan`; use `np.nan*` functions or mask NaNs.
- **float32 vs float64 drift.** Mixing silently upcasts to float64. Check `.dtype` on results, and use `np.float32` constants or Python floats (weak) rather than `np.float64` ones.
- **Legacy global RNG.** `np.random.seed(0)` affects the whole process and is not thread-safe. Pass a `Generator` around.
- **Unsafe `allow_pickle=True`.** It runs arbitrary code from the file.
- **`np.append` / `concatenate` in a loop** is quadratic. Preallocate or use a list.
- **Memory explosions from broadcasting.** `A[:, None, :] - B[None, :, :]` allocates `n * m * d` numbers. Use the matmul formulation or chunk.
- **NumPy scalars are not always Python scalars.** `float32` fails `json.dumps`; use `.item()`. `np.float64` behaves like `float`, but `np.int64` is not an `int` subclass, so type checks like `isinstance(x, int)` fail.
- **Empty reductions.** `np.mean([])` returns `nan` with a warning; `np.max([])` raises. Guard against empty inputs.
- **`arange` with float steps** can overshoot the stop value. Use `linspace`.
- **Threads.** Several processes each using multithreaded BLAS oversubscribe the CPU. Limit the thread count per process.

---

## 18. Exercises

1. Create `np.arange(24).reshape(2, 3, 4)`. Without running, predict `x.sum(axis=1).shape`, `x.mean(axis=(0, 2)).shape`, and `x.transpose(2, 0, 1).shape`, then check.
2. Show that `x[1:3]` is a view and `x[[1, 2]]` is a copy using `np.shares_memory`.
3. Given a `(100, 5)` float array with some NaNs, compute the mean of each column ignoring NaNs, then replace the NaNs by their column means using `np.where` and broadcasting.
4. Write `cosine_topk(queries, docs, k)` that returns the top-k document ids and scores per query using `argpartition` and `take_along_axis`. Test it against a brute-force Python loop.
5. Implement `softmax` and verify that it returns correct rows for logits near 1000 where the naive version overflows. Add a `temperature` argument.
6. Compute all pairwise distances between 2,000 points and 1,500 points in 128 dimensions both with broadcasting (`A[:, None] - B[None]`) and with the matmul formulation. Compare memory and time, and check the results agree with `np.allclose`.
7. Implement scaled dot-product attention with a padding mask built from sequence lengths (see section 8), and test that padded positions get zero weight.
8. Build a `(n, n_classes)` one-hot matrix without a Python loop, then compute accuracy and a confusion matrix for random predictions.
9. Write `moving_average(x, w)` three ways: `np.convolve`, `np.cumsum`, and `sliding_window_view`. Confirm they match.
10. Save a `(100_000, 64)` float32 array to `.npy`, load it with `mmap_mode="r"`, and compute the mean of every 1,000th row without loading the whole file.
11. Quantize a weight matrix to int8 per row (one scale per row, using `keepdims=True`) and measure the maximum reconstruction error.
12. Write a test with `np.testing.assert_allclose` that checks your `positional_encoding` against the closed-form values for position 1.

## Summary

| Concept | Remember |
| --- | --- |
| `ndarray` | Typed contiguous buffer plus `shape`, `dtype`, `strides` |
| Views vs copies | Slices and transposes are views; masks and fancy indexing copy |
| dtype | Keep embeddings `float32`; watch silent upcasting and integer wraparound |
| Broadcasting | Align shapes from the right; sizes must match or be 1; use `keepdims=True` |
| Vectorize | Replace Python loops with ufuncs, reductions, `@`, `einsum` |
| `axis` | `axis=k` removes axis k |
| Stability | `isclose` not `==`; subtract the max in softmax; use log space |
| Random | `default_rng(seed)`, `SeedSequence.spawn` for parallel streams |
| Top-k | `argpartition` then sort the k; `take_along_axis` for per-row gathers |
| Similarity | Normalise once, then `docs @ query` |
| I/O | `.npy`/`.npz`, `mmap_mode="r"`, never untrusted pickles |
| Typing | `NDArray[np.float32]` documents dtype only; validate shape at runtime |
| NumPy 2 | Removed aliases, weak Python scalars, `np.asarray` instead of `copy=False` |
