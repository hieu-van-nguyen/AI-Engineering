"""Vocabularies and numeric encoding for ML models: AI Examples 111-120.

Topics: Counter-based vocabularies with min_freq, word/id mappings, padding and
truncation, attention masks, one-hot encoding, padded batches, label encoding,
the hashing trick, vocabulary size limits with <unk>, and deterministic ordering.

Run with:  pytest m1-foundations/examples_ai/test_ai_12_vocab_encoding.py -q
"""

import hashlib
from collections import Counter

import numpy as np
import pytest

CORPUS: list[str] = [
    "the cat sat on the mat",
    "the dog sat on the log",
    "a cat and a dog",
]
TOKENS: list[str] = [tok for line in CORPUS for tok in line.split()]


# AI Example 111: build a vocabulary with Counter and min_freq
def build_vocab_counts(tokens: list[str], min_freq: int = 1) -> Counter[str]:
    counts = Counter(tokens)
    # Rare tokens are dropped: they are mostly typos and too sparse to learn from.
    return Counter({tok: c for tok, c in counts.items() if c >= min_freq})


def test_111_vocab_with_min_freq() -> None:
    full = build_vocab_counts(TOKENS, min_freq=1)
    assert full["the"] == 4
    assert full["a"] == 2
    assert sum(full.values()) == len(TOKENS)
    pruned = build_vocab_counts(TOKENS, min_freq=2)
    assert set(pruned) == {"the", "cat", "sat", "on", "dog", "a"}
    assert "mat" not in pruned and "log" not in pruned
    assert pruned["the"] == 4


# AI Example 112: word -> id and id -> word
class Vocab:
    def __init__(self, tokens: list[str]) -> None:
        # Sorted by (-count, token) so ids are reproducible between runs.
        counts = Counter(tokens)
        ordered = sorted(counts, key=lambda t: (-counts[t], t))
        self.itos: list[str] = ["<pad>", "<unk>", *ordered]
        self.stoi: dict[str, int] = {t: i for i, t in enumerate(self.itos)}

    def encode(self, tokens: list[str]) -> list[int]:
        return [self.stoi.get(t, self.stoi["<unk>"]) for t in tokens]

    def decode(self, ids: list[int]) -> list[str]:
        return [self.itos[i] for i in ids]


def test_112_word_to_id_and_back() -> None:
    vocab = Vocab(TOKENS)
    assert vocab.stoi["<pad>"] == 0 and vocab.stoi["<unk>"] == 1
    assert vocab.itos[2] == "the"  # most frequent real token gets the first free id
    sentence = "the cat sat".split()
    ids = vocab.encode(sentence)
    assert vocab.decode(ids) == sentence  # round trip for in-vocabulary text
    assert len(vocab.itos) == len(vocab.stoi)  # mapping is a bijection
    assert vocab.encode(["zebra"]) == [1]


# AI Example 113: padding and truncation to a fixed length
def pad_or_truncate(ids: list[int], length: int, pad_id: int = 0) -> list[int]:
    # Transformers need rectangular input: cut long sequences, pad short ones.
    return ids[:length] + [pad_id] * max(0, length - len(ids))


@pytest.mark.parametrize(
    ("ids", "expected"),
    [
        ([5, 6], [5, 6, 0, 0, 0]),
        ([5, 6, 7, 8, 9], [5, 6, 7, 8, 9]),
        ([1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4, 5]),
        ([], [0, 0, 0, 0, 0]),
    ],
)
def test_113_pad_and_truncate(ids: list[int], expected: list[int]) -> None:
    out = pad_or_truncate(ids, length=5)
    assert out == expected
    assert len(out) == 5


# AI Example 114: attention mask
def attention_mask(lengths: list[int], max_len: int) -> np.ndarray:
    # 1 for real tokens, 0 for padding. Built from lengths so a real token whose id
    # happens to equal pad_id could never be masked by mistake.
    lens = np.asarray(lengths)
    return (np.arange(max_len)[None, :] < lens[:, None]).astype(np.int64)


def test_114_attention_mask() -> None:
    mask = attention_mask([2, 4, 1], max_len=4)
    expected = np.array([[1, 1, 0, 0], [1, 1, 1, 1], [1, 0, 0, 0]])
    np.testing.assert_array_equal(mask, expected)
    assert mask.sum(axis=1).tolist() == [2, 4, 1]  # row sums recover the lengths
    padded = np.array([[7, 8, 0, 0], [3, 4, 5, 6], [9, 0, 0, 0]])
    np.testing.assert_array_equal(mask, (padded != 0).astype(np.int64))


# AI Example 115: one-hot encoding with numpy
def one_hot(ids: list[int], vocab_size: int) -> np.ndarray:
    # Fancy-indexing an identity matrix picks one row per id.
    return np.eye(vocab_size, dtype=np.float32)[np.asarray(ids)]


def test_115_one_hot_encoding() -> None:
    ids = [2, 0, 3, 2]
    oh = one_hot(ids, vocab_size=4)
    assert oh.shape == (4, 4)
    assert oh.dtype == np.float32
    np.testing.assert_array_equal(oh.sum(axis=1), np.ones(4))
    np.testing.assert_array_equal(oh.argmax(axis=1), ids)  # argmax inverts the encoding
    # One-hot times an embedding table equals a row lookup: the idea behind nn.Embedding.
    table = np.arange(12, dtype=np.float32).reshape(4, 3)
    np.testing.assert_allclose(oh @ table, table[ids])


# AI Example 116: batch of variable-length sequences into a padded array
def pad_batch(seqs: list[list[int]], pad_id: int = 0, max_len: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    longest = max(len(s) for s in seqs)
    width = longest if max_len is None else min(longest, max_len)
    batch = np.full((len(seqs), width), pad_id, dtype=np.int64)
    lengths = np.zeros(len(seqs), dtype=np.int64)
    for row, seq in enumerate(seqs):
        kept = seq[:width]
        batch[row, : len(kept)] = kept
        lengths[row] = len(kept)
    return batch, lengths


def test_116_pad_batch_into_array() -> None:
    seqs = [[4, 5, 6], [7], [8, 9]]
    batch, lengths = pad_batch(seqs)
    assert batch.shape == (3, 3)
    np.testing.assert_array_equal(batch, [[4, 5, 6], [7, 0, 0], [8, 9, 0]])
    assert lengths.tolist() == [3, 1, 2]
    clipped, clipped_lengths = pad_batch(seqs, max_len=2)
    assert clipped.shape == (3, 2)
    assert clipped_lengths.tolist() == [2, 1, 2]


# AI Example 117: label encoding
def label_encode(labels: list[str]) -> tuple[list[int], list[str]]:
    classes = sorted(set(labels))  # sorted => same mapping regardless of data order
    index = {c: i for i, c in enumerate(classes)}
    return [index[x] for x in labels], classes


def test_117_label_encoding() -> None:
    labels = ["spam", "ham", "spam", "eggs", "ham"]
    ids, classes = label_encode(labels)
    assert classes == ["eggs", "ham", "spam"]
    assert ids == [2, 1, 2, 0, 1]
    assert [classes[i] for i in ids] == labels  # inverse mapping
    # numpy's unique(return_inverse=True) does the same job.
    uniq, inverse = np.unique(np.array(labels), return_inverse=True)
    assert uniq.tolist() == classes
    assert inverse.tolist() == ids


# AI Example 118: the hashing trick
def hash_bucket(token: str, n_buckets: int) -> int:
    # Python's built-in hash() is salted per process, so use a stable digest instead.
    digest = hashlib.md5(token.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") % n_buckets


def hashed_features(tokens: list[str], n_buckets: int) -> np.ndarray:
    vec = np.zeros(n_buckets, dtype=np.int64)
    for tok in tokens:
        vec[hash_bucket(tok, n_buckets)] += 1
    return vec


def test_118_hashing_trick() -> None:
    assert hash_bucket("cat", 16) == hash_bucket("cat", 16)  # deterministic
    vec = hashed_features(TOKENS, n_buckets=16)
    assert vec.shape == (16,)  # fixed width, no vocabulary needed
    assert vec.sum() == len(TOKENS)
    # Pigeonhole: 50 distinct tokens cannot fit into 8 buckets without collisions.
    many = [f"tok{i}" for i in range(50)]
    buckets = {hash_bucket(t, 8) for t in many}
    assert len(buckets) <= 8 < len(many)
    assert all(0 <= b < 8 for b in buckets)


# AI Example 119: vocabulary size limit with <unk>
def limited_vocab(tokens: list[str], max_size: int) -> dict[str, int]:
    counts = Counter(tokens)
    keep = sorted(counts, key=lambda t: (-counts[t], t))[: max_size - 1]  # -1 leaves room for <unk>
    return {"<unk>": 0, **{t: i + 1 for i, t in enumerate(keep)}}


def test_119_vocab_size_limit_with_unk() -> None:
    stoi = limited_vocab(TOKENS, max_size=4)
    assert len(stoi) == 4
    # The 3 most frequent tokens survive: the(4), then a tie on count 2 resolved alphabetically.
    assert list(stoi) == ["<unk>", "the", "a", "cat"]
    ids = [stoi.get(t, 0) for t in "the mat sat".split()]
    assert ids == [1, 0, 0]  # rare words fall back to <unk>
    assert max(stoi.values()) == len(stoi) - 1  # ids are dense: embedding table has no holes


# AI Example 120: sorting a vocabulary deterministically
def sorted_vocab(tokens: list[str]) -> list[str]:
    counts = Counter(tokens)
    return sorted(counts, key=lambda t: (-counts[t], t))


def test_120_deterministic_vocab_order() -> None:
    reference = sorted_vocab(TOKENS)
    rng = np.random.default_rng(0)
    for _ in range(5):
        shuffled = [TOKENS[i] for i in rng.permutation(len(TOKENS))]
        # Counter keeps first-seen order for ties, so input order would leak into ids
        # without the explicit tie-break. Sorting by (-count, token) removes that.
        assert sorted_vocab(shuffled) == reference
    assert reference[0] == "the"
    counts = Counter(TOKENS)
    ties = [t for t in reference if counts[t] == 2]
    assert ties == sorted(ties)
