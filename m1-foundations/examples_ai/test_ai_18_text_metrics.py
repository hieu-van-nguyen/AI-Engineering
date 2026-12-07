"""Text evaluation metrics for NLP/LLM work: EM, F1, edit distance, ROUGE, BLEU, perplexity.

AI Examples 171-180.

Run with: pytest m1-foundations/examples_ai/test_ai_18_text_metrics.py -q
"""

import math
import re
import string
from collections import Counter
from collections.abc import Mapping, Sequence

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 171: Exact match with SQuAD-style answer normalisation
def normalize_answer(text: str) -> str:
    """Lowercase, drop punctuation and articles, collapse whitespace."""
    text = text.lower()
    text = "".join(ch for ch in text if ch not in string.punctuation)
    text = re.sub(r"\b(a|an|the)\b", " ", text)
    return " ".join(text.split())


def exact_match(prediction: str, gold: str) -> bool:
    return normalize_answer(prediction) == normalize_answer(gold)


def test_171_exact_match_with_normalisation() -> None:
    assert exact_match("The Eiffel Tower!", "eiffel tower")
    assert exact_match("  an apple ", "Apple")
    assert not exact_match("Eiffel Towers", "eiffel tower")  # no stemming: still strict
    assert normalize_answer("A, B. C?") == "b c"  # 'a' is dropped as an article


# AI Example 172: Token-level F1 as used in QA evaluation
def token_f1(prediction: str, gold: str) -> float:
    pred = normalize_answer(prediction).split()
    ref = normalize_answer(gold).split()
    if not pred and not ref:
        return 1.0
    common = sum((Counter(pred) & Counter(ref)).values())  # multiset intersection
    if common == 0:
        return 0.0
    precision = common / len(pred)
    recall = common / len(ref)
    return 2 * precision * recall / (precision + recall)


def test_172_token_level_f1() -> None:
    # pred tokens [cat, sat], gold tokens [cat, sat, down]: P=1, R=2/3 -> F1=0.8
    assert token_f1("the cat sat", "cat sat down") == pytest.approx(0.8)
    assert token_f1("paris", "Paris") == 1.0
    assert token_f1("dog", "cat") == 0.0
    assert token_f1("", "") == 1.0
    # F1 gives partial credit where exact match would give zero
    assert not exact_match("the cat sat", "cat sat down")


# AI Example 173: Levenshtein edit distance by dynamic programming
def levenshtein(a: str, b: str) -> int:
    """Minimum single-character insertions, deletions and substitutions turning a into b."""
    prev = list(range(len(b) + 1))  # distance from empty prefix of a to each prefix of b
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = curr
    return prev[-1]


def test_173_levenshtein_distance() -> None:
    assert levenshtein("kitten", "sitting") == 3
    assert levenshtein("", "abc") == 3
    assert levenshtein("abc", "") == 3
    assert levenshtein("same", "same") == 0
    # Metric properties: symmetry and the triangle inequality
    assert levenshtein("flaw", "lawn") == levenshtein("lawn", "flaw")
    assert levenshtein("flaw", "lawn") <= levenshtein("flaw", "claw") + levenshtein("claw", "lawn")


# AI Example 174: Normalised similarity in [0, 1] from edit distance
def edit_similarity(a: str, b: str) -> float:
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0  # two empty strings are identical
    return 1.0 - levenshtein(a, b) / longest


def test_174_normalised_similarity() -> None:
    assert edit_similarity("kitten", "sitting") == pytest.approx(1 - 3 / 7)
    assert edit_similarity("abc", "abc") == 1.0
    assert edit_similarity("abc", "xyz") == 0.0
    assert edit_similarity("", "") == 1.0
    # Useful for fuzzy-matching a model's answer against a gold label
    assert edit_similarity("colour", "color") > 0.8


# AI Example 175: ROUGE-1 style unigram overlap
def rouge1(candidate: str, reference: str) -> tuple[float, float, float]:
    """Return (precision, recall, f1) of clipped unigram overlap."""
    cand = Counter(candidate.lower().split())
    ref = Counter(reference.lower().split())
    overlap = sum((cand & ref).values())  # clipped: a word counts at most as often as in ref
    if overlap == 0:
        return 0.0, 0.0, 0.0
    precision = overlap / sum(cand.values())
    recall = overlap / sum(ref.values())
    return precision, recall, 2 * precision * recall / (precision + recall)


def test_175_rouge1_unigram_overlap() -> None:
    p, r, f = rouge1("the cat is on the mat", "the cat sat on the mat")
    assert (p, r, f) == pytest.approx((5 / 6, 5 / 6, 5 / 6))
    # Repetition cannot inflate the score: 'the' is clipped at the reference count
    p2, r2, _ = rouge1("the the the", "the cat")
    assert p2 == pytest.approx(1 / 3)
    assert r2 == pytest.approx(1 / 2)
    assert rouge1("alpha", "beta") == (0.0, 0.0, 0.0)


# AI Example 176: BLEU-like clipped n-gram precision with brevity penalty
def ngrams(tokens: list[str], n: int) -> Counter[tuple[str, ...]]:
    return Counter(zip(*(tokens[i:] for i in range(n)), strict=False))


def clipped_precision(candidate: list[str], reference: list[str], n: int) -> float:
    cand = ngrams(candidate, n)
    total = sum(cand.values())
    if total == 0:
        return 0.0
    ref = ngrams(reference, n)
    return sum(min(count, ref[gram]) for gram, count in cand.items()) / total


def bleu(candidate: str, reference: str, max_n: int = 2) -> float:
    cand, ref = candidate.lower().split(), reference.lower().split()
    precisions = [clipped_precision(cand, ref, n) for n in range(1, max_n + 1)]
    if not cand or min(precisions) == 0.0:
        return 0.0  # geometric mean is zero (and log(0) would be -inf)
    brevity = 1.0 if len(cand) >= len(ref) else math.exp(1 - len(ref) / len(cand))
    return brevity * math.exp(sum(math.log(p) for p in precisions) / max_n)


def test_176_bleu_clipped_precision_and_brevity() -> None:
    ref = "the cat is on the mat".split()
    # Classic degenerate case: 7 x 'the' would score 7/7 without clipping
    assert clipped_precision(["the"] * 7, ref, 1) == pytest.approx(2 / 7)
    assert bleu("the cat sat on the mat", "the cat sat on the mat") == pytest.approx(1.0)
    # Perfect precision but only 2 of 6 words: brevity penalty exp(1 - 6/2) = exp(-2)
    assert bleu("the cat", "the cat sat on the mat") == pytest.approx(math.exp(-2))
    assert bleu("", "the cat") == 0.0
    assert bleu("dog", "cat") == 0.0


# AI Example 177: Perplexity from token log-probabilities
def perplexity(logprobs: Sequence[float] | NDArray[np.float64]) -> float:
    """exp of the average negative log-likelihood per token (lower is better)."""
    arr = np.asarray(logprobs, dtype=np.float64)
    if arr.size == 0:
        raise ValueError("need at least one log-prob")
    return float(np.exp(-arr.mean()))


def test_177_perplexity_from_logprobs() -> None:
    vocab = 4
    uniform = np.full(10, np.log(1 / vocab))
    # A model guessing uniformly over V tokens has perplexity exactly V
    assert perplexity(uniform) == pytest.approx(vocab)
    confident = np.full(10, np.log(0.9))
    assert perplexity(confident) == pytest.approx(1 / 0.9)
    assert perplexity(confident) < perplexity(uniform)
    assert perplexity([0.0]) == 1.0  # probability 1 -> perfectly predicted
    with pytest.raises(ValueError, match="at least one"):
        perplexity([])


# AI Example 178: Accuracy with a label mapping for free-text predictions
def accuracy(predictions: Sequence[str], golds: Sequence[int], mapping: Mapping[str, int]) -> float:
    """Map model strings to class ids (unknown strings -> -1, always wrong), then compare."""
    if len(predictions) != len(golds):
        raise ValueError("predictions and golds must have the same length")
    if not golds:
        raise ValueError("empty evaluation set")
    mapped = np.array([mapping.get(p.strip().lower(), -1) for p in predictions])
    return float(np.mean(mapped == np.array(golds)))


def test_178_accuracy_with_label_mapping() -> None:
    mapping = {"positive": 1, "pos": 1, "negative": 0, "neg": 0}
    preds = ["Positive", "neg", "POS", "no idea"]
    golds = [1, 0, 0, 1]
    # mapped = [1, 0, 1, -1] -> 2 of 4 correct; unparseable output counts as a miss
    assert accuracy(preds, golds, mapping) == 0.5
    assert accuracy(["pos"], [1], mapping) == 1.0
    with pytest.raises(ValueError, match="same length"):
        accuracy(["pos"], [1, 0], mapping)


# AI Example 179: Jaccard similarity of token sets
def jaccard(a: str, b: str) -> float:
    sa, sb = set(a.lower().split()), set(b.lower().split())
    if not sa and not sb:
        return 1.0
    return len(sa & sb) / len(sa | sb)


def test_179_jaccard_similarity() -> None:
    assert jaccard("a b c", "b c d") == pytest.approx(2 / 4)
    assert jaccard("a b", "A B") == 1.0  # case-insensitive here
    assert jaccard("a", "b") == 0.0
    assert jaccard("", "") == 1.0
    # Symmetric and bounded; word order and repeats are ignored (a bag-of-words view)
    assert jaccard("x y y", "y x") == 1.0
    assert jaccard("a b c", "c d") == jaccard("c d", "a b c")


# AI Example 180: Longest common subsequence (the basis of ROUGE-L)
def lcs_length(a: Sequence[str], b: Sequence[str]) -> int:
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a, start=1):
        for j, y in enumerate(b, start=1):
            table[i][j] = table[i - 1][j - 1] + 1 if x == y else max(table[i - 1][j], table[i][j - 1])
    return table[-1][-1]


def test_180_longest_common_subsequence() -> None:
    assert lcs_length("ABCBDAB", "BDCABA") == 4  # textbook example
    ref = "the cat sat on the mat".split()
    cand = "the cat on the mat".split()
    assert lcs_length(ref, cand) == 5  # candidate is a subsequence of the reference
    # ROUGE-L F1 from LCS: P = 5/5, R = 5/6
    p, r = 5 / len(cand), 5 / len(ref)
    assert 2 * p * r / (p + r) == pytest.approx(10 / 11)
    assert lcs_length([], ref) == 0
    assert lcs_length(ref, ref[::-1]) <= len(ref)
