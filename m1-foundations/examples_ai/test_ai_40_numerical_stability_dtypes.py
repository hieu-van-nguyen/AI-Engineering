"""Numerical stability and dtypes: precision, overflow, cancellation, logsumexp, nan/inf handling, allclose.

AI Examples 391-400.

Run with: pytest m1-foundations/examples_ai/test_ai_40_numerical_stability_dtypes.py -q
"""

import math

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


# AI Example 391: float32 vs float64 precision
def test_391_float32_vs_float64_precision() -> None:
    assert np.finfo(np.float32).eps == pytest.approx(1.1920929e-07)
    assert np.finfo(np.float64).eps == pytest.approx(2.220446049250313e-16)
    # 0.1 is not exactly representable; float32 has a much larger error
    err32 = abs(float(np.float32(0.1)) - 0.1)
    err64 = abs(float(np.float64(0.1)) - 0.1)
    assert err32 > 1e-10
    assert err64 < 1e-16
    # Adding 1 + 1e-8 changes nothing in float32 (below eps/2) but registers in float64
    assert np.float32(1.0) + np.float32(1e-8) == np.float32(1.0)
    assert np.float64(1.0) + np.float64(1e-8) != np.float64(1.0)


# AI Example 392: Integer overflow wraps around in int8 / uint8
def test_392_integer_overflow_wraparound() -> None:
    a = np.array([127], dtype=np.int8)
    b = np.array([1], dtype=np.int8)
    # Fixed-width integers wrap silently (two's complement): 127 + 1 -> -128
    assert (a + b)[0] == -128
    u = np.array([250], dtype=np.uint8)
    assert (u + np.array([10], dtype=np.uint8))[0] == 4  # (250 + 10) mod 256
    assert (np.array([0], dtype=np.uint8) - np.array([1], dtype=np.uint8))[0] == 255
    # Real use: uint8 image pixels must be widened before arithmetic
    pixels = np.array([200, 100], dtype=np.uint8)
    assert pixels.sum(dtype=np.int64) == 300
    assert pixels.astype(np.int64).sum() == 300
    assert np.iinfo(np.uint8).max == 255


# AI Example 393: float16 range limits
def test_393_float16_range_limits() -> None:
    info = np.finfo(np.float16)
    assert float(info.max) == 65504.0
    # Overflow to inf is silent unless we ask for warnings; np.errstate documents the intent
    with np.errstate(over="ignore"):
        big = np.float16(60000.0) * np.float16(2.0)
    assert np.isinf(big)
    with np.errstate(over="raise"), pytest.raises(FloatingPointError):
        np.float16(60000.0) * np.float16(2.0)
    # Underflow: tiny values flush toward 0 (smallest subnormal is ~6e-8)
    assert np.float16(1e-9) == 0.0
    # This is why mixed-precision training uses loss scaling
    assert float(np.float16(1e-4)) != 0.0


# AI Example 394: Catastrophic cancellation
def naive_diff(x: float) -> float:
    """sqrt(x+1) - sqrt(x): subtracts two nearly equal numbers for large x."""
    return math.sqrt(x + 1.0) - math.sqrt(x)


def stable_diff(x: float) -> float:
    """Algebraically identical form 1/(sqrt(x+1)+sqrt(x)) avoids the subtraction."""
    return 1.0 / (math.sqrt(x + 1.0) + math.sqrt(x))


def test_394_catastrophic_cancellation() -> None:
    x = 1e15
    exact = 1.0 / (2.0 * math.sqrt(x))  # first-order expansion, accurate to ~1e-8 relative here
    assert stable_diff(x) == pytest.approx(exact, rel=1e-8)
    # The naive version loses most significant digits
    assert abs(naive_diff(x) - exact) / exact > 1e-3
    # Classic: (1 + 1e-16) - 1 is 0 even though the true answer is 1e-16
    assert (1.0 + 1e-16) - 1.0 == 0.0


# AI Example 395: Summation order and math.fsum
def left_to_right_sum(values: list[float]) -> float:
    """Naive accumulation: every addition rounds to the nearest float."""
    total = 0.0
    for v in values:
        total += v
    return total


def test_395_summation_order_and_fsum() -> None:
    values = [1e16, 1.0, -1e16, 1.0]
    # Plain left-to-right accumulation loses the first 1.0 (absorbed by 1e16).
    # (Explicit loop on purpose: builtin sum() on floats is compensated since Python 3.12.)
    assert left_to_right_sum(values) == 1.0
    assert math.fsum(values) == 2.0  # fsum tracks exact partial sums
    # Order changes the float result: same numbers, different answer
    assert left_to_right_sum(sorted(values)) != math.fsum(values)
    # np.sum uses pairwise summation, which is much more accurate than a naive float32 loop
    rng = np.random.default_rng(0)
    data = rng.random(100_000).astype(np.float32)
    exact = math.fsum(data.astype(np.float64).tolist())
    naive = np.float32(0.0)
    for v in data[:20_000]:  # capped loop
        naive += v
    exact_20k = math.fsum(data[:20_000].astype(np.float64).tolist())
    assert abs(float(data.sum()) - exact) / exact < 1e-5
    assert abs(float(naive) - exact_20k) > abs(float(data[:20_000].sum()) - exact_20k)


# AI Example 396: log of tiny numbers and logsumexp
def logsumexp(x: FloatArray) -> float:
    """log(sum(exp(x))) computed stably by factoring out the max."""
    m = float(x.max())
    return m + math.log(float(np.exp(x - m).sum()))


def test_396_log_tiny_numbers_and_logsumexp() -> None:
    # Multiplying many small probabilities underflows to 0, so log(prod) == -inf ...
    probs = np.full(400, 1e-3)
    assert np.prod(probs) == 0.0
    with np.errstate(divide="ignore"):
        assert np.log(np.prod(probs)) == -np.inf
    # ... while the sum of logs is perfectly fine (why we work with log-likelihoods)
    assert np.sum(np.log(probs)) == pytest.approx(400 * math.log(1e-3))
    # Naive exp overflows for large logits; logsumexp does not
    logits = np.array([1000.0, 1000.0])
    with np.errstate(over="ignore"):
        assert np.isinf(np.exp(logits).sum())
    assert logsumexp(logits) == pytest.approx(1000.0 + math.log(2.0))
    # Agrees with the naive formula where the naive formula is safe
    small = np.array([0.1, 0.2, 0.3])
    assert logsumexp(small) == pytest.approx(math.log(np.exp(small).sum()))


# AI Example 397: Detecting nan / inf with np.isfinite
def test_397_nan_inf_detection_with_isfinite() -> None:
    x = np.array([1.0, np.nan, np.inf, -np.inf, 0.0])
    np.testing.assert_array_equal(np.isfinite(x), [True, False, False, False, True])
    np.testing.assert_array_equal(np.isnan(x), [False, True, False, False, False])
    np.testing.assert_array_equal(np.isinf(x), [False, False, True, True, False])
    assert not np.all(np.isfinite(x))  # typical guard on a loss/gradient tensor
    assert np.nan != np.nan  # nan never equals itself, so == can't detect it
    # Silent propagation: one nan poisons the whole reduction
    assert np.isnan(x.sum())
    assert np.nansum(x[np.isfinite(x)]) == 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        assert np.isnan(np.array([0.0]) / np.array([0.0]))[0]
        assert np.isinf(np.array([1.0]) / np.array([0.0]))[0]


# AI Example 398: np.nan_to_num cleans up non-finite values
def test_398_nan_to_num() -> None:
    x = np.array([1.0, np.nan, np.inf, -np.inf])
    cleaned = np.nan_to_num(x)  # defaults: nan -> 0, +-inf -> largest/smallest finite float
    assert cleaned[1] == 0.0
    assert cleaned[2] == np.finfo(np.float64).max
    assert cleaned[3] == np.finfo(np.float64).min
    custom = np.nan_to_num(x, nan=-1.0, posinf=10.0, neginf=-10.0)
    np.testing.assert_array_equal(custom, [1.0, -1.0, 10.0, -10.0])
    assert np.all(np.isfinite(custom))
    # The original is untouched (copy=True by default)
    assert np.isnan(x[1])


# AI Example 399: Comparing floats with allclose, rtol and atol
def test_399_allclose_rtol_atol() -> None:
    assert 0.1 + 0.2 != 0.3  # exact equality is the wrong tool for floats
    assert np.allclose(0.1 + 0.2, 0.3)
    # allclose(a, b): |a - b| <= atol + rtol * |b|  (note: asymmetric in b)
    assert np.allclose(1000.0, 1000.005, rtol=1e-5, atol=0.0)  # tolerance 0.01
    assert not np.allclose(1000.0, 1000.05, rtol=1e-5, atol=0.0)
    # Near zero, rtol alone is useless -> atol rescues it
    assert not np.allclose(0.0, 1e-9, rtol=1e-5, atol=0.0)
    assert np.allclose(0.0, 1e-9, rtol=1e-5, atol=1e-8)
    # nan is only "close" to nan on request
    assert not np.allclose(np.nan, np.nan)
    assert np.allclose(np.nan, np.nan, equal_nan=True)
    np.testing.assert_allclose(np.array([1.0, 2.0]), np.array([1.0 + 1e-9, 2.0]), rtol=1e-7)


# AI Example 400: Mixed-precision cast loses information
def test_400_mixed_precision_cast_loses_information() -> None:
    rng = np.random.default_rng(0)
    w64 = rng.normal(size=1000)
    w32 = w64.astype(np.float32)
    w16 = w64.astype(np.float16)
    err32 = np.abs(w32.astype(np.float64) - w64).max()
    err16 = np.abs(w16.astype(np.float64) - w64).max()
    assert 0 < err32 < 1e-6  # float32 keeps ~7 digits
    assert err16 > err32  # float16 keeps only ~3 digits
    assert err16 < 5e-3 * np.abs(w64).max() * 2
    # The cast is not reversible: float64 -> float16 -> float64 does not round trip
    assert not np.array_equal(w16.astype(np.float64), w64)
    # But values that are exactly representable (small dyadic rationals) survive
    exact = np.array([0.5, 0.25, 1.0, -2.0])
    np.testing.assert_array_equal(exact.astype(np.float16).astype(np.float64), exact)
    # Accumulating in float16 stalls: 2048 + 1 == 2048 in half precision
    assert np.float16(2048.0) + np.float16(1.0) == np.float16(2048.0)
