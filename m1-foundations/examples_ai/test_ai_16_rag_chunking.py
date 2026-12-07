"""Text chunking for retrieval-augmented generation (RAG): split, annotate, dedupe, retrieve.

AI Examples 151-160.

Run with: pytest m1-foundations/examples_ai/test_ai_16_rag_chunking.py -q
"""

import dataclasses
import re
from collections.abc import Callable

import pytest


# AI Example 151: Fixed-size character chunking with overlap
def check_chunk_params(size: int, overlap: int) -> int:
    """Validate chunk parameters and return the step between chunk starts."""
    if size <= 0:
        raise ValueError(f"size must be positive, got {size}")
    if overlap < 0:
        raise ValueError(f"overlap must be non-negative, got {overlap}")
    if overlap >= size:
        raise ValueError(f"overlap ({overlap}) must be smaller than size ({size})")
    return size - overlap


def chunk_chars(text: str, size: int, overlap: int = 0) -> list[str]:
    """Slide a window of `size` characters; consecutive windows share `overlap` characters."""
    step = check_chunk_params(size, overlap)
    chunks: list[str] = []
    for start in range(0, len(text), step):
        chunks.append(text[start : start + size])
        if start + size >= len(text):
            break  # the window already reached the end: another one would be pure duplicate
    return chunks


def test_151_fixed_size_chunking_with_overlap() -> None:
    chunks = chunk_chars("abcdefghij", size=4, overlap=1)
    assert chunks == ["abcd", "defg", "ghij"]
    # Overlap keeps context that would otherwise be cut at a chunk boundary
    for left, right in zip(chunks, chunks[1:], strict=False):
        assert left[-1:] == right[:1]
    assert chunk_chars("abc", size=10) == ["abc"]  # short text -> single chunk
    assert chunk_chars("", size=4) == []


# AI Example 152: Validation errors for bad chunk size and overlap
@pytest.mark.parametrize(
    ("size", "overlap", "message"),
    [
        (0, 0, "size must be positive"),
        (-5, 0, "size must be positive"),
        (4, -1, "overlap must be non-negative"),
        (4, 4, "must be smaller than size"),  # overlap == size would never advance (infinite loop)
        (4, 9, "must be smaller than size"),
    ],
)
def test_152_chunk_validation_errors(size: int, overlap: int, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        chunk_chars("some text", size=size, overlap=overlap)


# AI Example 153: Word-based chunking (never cuts a word in half)
def chunk_words(text: str, max_words: int, overlap_words: int = 0) -> list[list[str]]:
    """Group whitespace-separated words into windows of at most `max_words`."""
    step = check_chunk_params(max_words, overlap_words)
    words = text.split()
    chunks: list[list[str]] = []
    for start in range(0, len(words), step):
        chunks.append(words[start : start + max_words])
        if start + max_words >= len(words):
            break
    return chunks


def test_153_word_based_chunking() -> None:
    text = "one two three four five six seven eight nine ten"
    chunks = chunk_words(text, max_words=4, overlap_words=1)
    assert [len(c) for c in chunks] == [4, 4, 4]
    assert chunks[0] == ["one", "two", "three", "four"]
    assert chunks[1][0] == "four"  # one word of overlap
    assert all(len(c) <= 4 for c in chunks)
    # Every word is covered at least once and order is preserved
    flattened = [w for c in chunks for w in c]
    assert set(flattened) == set(text.split())


# AI Example 154: Sentence-aware chunking with a size budget
def chunk_sentences(text: str, budget: int) -> list[str]:
    """Pack whole sentences into chunks of at most `budget` characters (greedy)."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        candidate = f"{current} {sentence}" if current else sentence
        if len(candidate) <= budget:
            current = candidate
        else:
            if current:
                chunks.append(current)
            current = sentence  # a single over-long sentence still becomes its own chunk
    if current:
        chunks.append(current)
    return chunks


def test_154_sentence_aware_chunking() -> None:
    text = "Cats purr. Dogs bark loudly. Birds sing. Fish swim."
    chunks = chunk_sentences(text, budget=30)
    assert chunks == ["Cats purr. Dogs bark loudly.", "Birds sing. Fish swim."]
    assert all(c.endswith(".") for c in chunks)  # no sentence is cut mid-way
    # An over-long sentence is kept whole rather than truncated
    tiny = chunk_sentences(text, budget=5)
    assert len(tiny) == 4
    assert chunk_sentences("", budget=10) == []


# AI Example 155: Paragraph splitting on blank lines
def split_paragraphs(text: str) -> list[str]:
    """Split on one or more blank lines; strip and drop empty paragraphs."""
    parts = re.split(r"\n\s*\n", text.strip())
    return [p.strip() for p in parts if p.strip()]


def test_155_paragraph_splitting() -> None:
    text = "First paragraph\nstill first.\n\n\n  Second paragraph.  \n \nThird."
    paragraphs = split_paragraphs(text)
    assert paragraphs == ["First paragraph\nstill first.", "Second paragraph.", "Third."]
    assert split_paragraphs("   \n\n  ") == []  # whitespace-only documents yield nothing


# AI Example 156: Chunk metadata (source, start, end) in a frozen dataclass
@dataclasses.dataclass(frozen=True, slots=True)
class Chunk:
    source: str
    start: int
    end: int
    text: str


def chunk_document(source: str, text: str, size: int, overlap: int = 0) -> list[Chunk]:
    """Chunk by characters and record where each chunk came from (for citations)."""
    step = check_chunk_params(size, overlap)
    chunks: list[Chunk] = []
    for start in range(0, len(text), step):
        end = min(start + size, len(text))
        chunks.append(Chunk(source, start, end, text[start:end]))
        if end == len(text):
            break
    return chunks


def test_156_chunk_metadata_frozen_dataclass() -> None:
    doc = "The quick brown fox jumps over the lazy dog."
    chunks = chunk_document("fox.txt", doc, size=15, overlap=5)
    for chunk in chunks:
        assert chunk.source == "fox.txt"
        assert chunk.text == doc[chunk.start : chunk.end]  # offsets point back into the source
    assert chunks[0].start == 0
    assert chunks[-1].end == len(doc)
    # Frozen: metadata cannot be changed after creation, and chunks are hashable
    with pytest.raises(dataclasses.FrozenInstanceError):
        chunks[0].start = 99  # type: ignore[misc]
    assert len({*chunks}) == len(chunks)


# AI Example 157: Reassembly check (chunks plus offsets rebuild the document)
def reassemble(chunks: list[Chunk]) -> str:
    """Rebuild the text from overlapping chunks, using offsets to skip repeated characters."""
    if not chunks:
        return ""
    out = chunks[0].text
    for chunk in chunks[1:]:
        if chunk.start > len(out):
            raise ValueError(f"gap before chunk starting at {chunk.start}")
        out += chunk.text[len(out) - chunk.start :]
    return out


@pytest.mark.parametrize(("size", "overlap"), [(4, 0), (4, 1), (7, 3), (50, 10)])
def test_157_reassembly_roundtrip(size: int, overlap: int) -> None:
    doc = "Retrieval-augmented generation grounds answers in documents."
    chunks = chunk_document("doc", doc, size, overlap)
    assert reassemble(chunks) == doc  # lossless chunking is an invariant worth testing
    if len(chunks) > 2:
        # Dropping a middle chunk leaves a hole that the offsets reveal
        with pytest.raises(ValueError, match="gap"):
            reassemble([chunks[0], *chunks[2:]])


# AI Example 158: Token-budget chunking with a fake token counter
def fake_token_count(text: str) -> int:
    """Stand-in tokenizer: roughly 4 characters per token, rounded up."""
    return -(-len(text) // 4)


def chunk_by_tokens(
    text: str, budget: int, count: Callable[[str], int] = fake_token_count
) -> list[str]:
    """Greedily add words while the chunk stays within `budget` tokens."""
    chunks: list[str] = []
    current: list[str] = []
    for word in text.split():
        if count(word) > budget:
            raise ValueError(f"word {word!r} alone exceeds the {budget}-token budget")
        if current and count(" ".join([*current, word])) > budget:
            chunks.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        chunks.append(" ".join(current))
    return chunks


def test_158_token_budget_chunking() -> None:
    text = "alpha beta gamma delta epsilon zeta"
    chunks = chunk_by_tokens(text, budget=4)
    assert chunks == ["alpha beta gamma", "delta epsilon", "zeta"]
    # Real LLMs have hard context limits: every chunk must fit
    assert all(fake_token_count(c) <= 4 for c in chunks)
    with pytest.raises(ValueError, match="exceeds"):
        chunk_by_tokens("supercalifragilistic", budget=4)


# AI Example 159: Deduplicating chunks (case and whitespace insensitive)
def dedupe_chunks(chunks: list[str]) -> list[str]:
    """Keep the first occurrence of each chunk after normalising case and whitespace."""
    seen: set[str] = set()
    unique: list[str] = []
    for chunk in chunks:
        key = " ".join(chunk.lower().split())
        if key not in seen:
            seen.add(key)
            unique.append(chunk)
    return unique


def test_159_deduplicate_chunks() -> None:
    chunks = ["Hello  world", "Other text", "hello world", "HELLO\nWORLD", "Other text"]
    unique = dedupe_chunks(chunks)
    assert unique == ["Hello  world", "Other text"]  # first spelling wins, order preserved
    assert dedupe_chunks(unique) == unique  # idempotent
    assert dedupe_chunks([]) == []


# AI Example 160: Retrieve the top chunk by word-overlap score
def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def overlap_score(query: str, chunk: str) -> float:
    """Fraction of query words that appear in the chunk (a crude relevance score)."""
    q = tokenize(query)
    if not q:
        return 0.0
    return len(q & tokenize(chunk)) / len(q)


def top_chunk(query: str, chunks: list[str]) -> tuple[str, float]:
    if not chunks:
        raise ValueError("no chunks to search")
    best = max(chunks, key=lambda c: overlap_score(query, c))  # ties -> earliest chunk
    return best, overlap_score(query, best)


def test_160_retrieve_top_chunk_by_word_overlap() -> None:
    chunks = [
        "Python is a programming language.",
        "Paris is the capital of France.",
        "Tides are caused by the moon.",
    ]
    best, score = top_chunk("What is the capital of France?", chunks)
    assert best == chunks[1]
    assert score == pytest.approx(5 / 6)  # 'what' is the only query word missing
    assert overlap_score("What is the capital of France?", chunks[0]) < score
    assert overlap_score("", chunks[0]) == 0.0
    with pytest.raises(ValueError, match="no chunks"):
        top_chunk("anything", [])
