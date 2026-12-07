"""Bag-of-words and TF-IDF text features: AI Examples 121-130.

Topics: bag-of-words matrices, n-grams, document frequency, the smoothed idf
formula, tf-idf in numpy, l2 normalisation, cosine similarity between documents,
top terms per document, sparse dict-of-counts vectors and the effect of stopwords.

Run with:  pytest m1-foundations/examples_ai/test_ai_13_bow_tfidf.py -q
"""

import math
from collections import Counter

import numpy as np
import pytest

DOCS: list[list[str]] = [
    "the cat sat on the mat".split(),
    "the dog sat on the log".split(),
    "the cat saw the dog".split(),
    "stocks fell sharply today".split(),
]


# AI Example 121: bag-of-words matrix
def bow_matrix(docs: list[list[str]]) -> tuple[list[str], np.ndarray]:
    vocab = sorted({tok for doc in docs for tok in doc})
    index = {t: i for i, t in enumerate(vocab)}
    mat = np.zeros((len(docs), len(vocab)), dtype=np.int64)
    for row, doc in enumerate(docs):
        for tok in doc:
            mat[row, index[tok]] += 1
    return vocab, mat


def test_121_bag_of_words_matrix() -> None:
    vocab, mat = bow_matrix(DOCS)
    assert mat.shape == (4, len(vocab))
    assert mat.sum(axis=1).tolist() == [len(d) for d in DOCS]  # row sum = document length
    assert mat[0, vocab.index("the")] == 2  # counts, not just presence
    assert mat[3, vocab.index("the")] == 0
    # Word order is thrown away: shuffled text gives an identical row.
    _, shuffled = bow_matrix([list(reversed(DOCS[0]))])
    np.testing.assert_array_equal(shuffled[0], bow_matrix([DOCS[0]])[1][0])


# AI Example 122: n-grams
def ngrams(tokens: list[str], n: int) -> list[tuple[str, ...]]:
    return [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def test_122_ngrams() -> None:
    toks = "new york city hall".split()
    assert ngrams(toks, 1) == [("new",), ("york",), ("city",), ("hall",)]
    assert ngrams(toks, 2) == [("new", "york"), ("york", "city"), ("city", "hall")]
    assert len(ngrams(toks, 3)) == len(toks) - 3 + 1
    assert ngrams(toks, 5) == []  # n larger than the text yields nothing
    # Bigrams keep a little word order, e.g. "new york" stays together.


# AI Example 123: document frequency
def document_frequency(docs: list[list[str]]) -> Counter[str]:
    df: Counter[str] = Counter()
    for doc in docs:
        df.update(set(doc))  # set(): a word counts once per document, however often it appears
    return df


def test_123_document_frequency() -> None:
    df = document_frequency(DOCS)
    assert df["the"] == 3  # appears in 3 docs even though doc 0 has it twice
    assert df["cat"] == 2
    assert df["stocks"] == 1
    assert all(1 <= v <= len(DOCS) for v in df.values())


# AI Example 124: the idf formula
def idf(n_docs: int, df: int) -> float:
    # Smoothed idf: ln((1 + N) / (1 + df)) + 1. The +1 terms avoid division by zero for
    # unseen words, and the trailing +1 keeps words in every document from getting weight 0.
    return math.log((1 + n_docs) / (1 + df)) + 1.0


def test_124_idf_formula() -> None:
    n = 4
    assert idf(n, n) == pytest.approx(1.0)  # in every doc -> minimal weight
    assert idf(n, 1) == pytest.approx(math.log(5 / 2) + 1)
    values = [idf(n, df) for df in range(0, n + 1)]
    assert values == sorted(values, reverse=True)  # rarer terms weigh more
    assert len(set(values)) == len(values)
    assert all(v >= 1.0 for v in values)


# AI Example 125: tf-idf with numpy
def tfidf_matrix(docs: list[list[str]]) -> tuple[list[str], np.ndarray]:
    vocab, tf = bow_matrix(docs)
    df = document_frequency(docs)
    idf_vec = np.array([idf(len(docs), df[t]) for t in vocab])
    return vocab, tf * idf_vec  # broadcasting: (docs, vocab) * (vocab,)


def test_125_tfidf_with_numpy() -> None:
    vocab, x = tfidf_matrix(DOCS)
    assert x.shape == (4, len(vocab))
    assert x.dtype == np.float64
    _, tf = bow_matrix(DOCS)
    assert np.all((x > 0) == (tf > 0))  # zero counts stay zero, present words stay positive
    j = vocab.index("stocks")
    np.testing.assert_allclose(x[3, j], 1 * idf(4, 1))
    j = vocab.index("the")
    np.testing.assert_allclose(x[0, j], 2 * idf(4, 3))  # tf of 2 times a small idf


# AI Example 126: l2 normalisation
def l2_normalize(x: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    safe = np.where(norms == 0.0, 1.0, norms)  # empty documents stay all-zero, no 0/0 warning
    return x / safe


def test_126_l2_normalisation() -> None:
    _, x = tfidf_matrix(DOCS)
    n = l2_normalize(x)
    np.testing.assert_allclose(np.linalg.norm(n, axis=1), np.ones(4))
    # Direction is preserved: only the length changes, so long documents don't dominate.
    np.testing.assert_allclose(n[0] / n[0].max(), x[0] / x[0].max())
    zero = l2_normalize(np.zeros((1, 3)))
    np.testing.assert_array_equal(zero, np.zeros((1, 3)))


# AI Example 127: cosine similarity between documents
def doc_similarity(docs: list[list[str]]) -> np.ndarray:
    _, x = tfidf_matrix(docs)
    n = l2_normalize(x)
    return n @ n.T  # dot product of unit vectors = cosine


def test_127_cosine_similarity_between_docs() -> None:
    sim = doc_similarity(DOCS)
    assert sim.shape == (4, 4)
    np.testing.assert_allclose(np.diag(sim), np.ones(4))
    np.testing.assert_allclose(sim, sim.T)
    assert sim[0, 1] > 0.3  # cat/dog sentences share "the", "sat", "on"
    assert sim[0, 1] > sim[0, 3]
    np.testing.assert_allclose(sim[0, 3], 0.0, atol=1e-12)  # no shared words -> orthogonal
    assert sim.min() >= -1e-12 and sim.max() <= 1 + 1e-12  # tf-idf is non-negative: cosine in [0, 1]


# AI Example 128: top terms per document
def top_terms(row: np.ndarray, vocab: list[str], k: int) -> list[str]:
    # Sort by (-weight, term) so ties are resolved alphabetically and the output is stable.
    order = sorted(range(len(vocab)), key=lambda j: (-round(float(row[j]), 12), vocab[j]))
    return [vocab[j] for j in order[:k]]


def test_128_top_terms_per_document() -> None:
    vocab, x = tfidf_matrix(DOCS)
    assert top_terms(x[0], vocab, 3) == ["the", "mat", "cat"]
    # In doc 3 every word has equal weight, so alphabetical order decides.
    assert top_terms(x[3], vocab, 2) == ["fell", "sharply"]
    # Without stopword removal the frequent word "the" can still win on raw tf: see example 130.
    assert len(top_terms(x[1], vocab, 100)) == len(vocab)


# AI Example 129: sparse dict-of-counts representation
def sparse_counts(tokens: list[str]) -> dict[str, int]:
    return dict(Counter(tokens))


def sparse_dot(a: dict[str, int], b: dict[str, int]) -> int:
    small, large = (a, b) if len(a) <= len(b) else (b, a)
    return sum(v * large.get(k, 0) for k, v in small.items())  # iterate only over the smaller dict


def test_129_sparse_dict_of_counts() -> None:
    a, b = sparse_counts(DOCS[0]), sparse_counts(DOCS[1])
    assert a == {"the": 2, "cat": 1, "sat": 1, "on": 1, "mat": 1}
    vocab, mat = bow_matrix(DOCS)
    assert sparse_dot(a, b) == int(mat[0] @ mat[1])  # same answer as the dense version
    assert sparse_dot(a, {}) == 0
    # Only non-zero entries are stored: the dict is far smaller than a dense row.
    assert len(a) < len(vocab)
    assert all(v > 0 for v in a.values())


# AI Example 130: effect of stopwords on tf-idf
STOPWORDS = frozenset({"the", "on", "a"})


def remove_stopwords(docs: list[list[str]]) -> list[list[str]]:
    return [[t for t in doc if t not in STOPWORDS] for doc in docs]


def test_130_stopwords_effect() -> None:
    with_sw = doc_similarity(DOCS)
    clean = remove_stopwords(DOCS)
    without_sw = doc_similarity(clean)
    assert clean[0] == ["cat", "sat", "mat"]
    # Filler words make unrelated sentences look more alike; removing them lowers that overlap.
    assert without_sw[0, 1] < with_sw[0, 1]
    # Docs 0 and 1 still share "sat", so they stay related.
    assert without_sw[0, 1] > 0
    vocab_all, _ = bow_matrix(DOCS)
    vocab_clean, _ = bow_matrix(clean)
    assert len(vocab_clean) == len(vocab_all) - 2  # "the" and "on" disappear ("a" never occurred)
