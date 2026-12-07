"""Transformer building blocks: positional encoding, layer norm, RMSNorm, residuals, embeddings, a tiny block.

AI Examples 371-380.

Run with: pytest m1-foundations/examples_ai/test_ai_38_positional_layernorm.py -q
"""

from dataclasses import dataclass

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


# AI Example 371: Sinusoidal positional encoding values and shape
def sinusoidal_encoding(seq_len: int, dim: int) -> FloatArray:
    """PE[pos, 2i] = sin(pos / 10000^(2i/dim)); PE[pos, 2i+1] = cos(same angle)."""
    pos = np.arange(seq_len)[:, None]
    i = np.arange(dim // 2)[None, :]
    angle = pos / np.power(10000.0, 2 * i / dim)
    pe = np.zeros((seq_len, dim))
    pe[:, 0::2] = np.sin(angle)
    pe[:, 1::2] = np.cos(angle)
    return pe


def test_371_sinusoidal_encoding_values_and_shape() -> None:
    pe = sinusoidal_encoding(10, 8)
    assert pe.shape == (10, 8)
    # Position 0: sin(0)=0 on even dims, cos(0)=1 on odd dims
    np.testing.assert_allclose(pe[0, 0::2], 0.0)
    np.testing.assert_allclose(pe[0, 1::2], 1.0)
    # Dimension pair 0 has the fastest frequency (angle == pos)
    assert pe[1, 0] == pytest.approx(np.sin(1.0))
    assert pe[1, 1] == pytest.approx(np.cos(1.0))
    assert np.all(np.abs(pe) <= 1.0)


# AI Example 372: Every position gets a unique encoding
def test_372_positions_are_unique() -> None:
    pe = sinusoidal_encoding(64, 16)
    # Pairwise distances between all position vectors
    diff = pe[:, None, :] - pe[None, :, :]
    dist = np.linalg.norm(diff, axis=-1)
    np.fill_diagonal(dist, np.inf)
    assert dist.min() > 1e-3  # no two positions collide, so the model can tell them apart


# AI Example 373: Relative offsets are a fixed rotation (sanity check)
def test_373_relative_offset_property() -> None:
    dim, k = 16, 3
    pe = sinusoidal_encoding(40, dim)
    freqs = 1.0 / np.power(10000.0, 2 * np.arange(dim // 2) / dim)
    # PE(pos+k) is a linear (rotation) function of PE(pos), independent of pos
    for pos in (0, 7, 20):
        for j, w in enumerate(freqs):
            c, s = np.cos(w * k), np.sin(w * k)
            sin_p, cos_p = pe[pos, 2 * j], pe[pos, 2 * j + 1]
            np.testing.assert_allclose(pe[pos + k, 2 * j], sin_p * c + cos_p * s, atol=1e-10)
            np.testing.assert_allclose(pe[pos + k, 2 * j + 1], cos_p * c - sin_p * s, atol=1e-10)
    # Consequently the dot product of two positions depends only on their offset
    dots = [pe[p] @ pe[p + k] for p in (0, 5, 17, 30)]
    np.testing.assert_allclose(dots, dots[0], atol=1e-10)


# AI Example 374: Layer norm forward gives per-token mean 0 and variance 1
def layer_norm(x: FloatArray, gamma: FloatArray, beta: FloatArray, eps: float = 1e-5) -> FloatArray:
    """Normalise over the LAST axis (features of each token independently)."""
    mean = x.mean(axis=-1, keepdims=True)
    var = x.var(axis=-1, keepdims=True)
    return gamma * (x - mean) / np.sqrt(var + eps) + beta


def test_374_layer_norm_per_token_mean_zero_var_one() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(loc=3.0, scale=5.0, size=(2, 6, 32))  # (batch, seq, dim)
    out = layer_norm(x, np.ones(32), np.zeros(32))
    assert out.shape == x.shape
    np.testing.assert_allclose(out.mean(axis=-1), 0.0, atol=1e-8)
    np.testing.assert_allclose(out.var(axis=-1), 1.0, atol=1e-3)


# AI Example 375: Layer norm vs batch norm normalise along different axes
def test_375_layer_norm_vs_batch_norm_axes() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(loc=2.0, scale=3.0, size=(8, 5))  # (batch, features)
    ln = layer_norm(x, np.ones(5), np.zeros(5))
    bn = (x - x.mean(axis=0)) / np.sqrt(x.var(axis=0) + 1e-5)
    # LN: each ROW (sample) is standardised; BN: each COLUMN (feature) is standardised
    np.testing.assert_allclose(ln.mean(axis=1), 0.0, atol=1e-8)
    np.testing.assert_allclose(bn.mean(axis=0), 0.0, atol=1e-8)
    # ...and the other axis is not standardised
    assert np.abs(ln.mean(axis=0)).max() > 1e-3
    assert np.abs(bn.mean(axis=1)).max() > 1e-3
    # LN does not depend on batch size: a lone sample gives the same result as inside a batch
    np.testing.assert_allclose(layer_norm(x[:1], np.ones(5), np.zeros(5)), ln[:1])


# AI Example 376: RMSNorm (used in LLaMA-style models)
def rms_norm(x: FloatArray, gain: FloatArray, eps: float = 1e-8) -> FloatArray:
    """Divide by the root-mean-square only: no mean subtraction, no bias."""
    rms = np.sqrt(np.mean(x**2, axis=-1, keepdims=True) + eps)
    return gain * x / rms


def test_376_rms_norm() -> None:
    rng = np.random.default_rng(2)
    x = rng.normal(loc=1.0, scale=2.0, size=(4, 16))
    out = rms_norm(x, np.ones(16))
    np.testing.assert_allclose(np.sqrt(np.mean(out**2, axis=-1)), 1.0, atol=1e-6)
    # Unlike LayerNorm the mean is NOT forced to zero
    assert np.abs(out.mean(axis=-1)).max() > 1e-2
    # Scale invariance: multiplying the input by a constant does not change the output
    np.testing.assert_allclose(rms_norm(10.0 * x, np.ones(16)), out, atol=1e-6)


# AI Example 377: Residual connection
def residual(x: FloatArray, f_weights: FloatArray) -> FloatArray:
    """y = x + f(x) with f a linear map; the skip path lets gradients/information bypass f."""
    return x + x @ f_weights


def test_377_residual_connection() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=(5, 4))
    # If the sub-layer outputs zero, the block is exactly the identity (easy to optimise)
    np.testing.assert_array_equal(residual(x, np.zeros((4, 4))), x)
    w = rng.normal(size=(4, 4)) * 0.1
    # Equivalent to a single matrix (I + W), so the Jacobian always contains an identity term
    np.testing.assert_allclose(residual(x, w), x @ (np.eye(4) + w))


# AI Example 378: Embedding lookup equals a one-hot matmul
def one_hot(ids: IntArray, vocab: int) -> FloatArray:
    out = np.zeros((*ids.shape, vocab))
    np.put_along_axis(out, ids[..., None], 1.0, axis=-1)
    return out


def test_378_embedding_lookup_equals_one_hot_matmul() -> None:
    rng = np.random.default_rng(4)
    vocab, dim = 10, 6
    table = rng.normal(size=(vocab, dim))
    ids = np.array([[1, 4, 4], [9, 0, 2]])
    lookup = table[ids]  # fancy indexing: cheap row gather
    matmul = one_hot(ids, vocab) @ table  # mathematically the same, but O(vocab) work per token
    assert lookup.shape == (2, 3, dim)
    np.testing.assert_allclose(lookup, matmul)


# AI Example 379: Weight tying shape check
def tied_logits(hidden: FloatArray, embedding: FloatArray) -> FloatArray:
    """Output projection re-uses the input embedding matrix transposed: (V, D) -> (D, V)."""
    return hidden @ embedding.T


def test_379_weight_tying_shape_check() -> None:
    rng = np.random.default_rng(5)
    vocab, dim = 50, 8
    embedding = rng.normal(size=(vocab, dim))
    hidden = rng.normal(size=(2, 4, dim))
    logits = tied_logits(hidden, embedding)
    assert logits.shape == (2, 4, vocab)
    # Logit for token v is the dot product of the hidden state with embedding row v
    np.testing.assert_allclose(logits[1, 2, 7], hidden[1, 2] @ embedding[7])
    # Tying halves the parameters spent on the vocabulary
    untied_params = embedding.size + (dim * vocab)
    assert embedding.size * 2 == untied_params


# AI Example 380: Tiny pre-LN transformer block keeps the input shape
@dataclass(frozen=True)
class BlockWeights:
    w_q: FloatArray
    w_k: FloatArray
    w_v: FloatArray
    w_o: FloatArray
    w_1: FloatArray
    w_2: FloatArray


def make_block_weights(dim: int, hidden: int, seed: int) -> BlockWeights:
    rng = np.random.default_rng(seed)
    s = 1.0 / np.sqrt(dim)
    return BlockWeights(
        w_q=rng.normal(0, s, (dim, dim)),
        w_k=rng.normal(0, s, (dim, dim)),
        w_v=rng.normal(0, s, (dim, dim)),
        w_o=rng.normal(0, s, (dim, dim)),
        w_1=rng.normal(0, s, (dim, hidden)),
        w_2=rng.normal(0, 1.0 / np.sqrt(hidden), (hidden, dim)),
    )


def gelu(x: FloatArray) -> FloatArray:
    return 0.5 * x * (1.0 + np.tanh(np.sqrt(2.0 / np.pi) * (x + 0.044715 * x**3)))


def transformer_block(x: FloatArray, w: BlockWeights) -> FloatArray:
    """x + CausalSelfAttention(LN(x)), then + MLP(LN(.)) -- both sublayers are residual."""
    dim = x.shape[-1]
    ones, zeros = np.ones(dim), np.zeros(dim)
    h = layer_norm(x, ones, zeros)
    q, k, v = h @ w.w_q, h @ w.w_k, h @ w.w_v
    scores = q @ np.swapaxes(k, -1, -2) / np.sqrt(dim)
    t = x.shape[-2]
    scores = np.where(np.tril(np.ones((t, t), dtype=bool)), scores, -1e9)
    e = np.exp(scores - scores.max(axis=-1, keepdims=True))
    attn = (e / e.sum(axis=-1, keepdims=True)) @ v
    x = x + attn @ w.w_o
    h = layer_norm(x, ones, zeros)
    return x + gelu(h @ w.w_1) @ w.w_2


def test_380_tiny_transformer_block_preserves_shape() -> None:
    rng = np.random.default_rng(7)
    weights = make_block_weights(dim=8, hidden=16, seed=0)
    x = rng.normal(size=(2, 5, 8))
    out = transformer_block(x, weights)
    assert out.shape == x.shape  # blocks can be stacked because shape is preserved
    assert np.all(np.isfinite(out))
    assert not np.allclose(out, x)  # the block actually transforms its input
    # Seeded weights -> deterministic
    np.testing.assert_array_equal(out, transformer_block(x, make_block_weights(8, 16, seed=0)))
    # Causality: editing the last token cannot change earlier positions' outputs
    x2 = x.copy()
    x2[:, -1] += 5.0
    out2 = transformer_block(x2, weights)
    np.testing.assert_allclose(out2[:, :-1], out[:, :-1])
    assert not np.allclose(out2[:, -1], out[:, -1])
