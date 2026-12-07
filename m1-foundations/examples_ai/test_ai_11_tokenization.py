"""Tokenization for NLP and LLMs: AI Examples 101-110.

Topics: whitespace, regex, character and byte-level tokenizers, a tiny
byte-pair-encoding (BPE) trainer, encode/decode round trips, special tokens,
unknown-token handling and token-count versus character-count.

Run with:  pytest m1-foundations/examples_ai/test_ai_11_tokenization.py -q
"""

import re
from collections import Counter

import pytest

type Pair = tuple[str, str]
type Corpus = dict[tuple[str, ...], int]  # word as tuple of symbols -> frequency


# AI Example 101: whitespace tokenizer
def whitespace_tokenize(text: str) -> list[str]:
    # str.split() with no argument collapses runs of any whitespace (space, tab, newline)
    # and drops leading/trailing whitespace, so no empty tokens appear.
    return text.split()


def test_101_whitespace_tokenizer() -> None:
    assert whitespace_tokenize("  Hello \t world\nagain  ") == ["Hello", "world", "again"]
    assert whitespace_tokenize("") == []
    # Punctuation stays glued to words: the weakness that motivates smarter tokenizers.
    assert whitespace_tokenize("Hello, world!") == ["Hello,", "world!"]


# AI Example 102: regex word tokenizer
WORD_RE = re.compile(r"\w+|[^\w\s]")


def regex_tokenize(text: str) -> list[str]:
    # Either a run of word characters, or a single punctuation character.
    return WORD_RE.findall(text)


def test_102_regex_word_tokenizer() -> None:
    assert regex_tokenize("Hello, world!") == ["Hello", ",", "world", "!"]
    # Contractions get split into three tokens by this simple pattern.
    assert regex_tokenize("Don't stop") == ["Don", "'", "t", "stop"]
    assert regex_tokenize("   ") == []


# AI Example 103: character tokenizer
def char_tokenize(text: str) -> list[str]:
    return list(text)


def test_103_character_tokenizer() -> None:
    assert char_tokenize("abc d") == ["a", "b", "c", " ", "d"]
    text = "tokenizer"
    # Character models have a tiny vocabulary but very long sequences.
    assert len(char_tokenize(text)) == len(text)
    assert len(set(char_tokenize(text))) == 8  # 'e' appears twice: unique chars are t,o,k,e,n,i,z,r


# AI Example 104: one byte-pair-encoding merge step
def to_corpus(words: list[str]) -> Corpus:
    return {tuple(word): count for word, count in Counter(words).items()}


def pair_counts(corpus: Corpus) -> Counter[Pair]:
    counts: Counter[Pair] = Counter()
    for symbols, freq in corpus.items():
        for left, right in zip(symbols, symbols[1:]):
            counts[(left, right)] += freq
    return counts


def merge_pair(corpus: Corpus, pair: Pair) -> Corpus:
    merged_symbol = pair[0] + pair[1]
    out: Corpus = {}
    for symbols, freq in corpus.items():
        new: list[str] = []
        i = 0
        while i < len(symbols):
            if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == pair:
                new.append(merged_symbol)
                i += 2
            else:
                new.append(symbols[i])
                i += 1
        out[tuple(new)] = out.get(tuple(new), 0) + freq
    return out


TINY_WORDS = ["low"] * 5 + ["lower"] * 2 + ["newest"] * 6 + ["widest"] * 3


def test_104_bpe_single_merge_step() -> None:
    corpus = to_corpus(TINY_WORDS)
    counts = pair_counts(corpus)
    assert counts[("e", "s")] == 9  # newest (6) + widest (3)
    assert counts[("w", "e")] == 8  # lower (2) + newest (6)
    # Most frequent pair, ties broken by smallest pair so the result is deterministic.
    best = min(counts, key=lambda p: (-counts[p], p))
    assert best == ("e", "s")

    merged = merge_pair(corpus, best)
    assert ("n", "e", "w", "es", "t") in merged
    assert ("w", "i", "d", "es", "t") in merged
    # Each occurrence of the merged pair removes exactly one symbol.
    before = sum(len(s) * f for s, f in corpus.items())
    after = sum(len(s) * f for s, f in merged.items())
    assert before - after == counts[best]


# AI Example 105: tiny BPE training loop
def train_bpe(words: list[str], num_merges: int) -> list[Pair]:
    corpus = to_corpus(words)
    merges: list[Pair] = []
    for _ in range(num_merges):  # capped iterations
        counts = pair_counts(corpus)
        if not counts:
            break
        best = min(counts, key=lambda p: (-counts[p], p))
        merges.append(best)
        corpus = merge_pair(corpus, best)
    return merges


def test_105_train_tiny_bpe() -> None:
    merges = train_bpe(TINY_WORDS, num_merges=4)
    # This is the classic example from the original BPE-for-NLP paper (Sennrich et al.).
    assert merges == [("e", "s"), ("es", "t"), ("l", "o"), ("lo", "w")]
    # Asking for more merges than possible simply stops once every word is one symbol.
    all_merges = train_bpe(["aa", "aa"], num_merges=10)
    assert all_merges == [("a", "a")]


# AI Example 106: encode/decode round trip
def bpe_encode(word: str, merges: list[Pair]) -> list[str]:
    symbols = list(word)
    for left, right in merges:  # merges must be replayed in training order
        i = 0
        while i < len(symbols) - 1:
            if symbols[i] == left and symbols[i + 1] == right:
                symbols[i : i + 2] = [left + right]
            else:
                i += 1
    return symbols


def bpe_decode(tokens: list[str]) -> str:
    return "".join(tokens)


@pytest.mark.parametrize("word", ["lowest", "newer", "wide", "xyz", "", "lowlow"])
def test_106_bpe_round_trip(word: str) -> None:
    merges = train_bpe(TINY_WORDS, num_merges=4)
    tokens = bpe_encode(word, merges)
    assert bpe_decode(tokens) == word  # lossless, even for unseen words
    assert len(tokens) <= len(word)  # merging never lengthens a sequence
    if word == "lowest":
        assert tokens == ["low", "est"]  # unseen word built from learned sub-words


# AI Example 107: special tokens
class SpecialTokenizer:
    """Word-level tokenizer that keeps special markers like <bos> intact."""

    SPECIALS = ("<pad>", "<bos>", "<eos>", "<unk>")

    def __init__(self, words: list[str]) -> None:
        self.itos: list[str] = [*self.SPECIALS, *sorted(set(words))]
        self.stoi: dict[str, int] = {tok: i for i, tok in enumerate(self.itos)}
        pattern = "(" + "|".join(re.escape(s) for s in self.SPECIALS) + ")"
        self._split = re.compile(pattern)

    def tokenize(self, text: str) -> list[str]:
        out: list[str] = []
        for chunk in self._split.split(text):
            if chunk in self.SPECIALS:
                out.append(chunk)  # never split "<eos>" into "<", "eos", ">"
            else:
                out.extend(chunk.split())
        return out

    def encode(self, text: str) -> list[int]:
        toks = ["<bos>", *self.tokenize(text), "<eos>"]
        return [self.stoi.get(t, self.stoi["<unk>"]) for t in toks]


def test_107_special_tokens() -> None:
    tok = SpecialTokenizer(["hello", "world"])
    assert tok.tokenize("hello<eos>world") == ["hello", "<eos>", "world"]
    ids = tok.encode("hello world")
    # Sequence models need explicit start/end markers so they know where text begins and ends.
    assert ids[0] == tok.stoi["<bos>"]
    assert ids[-1] == tok.stoi["<eos>"]
    assert len(ids) == 4
    assert tok.stoi["<pad>"] == 0  # pad is conventionally id 0 so zero-filled arrays are padding


# AI Example 108: unknown-token handling
def encode_words(words: list[str], stoi: dict[str, int], unk: str = "<unk>") -> list[int]:
    return [stoi.get(w, stoi[unk]) for w in words]


def test_108_unknown_token_handling() -> None:
    stoi = {"<unk>": 0, "the": 1, "cat": 2}
    itos = {i: t for t, i in stoi.items()}
    ids = encode_words("the dog saw the cat".split(), stoi)
    assert ids == [1, 0, 0, 1, 2]
    # Decoding is lossy: both unseen words collapse to the same placeholder.
    assert [itos[i] for i in ids] == ["the", "<unk>", "<unk>", "the", "cat"]
    # Sub-word/byte tokenizers avoid this entirely (see the next example).


# AI Example 109: UTF-8 byte tokens for emoji and unicode
def byte_tokenize(text: str) -> list[int]:
    return list(text.encode("utf-8"))


def byte_detokenize(ids: list[int]) -> str:
    return bytes(ids).decode("utf-8")


def test_109_utf8_byte_tokens() -> None:
    # Different characters need different numbers of bytes.
    assert len(byte_tokenize("a")) == 1
    assert len(byte_tokenize("é")) == 2  # e with acute accent
    assert len(byte_tokenize("€")) == 3  # euro sign
    assert len(byte_tokenize("\U0001f600")) == 4  # grinning face emoji
    text = "café \U0001f600 €"
    ids = byte_tokenize(text)
    assert all(0 <= i < 256 for i in ids)  # a 256-entry base vocab covers any text: no <unk>
    assert byte_detokenize(ids) == text
    # Cutting in the middle of a character gives invalid UTF-8; decoders must cope.
    broken = bytes(byte_tokenize("\U0001f600")[:2])
    with pytest.raises(UnicodeDecodeError):
        broken.decode("utf-8")
    assert broken.decode("utf-8", errors="replace") == "�"


# AI Example 110: token count vs character count
def token_stats(text: str, merges: list[Pair]) -> dict[str, int]:
    bpe_tokens = [t for w in text.split() for t in bpe_encode(w, merges)]
    return {
        "chars": len(text),
        "bytes": len(text.encode("utf-8")),
        "words": len(text.split()),
        "bpe": len(bpe_tokens),
    }


def test_110_token_count_vs_char_count() -> None:
    merges = train_bpe(TINY_WORDS, num_merges=4)
    stats = token_stats("lowest newest", merges)
    assert stats["chars"] == 13
    assert stats["words"] == 2
    # BPE sits between word-level and character-level token counts.
    assert stats["words"] <= stats["bpe"] <= len("lowestnewest")
    assert stats["bpe"] == 6  # low, est + n, e, w, est
    # Non-ASCII text costs more bytes than characters: matters for byte-level LLM context windows.
    multi = token_stats("café", merges)
    assert multi["bytes"] == multi["chars"] + 1

