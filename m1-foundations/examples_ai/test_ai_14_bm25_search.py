"""Keyword search and BM25 ranking: AI Examples 131-140.

Topics: inverted indexes, boolean retrieval, BM25 term-frequency saturation and
length normalisation, a from-scratch BM25 scorer, top-k ranking, unseen query
terms, deterministic tie-breaking, retrieval metrics (precision@k, recall@k, MRR)
and BM25 versus tf-idf. BM25 is still the first-stage retriever in many RAG systems.

Run with:  pytest m1-foundations/examples_ai/test_ai_14_bm25_search.py -q
"""

import math
from collections import Counter

import numpy as np
import pytest

DOCS: list[list[str]] = [
    "the quick brown fox".split(),
    "the lazy dog sleeps".split(),
    "quick quick quick fox jumps".split(),
    "brown dog and brown fox".split(),
    "a lazy brown dog".split(),
]

type Index = dict[str, dict[int, int]]  # term -> {doc_id: term frequency}


# AI Example 131: inverted index build
def build_index(docs: list[list[str]]) -> Index:
    index: Index = {}
    for doc_id, doc in enumerate(docs):
        for term, tf in Counter(doc).items():
            index.setdefault(term, {})[doc_id] = tf
    return index


def test_131_build_inverted_index() -> None:
    index = build_index(DOCS)
    assert index["quick"] == {0: 1, 2: 3}  # postings: doc id -> term frequency
    assert index["brown"] == {0: 1, 3: 2, 4: 1}
    assert "zebra" not in index
    # Total postings weight equals the total number of tokens in the corpus.
    assert sum(tf for postings in index.values() for tf in postings.values()) == sum(len(d) for d in DOCS)


# AI Example 132: boolean AND / OR retrieval
def boolean_and(index: Index, terms: list[str]) -> list[int]:
    sets = [set(index.get(t, {})) for t in terms]
    return sorted(set.intersection(*sets)) if sets else []


def boolean_or(index: Index, terms: list[str]) -> list[int]:
    return sorted(set().union(*(index.get(t, {}).keys() for t in terms)))


def test_132_boolean_and_or() -> None:
    index = build_index(DOCS)
    assert boolean_and(index, ["brown", "fox"]) == [0, 3]
    assert boolean_or(index, ["quick", "lazy"]) == [0, 1, 2, 4]
    assert boolean_and(index, ["brown", "zebra"]) == []  # one missing term kills an AND
    # AND is always a subset of OR. Boolean retrieval has no ranking, only match / no match.
    assert set(boolean_and(index, ["brown", "dog"])) <= set(boolean_or(index, ["brown", "dog"]))


# AI Example 133: tf saturation in BM25
def bm25_tf_component(tf: float, k1: float = 1.5, b: float = 0.0, dl_ratio: float = 1.0) -> float:
    norm = k1 * (1 - b + b * dl_ratio)
    return tf * (k1 + 1) / (tf + norm)


def test_133_tf_saturation() -> None:
    k1 = 1.5
    values = [bm25_tf_component(tf, k1) for tf in range(1, 50)]
    assert values == sorted(values)  # more occurrences never hurt
    assert max(values) < k1 + 1  # but the score is capped by k1 + 1
    gains = np.diff(values)
    assert np.all(np.diff(gains) < 0)  # strictly diminishing returns
    # Raw tf-idf would reward 100 repeats 100 times more than 1 occurrence; BM25 does not.
    assert bm25_tf_component(100, k1) / bm25_tf_component(1, k1) < k1 + 1  # under 2.5x, not 100x
    assert bm25_tf_component(1, k1) == pytest.approx(1.0)  # with b=0 and tf=1 the component is exactly 1


# AI Example 134: length normalisation
def test_134_length_normalisation() -> None:
    tf, k1 = 2, 1.5
    short = bm25_tf_component(tf, k1, b=0.75, dl_ratio=0.5)  # half the average length
    average = bm25_tf_component(tf, k1, b=0.75, dl_ratio=1.0)
    long = bm25_tf_component(tf, k1, b=0.75, dl_ratio=2.0)
    assert short > average > long  # same tf is stronger evidence in a shorter document
    # b = 0 switches normalisation off; b = 1 applies it fully.
    assert bm25_tf_component(tf, k1, b=0.0, dl_ratio=0.5) == bm25_tf_component(tf, k1, b=0.0, dl_ratio=2.0)
    spread_full = bm25_tf_component(tf, k1, b=1.0, dl_ratio=0.5) - bm25_tf_component(tf, k1, b=1.0, dl_ratio=2.0)
    spread_default = short - long
    assert spread_full > spread_default > 0
    assert average == pytest.approx(tf * (k1 + 1) / (tf + k1))  # at average length, normalisation is neutral


# AI Example 135: full BM25 scorer from scratch
class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.index = build_index(docs)
        self.doc_len = [len(d) for d in docs]
        self.n_docs = len(docs)
        self.avg_len = sum(self.doc_len) / self.n_docs

    def idf(self, term: str) -> float:
        df = len(self.index.get(term, {}))
        # Lucene-style idf: always >= 0, even for a term present in every document.
        return math.log(1 + (self.n_docs - df + 0.5) / (df + 0.5))

    def score(self, query: list[str], doc_id: int) -> float:
        total = 0.0
        for term in query:
            tf = self.index.get(term, {}).get(doc_id, 0)
            if tf == 0:
                continue
            ratio = self.doc_len[doc_id] / self.avg_len
            total += self.idf(term) * bm25_tf_component(tf, self.k1, self.b, ratio)
        return total


def test_135_bm25_scorer_from_scratch() -> None:
    bm25 = BM25(DOCS)
    # Hand-compute "fox" in doc 0: df=3, N=5, dl=4, avgdl=22/5=4.4, tf=1.
    idf = math.log(1 + (5 - 3 + 0.5) / (3 + 0.5))
    tf_part = 1 * 2.5 / (1 + 1.5 * (1 - 0.75 + 0.75 * 4 / 4.4))
    assert bm25.avg_len == pytest.approx(4.4)
    assert bm25.score(["fox"], 0) == pytest.approx(idf * tf_part)
    assert bm25.score(["fox"], 1) == 0.0  # doc 1 has no "fox"
    # Scores add up over query terms.
    assert bm25.score(["fox", "quick"], 0) == pytest.approx(bm25.score(["fox"], 0) + bm25.score(["quick"], 0))
    assert bm25.idf("quick") > bm25.idf("brown")  # rarer term, larger idf


# AI Example 136: ranking top-k
def rank_top_k(bm25: BM25, query: list[str], k: int) -> list[tuple[int, float]]:
    scored = [(doc_id, bm25.score(query, doc_id)) for doc_id in range(bm25.n_docs)]
    scored.sort(key=lambda p: (-p[1], p[0]))
    return scored[:k]


def test_136_rank_top_k() -> None:
    bm25 = BM25(DOCS)
    top = rank_top_k(bm25, ["quick", "fox"], k=3)
    assert len(top) == 3
    scores = [s for _, s in top]
    assert scores == sorted(scores, reverse=True)
    assert top[0][0] == 2  # three "quick" plus "fox" beats the single mentions
    assert {doc_id for doc_id, _ in top} <= {0, 2, 3}  # only docs containing a query term score > 0
    assert rank_top_k(bm25, ["quick", "fox"], k=100)[:3] == top  # k larger than corpus is fine


# AI Example 137: query with an unseen term
def test_137_unseen_query_term() -> None:
    bm25 = BM25(DOCS)
    assert bm25.idf("zebra") > 0  # idf is defined (df = 0), no division by zero
    assert bm25.score(["zebra"], 0) == 0.0  # but no document contains it
    # An unseen term neither crashes nor changes the ranking of the known terms.
    assert bm25.score(["fox", "zebra"], 0) == pytest.approx(bm25.score(["fox"], 0))
    assert [s for _, s in rank_top_k(bm25, ["zebra"], k=5)] == [0.0] * 5
    assert rank_top_k(bm25, [], k=2) == [(0, 0.0), (1, 0.0)]  # empty query: ties, ordered by doc id


# AI Example 138: ties broken deterministically
def test_138_deterministic_tie_breaking() -> None:
    docs = [["red", "apple"], ["green", "pear"], ["red", "apple"], ["red", "apple"]]
    bm25 = BM25(docs)
    scores = [bm25.score(["apple"], i) for i in range(4)]
    assert scores[0] == scores[2] == scores[3] > 0  # identical docs, identical scores
    first = rank_top_k(bm25, ["apple"], k=4)
    assert [d for d, _ in first] == [0, 2, 3, 1]  # ties resolved by ascending doc id
    for _ in range(3):
        assert rank_top_k(bm25, ["apple"], k=4) == first
    # numpy equivalent: a stable argsort on negated scores keeps original order among ties.
    order = np.argsort(-np.array(scores), kind="stable")
    assert order.tolist() == [0, 2, 3, 1]


# AI Example 139: precision@k, recall@k, MRR
def precision_at_k(ranked: list[int], relevant: set[int], k: int) -> float:
    return len([d for d in ranked[:k] if d in relevant]) / k


def recall_at_k(ranked: list[int], relevant: set[int], k: int) -> float:
    return len([d for d in ranked[:k] if d in relevant]) / len(relevant)


def reciprocal_rank(ranked: list[int], relevant: set[int]) -> float:
    for pos, doc in enumerate(ranked, start=1):
        if doc in relevant:
            return 1.0 / pos
    return 0.0


def test_139_retrieval_metrics() -> None:
    ranked, relevant = [3, 1, 4, 2], {1, 2}
    assert precision_at_k(ranked, relevant, 2) == 0.5
    assert recall_at_k(ranked, relevant, 2) == 0.5
    assert precision_at_k(ranked, relevant, 4) == 0.5
    assert recall_at_k(ranked, relevant, 4) == 1.0  # recall can only grow with k
    assert reciprocal_rank(ranked, relevant) == 0.5  # first hit at rank 2
    assert reciprocal_rank([9, 8], relevant) == 0.0
    # MRR averages reciprocal rank over queries.
    runs = [([1, 5, 6], {1}), ([5, 6, 2], {2}), ([7, 8, 9], {1})]
    mrr = sum(reciprocal_rank(r, rel) for r, rel in runs) / len(runs)
    assert mrr == pytest.approx((1 + 1 / 3 + 0) / 3)


# AI Example 140: BM25 vs tf-idf rankings on a toy corpus
def tfidf_score(docs: list[list[str]], query: list[str], doc_id: int) -> float:
    index = build_index(docs)
    n = len(docs)
    total = 0.0
    for term in query:
        tf = index.get(term, {}).get(doc_id, 0)
        total += tf * (math.log((1 + n) / (1 + len(index.get(term, {})))) + 1.0)  # raw tf, no length handling
    return total


def test_140_bm25_vs_tfidf() -> None:
    long_doc = ["fox"] * 3 + ["filler"] * 7  # 3 mentions buried in 10 tokens
    short_doc = ["fox"]  # a single, focused mention
    others = [["cat", "dog", "bird", "fish", "frog", "newt"], ["owl", "bat", "ant", "bee", "elk", "yak"]]
    docs = [long_doc, short_doc, *others]
    query = ["fox"]
    tfidf = [tfidf_score(docs, query, i) for i in range(len(docs))]
    bm25 = BM25(docs)
    bm = [bm25.score(query, i) for i in range(len(docs))]
    assert int(np.argmax(tfidf)) == 0  # raw tf-idf loves repetition
    assert int(np.argmax(bm)) == 1  # BM25 saturates tf and favours the focused short doc
    assert bm[1] > bm[0] > 0
    assert tfidf[0] > tfidf[1] > 0
    assert bm[2] == bm[3] == tfidf[2] == tfidf[3] == 0.0
