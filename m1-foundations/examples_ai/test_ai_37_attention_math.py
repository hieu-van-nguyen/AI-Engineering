"""Attention math from scratch: softmax, masks, multi-head reshaping, cross-attention, scaling.

AI Examples 361-370.

Run with: pytest m1-foundations/examples_ai/test_ai_37_attention_math.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]


def softmax(x: FloatArray, axis: int = -1) -> FloatArray:
    """Numerically stable softmax (subtract the max before exponentiating)."""
    shifted = x - x.max(axis=axis, keepdims=True)
    e = np.exp(shifted)
    return e / e.sum(axis=axis, keepdims=True)


def attention(
    q: FloatArray, k: FloatArray, v: FloatArray, mask: BoolArray | None = None
) -> tuple[FloatArray, FloatArray]:
    """Scaled dot-product attention. mask is True where attending is ALLOWED.

    Shapes: q (..., Tq, d), k (..., Tk, d), v (..., Tk, dv) -> out (..., Tq, dv), weights (..., Tq, Tk).
    """
    d = q.shape[-1]
    scores = q @ np.swapaxes(k, -1, -2) / np.sqrt(d)
    if mask is not None:
        scores = np.where(mask, scores, -1e9)  # large negative -> ~0 after softmax
    weights = softmax(scores, axis=-1)
    return weights @ v, weights


# AI Example 361: Scaled dot-product attention from scratch
def test_361_scaled_dot_product_attention_from_scratch() -> None:
    q = np.array([[1.0, 0.0]])
    k = np.array([[1.0, 0.0], [0.0, 1.0]])
    v = np.array([[10.0, 0.0], [0.0, 20.0]])
    out, w = attention(q, k, v)
    # Hand computation: scores = [1, 0] / sqrt(2)
    s = np.array([1.0, 0.0]) / np.sqrt(2.0)
    expected_w = np.exp(s) / np.exp(s).sum()
    np.testing.assert_allclose(w[0], expected_w)
    # Output is the weighted average of the value rows
    np.testing.assert_allclose(out[0], expected_w @ v)
    assert w[0, 0] > w[0, 1]  # query matches key 0 better


# AI Example 362: Each softmax row sums to 1
def test_362_softmax_rows_sum_to_one() -> None:
    rng = np.random.default_rng(0)
    scores = rng.normal(size=(2, 5, 7)) * 50  # huge logits: naive exp would overflow
    p = softmax(scores)
    np.testing.assert_allclose(p.sum(axis=-1), 1.0)
    assert np.all(p >= 0)
    # Stable softmax is shift invariant
    np.testing.assert_allclose(softmax(scores + 1000.0), p)


# AI Example 363: Causal mask zeroes attention to future tokens
def causal_mask(t: int) -> BoolArray:
    """Lower-triangular mask: position i may attend to j <= i (decoder-only LMs like GPT)."""
    return np.tril(np.ones((t, t), dtype=bool))


def test_363_causal_mask_zeroes_future_weights() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(size=(5, 4))
    _, w = attention(x, x, x, mask=causal_mask(5))
    np.testing.assert_allclose(np.triu(w, k=1), 0.0, atol=1e-12)  # strictly-upper part is zero
    np.testing.assert_allclose(w.sum(axis=-1), 1.0)
    assert w[0, 0] == pytest.approx(1.0)  # first token can only see itself


# AI Example 364: Padding mask ignores pad positions
def test_364_padding_mask_ignores_pad_positions() -> None:
    rng = np.random.default_rng(2)
    q = rng.normal(size=(1, 4, 3))
    k = rng.normal(size=(1, 4, 3))
    v = rng.normal(size=(1, 4, 3))
    lengths = np.array([2])  # only the first 2 key positions are real tokens
    pad_mask = (np.arange(4)[None, :] < lengths[:, None])[:, None, :]  # (B, 1, Tk)
    out, w = attention(q, k, v, mask=pad_mask)
    np.testing.assert_allclose(w[..., 2:], 0.0, atol=1e-12)
    np.testing.assert_allclose(w.sum(axis=-1), 1.0)
    # Output equals attention over only the real tokens (padding content is irrelevant)
    out_trim, _ = attention(q, k[:, :2], v[:, :2])
    np.testing.assert_allclose(out, out_trim)


# AI Example 365: Identity Q = K gives self-focus
def test_365_identity_q_equals_k_self_focus() -> None:
    # Orthogonal one-hot tokens, scaled so self-similarity dominates
    x = 5.0 * np.eye(4)
    out, w = attention(x, x, x)
    # Each token attends mostly to itself: the diagonal is the row maximum
    np.testing.assert_array_equal(w.argmax(axis=-1), np.arange(4))
    assert np.all(np.diag(w) > 0.9)
    np.testing.assert_allclose(out.argmax(axis=-1), np.arange(4))


# AI Example 366: Single-head shapes (batch, seq, dim)
def test_366_single_head_shapes() -> None:
    rng = np.random.default_rng(3)
    batch, seq, dim = 2, 6, 8
    x = rng.normal(size=(batch, seq, dim))
    w_q, w_k, w_v = (rng.normal(size=(dim, dim)) for _ in range(3))
    out, w = attention(x @ w_q, x @ w_k, x @ w_v)
    assert out.shape == (batch, seq, dim)
    assert w.shape == (batch, seq, seq)  # one (seq x seq) map per batch item
    np.testing.assert_allclose(w.sum(axis=-1), 1.0)


# AI Example 367: Multi-head split/merge reshape round trip
def split_heads(x: FloatArray, n_heads: int) -> FloatArray:
    """(B, T, D) -> (B, H, T, D/H): each head gets a contiguous slice of the feature dim."""
    b, t, d = x.shape
    return x.reshape(b, t, n_heads, d // n_heads).transpose(0, 2, 1, 3)


def merge_heads(x: FloatArray) -> FloatArray:
    """(B, H, T, Dh) -> (B, T, H*Dh): inverse of split_heads."""
    b, h, t, dh = x.shape
    return x.transpose(0, 2, 1, 3).reshape(b, t, h * dh)


def test_367_multi_head_split_merge_round_trip() -> None:
    x = np.arange(2 * 5 * 12, dtype=np.float64).reshape(2, 5, 12)
    heads = split_heads(x, n_heads=3)
    assert heads.shape == (2, 3, 5, 4)
    # Head 1 holds features 4..7 of every token
    np.testing.assert_array_equal(heads[:, 1], x[:, :, 4:8])
    np.testing.assert_array_equal(merge_heads(heads), x)
    # Attention runs per head on the extra axis
    out, w = attention(heads, heads, heads)
    assert out.shape == heads.shape
    assert w.shape == (2, 3, 5, 5)


# AI Example 368: Cross-attention shapes (queries from decoder, keys/values from encoder)
def test_368_cross_attention_shapes() -> None:
    rng = np.random.default_rng(4)
    decoder = rng.normal(size=(2, 3, 8))  # target length 3
    encoder = rng.normal(size=(2, 7, 8))  # source length 7
    out, w = attention(decoder, encoder, encoder)
    assert out.shape == (2, 3, 8)  # one output per query (decoder) position
    assert w.shape == (2, 3, 7)  # each decoder token distributes weight over source tokens
    np.testing.assert_allclose(w.sum(axis=-1), 1.0)


# AI Example 369: Permutation equivariance without positional information
def test_369_permutation_equivariance_without_positions() -> None:
    rng = np.random.default_rng(5)
    x = rng.normal(size=(6, 4))
    perm = rng.permutation(6)
    out, _ = attention(x, x, x)
    out_perm, _ = attention(x[perm], x[perm], x[perm])
    # Shuffling tokens just shuffles outputs: attention alone cannot see word order,
    # which is why transformers add positional encodings.
    np.testing.assert_allclose(out_perm, out[perm])


# AI Example 370: Scaling by sqrt(d) keeps score variance near 1
def test_370_sqrt_d_scaling_keeps_variance_near_one() -> None:
    rng = np.random.default_rng(6)
    d = 256
    q = rng.normal(size=(2000, d))
    k = rng.normal(size=(2000, d))
    raw = np.sum(q * k, axis=-1)  # dot products of independent unit-variance vectors
    scaled = raw / np.sqrt(d)
    assert raw.var() == pytest.approx(d, rel=0.15)  # variance grows linearly with d
    assert scaled.var() == pytest.approx(1.0, rel=0.15)
    # Unscaled scores saturate softmax (near one-hot); scaled ones stay spread out
    big = softmax(raw[:64][None, :]).max()
    small = softmax(scaled[:64][None, :]).max()
    assert big > small
