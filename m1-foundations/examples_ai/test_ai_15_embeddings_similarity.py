"""Embeddings and vector similarity: AI Examples 141-150.

Topics: cosine similarity, dot product vs cosine, euclidean vs cosine rankings,
brute-force nearest-neighbour search, top-k with argpartition, a hand-made hashed
character n-gram "embedding", analogy arithmetic, masked mean pooling, embedding
normalisation and similarity-matrix structure. These are the building blocks of
semantic search and vector databases.

Run with:  pytest m1-foundations/examples_ai/test_ai_15_embeddings_similarity.py -q
"""

import hashlib

import numpy as np
import pytest


# AI Example 141: cosine similarity
def cosine(a: np.ndarray, b: np.ndarray) -> float:
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0.0:
        return 0.0  # convention: a zero vector has no direction, so similarity is 0
    return float(a @ b) / denom


def test_141_cosine_similarity() -> None:
    a = np.array([1.0, 2.0, 3.0])
    assert cosine(a, a) == pytest.approx(1.0)
    assert cosine(a, 10 * a) == pytest.approx(1.0)  # scale invariant: only direction matters
    assert cosine(a, -a) == pytest.approx(-1.0)
    assert cosine(np.array([1.0, 0.0]), np.array([0.0, 5.0])) == pytest.approx(0.0)  # orthogonal
    assert cosine(a, np.zeros(3)) == 0.0
    rng = np.random.default_rng(0)
    for _ in range(20):
        u, v = rng.normal(size=8), rng.normal(size=8)
        assert -1.0 - 1e-12 <= cosine(u, v) <= 1.0 + 1e-12  # always bounded
        assert cosine(u, v) == pytest.approx(cosine(v, u))


# AI Example 142: dot product vs cosine on normalised vectors
def l2_normalize(x: np.ndarray, axis: int = -1) -> np.ndarray:
    norms = np.linalg.norm(x, axis=axis, keepdims=True)
    return x / np.where(norms == 0.0, 1.0, norms)


def test_142_dot_equals_cosine_when_normalised() -> None:
    rng = np.random.default_rng(1)
    a, b = rng.normal(size=16), rng.normal(size=16)
    # Raw dot product grows with vector length, cosine does not.
    assert (3 * a) @ b == pytest.approx(3 * (a @ b))
    assert cosine(3 * a, b) == pytest.approx(cosine(a, b))
    # After normalisation the two agree, which is why vector stores normalise once
    # and then use the cheaper dot product.
    assert l2_normalize(a) @ l2_normalize(b) == pytest.approx(cosine(a, b))


# AI Example 143: euclidean vs cosine ranking differences
def test_143_euclidean_vs_cosine_ranking() -> None:
    query = np.array([1.0, 0.0])
    cands = np.array([[10.0, 1.0], [1.0, 1.0]])  # first: same direction but far away
    cos = [cosine(query, c) for c in cands]
    dist = np.linalg.norm(cands - query, axis=1)
    assert int(np.argmax(cos)) == 0  # cosine prefers the aligned long vector
    assert int(np.argmin(dist)) == 1  # euclidean prefers the nearby one
    # On unit vectors the two metrics agree: ||u - v||^2 = 2 - 2 cos(u, v).
    nq, nc = l2_normalize(query), l2_normalize(cands)
    d2 = np.sum((nc - nq) ** 2, axis=1)
    np.testing.assert_allclose(d2, 2 - 2 * (nc @ nq))
    assert int(np.argmin(d2)) == int(np.argmax(nc @ nq))


# AI Example 144: brute-force nearest neighbour search
def nearest_neighbors(query: np.ndarray, matrix: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    scores = l2_normalize(matrix) @ l2_normalize(query)  # one matrix-vector product scores everything
    order = np.argsort(-scores, kind="stable")[:k]
    return order, scores[order]


def test_144_brute_force_nearest_neighbour() -> None:
    rng = np.random.default_rng(2)
    matrix = rng.normal(size=(100, 32))
    query = matrix[7] + 0.01 * rng.normal(size=32)  # a slightly perturbed copy of row 7
    idx, scores = nearest_neighbors(query, matrix, k=5)
    assert idx.shape == (5,) and scores.shape == (5,)
    assert idx[0] == 7
    assert scores[0] > 0.99
    assert np.all(np.diff(scores) <= 0)  # best first
    assert len(set(idx.tolist())) == 5  # no duplicates


# AI Example 145: top-k with argpartition
def top_k_indices(scores: np.ndarray, k: int) -> np.ndarray:
    # argpartition is O(n) and only guarantees the k best come first, unordered;
    # sort just those k afterwards. Much cheaper than sorting millions of scores.
    part = np.argpartition(-scores, k - 1)[:k]
    return part[np.argsort(-scores[part])]


def test_145_top_k_with_argpartition() -> None:
    rng = np.random.default_rng(3)
    scores = rng.random(1000)  # continuous values: ties have probability zero
    for k in (1, 5, 50):
        np.testing.assert_array_equal(top_k_indices(scores, k), np.argsort(-scores)[:k])
    small = np.array([0.1, 0.9, 0.5])
    assert top_k_indices(small, 3).tolist() == [1, 2, 0]  # k == n works too


# AI Example 146: toy embedding by hashing character n-grams
def hashed_ngram_embedding(text: str, dim: int = 256, n: int = 3) -> np.ndarray:
    padded = f"^{text.lower()}$"  # boundary markers let prefixes and suffixes matter
    vec = np.zeros(dim)
    for i in range(len(padded) - n + 1):
        digest = hashlib.md5(padded[i : i + n].encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if digest[4] % 2 == 0 else -1.0  # random sign reduces collision bias
        vec[bucket] += sign
    return l2_normalize(vec)


def test_146_hashed_char_ngram_embedding() -> None:
    e1 = hashed_ngram_embedding("receive")
    e2 = hashed_ngram_embedding("recieve")  # common misspelling
    e3 = hashed_ngram_embedding("banana")
    assert e1.shape == (256,)
    assert np.linalg.norm(e1) == pytest.approx(1.0)
    np.testing.assert_array_equal(e1, hashed_ngram_embedding("receive"))  # deterministic
    # Shared trigrams (^re, rec, ve$) give the misspelling real similarity; unrelated word stays near 0.
    assert cosine(e1, e2) > 0.3
    assert abs(cosine(e1, e3)) < 0.2
    assert cosine(e1, hashed_ngram_embedding("RECEIVE")) == pytest.approx(1.0)  # case folded
    # This is the idea behind fastText-style subword embeddings: robust to typos.


# AI Example 147: analogy arithmetic on toy vectors
def test_147_analogy_arithmetic() -> None:
    # Hand-built dimensions: [royalty, gender (+male / -female), person]
    words = {
        "king": np.array([1.0, 1.0, 1.0]),
        "queen": np.array([1.0, -1.0, 1.0]),
        "man": np.array([0.0, 1.0, 1.0]),
        "woman": np.array([0.0, -1.0, 1.0]),
        "apple": np.array([0.0, 0.0, -1.0]),
    }
    target = words["king"] - words["man"] + words["woman"]
    np.testing.assert_allclose(target, words["queen"])
    # Exclude the query words themselves, as real analogy evaluations do.
    candidates = {w: v for w, v in words.items() if w not in {"king", "man", "woman"}}
    best = max(candidates, key=lambda w: cosine(target, candidates[w]))
    assert best == "queen"
    assert cosine(target, words["apple"]) < cosine(target, words["queen"])


# AI Example 148: mean pooling of token vectors with a mask
def masked_mean_pool(tokens: np.ndarray, mask: np.ndarray) -> np.ndarray:
    # tokens: (batch, seq, dim); mask: (batch, seq) with 1 for real tokens, 0 for padding.
    m = mask[..., None].astype(tokens.dtype)
    summed = (tokens * m).sum(axis=1)
    counts = np.clip(m.sum(axis=1), 1.0, None)  # avoid 0/0 for fully-masked rows
    return summed / counts


def test_148_masked_mean_pooling() -> None:
    rng = np.random.default_rng(4)
    tokens = rng.normal(size=(2, 5, 3))
    mask = np.array([[1, 1, 1, 0, 0], [1, 1, 1, 1, 1]])
    tokens[0, 3:] = 999.0  # garbage in padded slots must not leak into the result
    pooled = masked_mean_pool(tokens, mask)
    assert pooled.shape == (2, 3)
    np.testing.assert_allclose(pooled[0], tokens[0, :3].mean(axis=0))
    np.testing.assert_allclose(pooled[1], tokens[1].mean(axis=0))
    assert not np.allclose(pooled[0], tokens[0].mean(axis=0))  # a plain mean would be wrong
    empty = masked_mean_pool(tokens, np.zeros((2, 5), dtype=int))
    np.testing.assert_array_equal(empty, np.zeros((2, 3)))


# AI Example 149: normalising embeddings
def test_149_normalising_embeddings() -> None:
    rng = np.random.default_rng(5)
    emb = rng.normal(size=(6, 4)) * rng.uniform(0.1, 10, size=(6, 1))  # wildly different lengths
    emb[2] = 0.0  # a degenerate all-zero embedding
    unit = l2_normalize(emb)
    norms = np.linalg.norm(unit, axis=1)
    keep = np.arange(6) != 2
    np.testing.assert_allclose(norms[keep], 1.0)
    assert norms[2] == 0.0  # zero stays zero instead of becoming NaN
    np.testing.assert_allclose(l2_normalize(unit), unit)  # idempotent
    for i in np.flatnonzero(keep):
        assert cosine(emb[i], unit[i]) == pytest.approx(1.0)  # direction unchanged


# AI Example 150: similarity matrix symmetry and diagonal
def test_150_similarity_matrix_properties() -> None:
    rng = np.random.default_rng(6)
    emb = l2_normalize(rng.normal(size=(8, 16)))
    sim = emb @ emb.T
    assert sim.shape == (8, 8)
    np.testing.assert_allclose(sim, sim.T)  # similarity is symmetric
    np.testing.assert_allclose(np.diag(sim), np.ones(8))  # everything matches itself perfectly
    assert sim.min() >= -1.0 - 1e-12 and sim.max() <= 1.0 + 1e-12
    # To find each item's nearest *other* item, mask the diagonal first.
    masked = sim.copy()
    np.fill_diagonal(masked, -np.inf)
    nn = masked.argmax(axis=1)
    assert np.all(nn != np.arange(8))
    for i, j in enumerate(nn):
        assert sim[i, j] == pytest.approx(np.max(np.delete(sim[i], i)))
