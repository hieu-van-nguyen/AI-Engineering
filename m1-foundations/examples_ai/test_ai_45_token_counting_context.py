"""Token counting and context-window management for LLM prompts.

AI Examples 441-450.

Models read tokens, not characters, and have a hard context limit. These examples show
cheap token estimates, fitting history into a window, truncating, costing and batching.

Run with: pytest m1-foundations/examples_ai/test_ai_45_token_counting_context.py -q
"""

import math
import re
from collections.abc import Callable
from decimal import Decimal

import pytest

type Counter = Callable[[str], int]


# AI Example 441: Approximate token counter (characters / 4)
def approx_tokens(text: str) -> int:
    """English averages roughly 4 characters per token; round up so we never undercount."""
    return math.ceil(len(text) / 4)


def test_441_approximate_char_token_counter() -> None:
    assert approx_tokens("") == 0
    assert approx_tokens("abcd") == 1
    assert approx_tokens("abcde") == 2
    assert approx_tokens("x" * 400) == 100
    # Concatenation never costs more than the sum of parts (+ rounding of each part)
    a, b = "hello world", "how are you"
    assert approx_tokens(a + b) <= approx_tokens(a) + approx_tokens(b)


# AI Example 442: Word-based token counter
def word_tokens(text: str) -> int:
    """~1.33 tokens per word: common words are one token, rarer ones split into pieces."""
    return math.ceil(len(text.split()) * 4 / 3)


def test_442_word_based_counter() -> None:
    assert word_tokens("") == 0
    assert word_tokens("   \n ") == 0  # split() ignores whitespace runs
    assert word_tokens("one two three") == 4
    assert word_tokens("a b c d e f") == 8
    # The two heuristics roughly agree on ordinary prose
    prose = "the quick brown fox jumps over the lazy dog " * 10
    assert abs(word_tokens(prose) - approx_tokens(prose)) <= 0.35 * approx_tokens(prose)


# AI Example 443: Counting with a toy tokenizer
_TOKEN_RE = re.compile(r"\w+|[^\w\s]")
_MAX_PIECE = 5


def toy_tokenize(text: str) -> list[str]:
    """Words and punctuation are separate tokens; long words split into 5-char pieces."""
    tokens: list[str] = []
    for piece in _TOKEN_RE.findall(text):
        tokens.extend(piece[i : i + _MAX_PIECE] for i in range(0, len(piece), _MAX_PIECE))
    return tokens


def test_443_toy_tokenizer_counting() -> None:
    assert toy_tokenize("Hello, world!") == ["Hello", ",", "world", "!"]
    assert toy_tokenize("tokenization") == ["token", "izati", "on"]  # rare/long words cost more
    assert toy_tokenize("") == []
    assert len(toy_tokenize("Hi!!!")) == 4  # punctuation is not free
    # Real tokenizers (BPE) behave similarly: count tokens, not characters


# AI Example 444: Fit messages into a context window by dropping the oldest
def fit_messages(messages: list[str], window: int, counter: Counter = approx_tokens) -> list[str]:
    """Keep the newest suffix of `messages` whose total token count is <= window."""
    kept: list[str] = []
    used = 0
    for message in reversed(messages):
        cost = counter(message)
        if used + cost > window:
            break  # stop at the first message that doesn't fit: never leave holes in history
        kept.append(message)
        used += cost
    return kept[::-1]


def test_444_fit_messages_dropping_oldest() -> None:
    history = ["a" * 40, "b" * 40, "c" * 40, "d" * 40]  # 10 tokens each
    assert fit_messages(history, window=100) == history
    assert fit_messages(history, window=25) == history[2:]  # oldest two dropped
    assert fit_messages(history, window=9) == []  # even the newest is too large
    assert fit_messages([], window=10) == []


# AI Example 445: Reserve tokens for the completion
def prompt_budget(window: int, max_completion: int) -> int:
    """The context window is shared by prompt and completion: reserve room for the answer."""
    if max_completion >= window:
        raise ValueError("max_completion must be smaller than the context window")
    return window - max_completion


def test_445_reserve_tokens_for_completion() -> None:
    assert prompt_budget(8192, 1024) == 7168
    history = ["x" * 40] * 6  # 6 messages of 10 tokens = 60 tokens
    kept = fit_messages(history, prompt_budget(window=60, max_completion=20))
    assert len(kept) == 4  # budget is 40, not 60
    assert sum(approx_tokens(m) for m in kept) + 20 <= 60  # prompt + completion fits the window
    with pytest.raises(ValueError, match="smaller than the context window"):
        prompt_budget(100, 100)


# AI Example 446: Truncate text to N tokens keeping head and tail
def truncate_middle(text: str, max_tokens: int, marker: str = "[...]") -> str:
    """Treat each whitespace-separated word as a token; keep the start and end, drop the middle."""
    words = text.split()
    if len(words) <= max_tokens:
        return text
    head = max_tokens - max_tokens // 2
    tail = max_tokens // 2
    kept = words[:head] + [marker] + (words[-tail:] if tail else [])
    return " ".join(kept)


def test_446_truncate_keeping_head_and_tail() -> None:
    text = " ".join(f"w{i}" for i in range(20))
    assert truncate_middle(text, 6) == "w0 w1 w2 [...] w17 w18 w19"
    assert truncate_middle(text, 5) == "w0 w1 w2 [...] w18 w19"  # odd budget favours the head
    assert truncate_middle(text, 20) == text  # already fits: returned unchanged
    # Instructions usually sit at the start and the question at the end, so keep both ends
    assert truncate_middle(text, 1) == "w0 [...]"


# AI Example 447: Cost estimation from token prices using Decimal
PRICE_PER_MILLION = {"input": Decimal("3.00"), "output": Decimal("15.00")}  # USD, example prices


def estimate_cost(input_tokens: int, output_tokens: int) -> Decimal:
    total = (
        Decimal(input_tokens) * PRICE_PER_MILLION["input"]
        + Decimal(output_tokens) * PRICE_PER_MILLION["output"]
    )
    return total / Decimal(1_000_000)


def test_447_cost_estimation_with_decimal() -> None:
    assert estimate_cost(1000, 500) == Decimal("0.0105")  # 0.003 + 0.0075, exact
    assert estimate_cost(0, 0) == Decimal("0")
    assert estimate_cost(1_000_000, 0) == Decimal("3")
    # Decimal sums money exactly, where binary floats drift
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
    assert 0.1 + 0.2 != 0.3
    total = sum((estimate_cost(1000, 500) for _ in range(1000)), start=Decimal(0))
    assert total == Decimal("10.5")
    assert total.quantize(Decimal("0.01")) == Decimal("10.50")  # round only for display


# AI Example 448: Batch documents under a token limit with greedy packing
def pack_batches(docs: list[str], limit: int, counter: Counter) -> list[list[str]]:
    """Greedy, order-preserving: add docs to the current batch until the next one won't fit."""
    batches: list[list[str]] = []
    current: list[str] = []
    used = 0
    for doc in docs:
        cost = counter(doc)
        if cost > limit:
            raise ValueError(f"document of {cost} tokens exceeds the batch limit {limit}")
        if used + cost > limit:
            batches.append(current)
            current, used = [], 0
        current.append(doc)
        used += cost
    if current:
        batches.append(current)
    return batches


def test_448_greedy_batching_under_limit() -> None:
    def count_words(text: str) -> int:
        return len(text.split())

    sizes = [4, 3, 5, 2, 6]
    docs = [" ".join(["w"] * n) for n in sizes]
    batches = pack_batches(docs, limit=8, counter=count_words)
    assert [[count_words(d) for d in b] for b in batches] == [[4, 3], [5, 2], [6]]
    assert all(sum(count_words(d) for d in b) <= 8 for b in batches)
    assert [d for b in batches for d in b] == docs  # order and content preserved
    assert pack_batches([], limit=8, counter=count_words) == []
    with pytest.raises(ValueError, match="exceeds the batch limit"):
        pack_batches(["w " * 9], limit=8, counter=count_words)
    # This is how you keep embedding or batch-inference requests under the provider cap


# AI Example 449: Split a long document into chunks that fit
def split_to_fit(text: str, max_tokens: int, overlap: int = 0) -> list[str]:
    """Chunk by words (1 word = 1 token); optional overlap carries context between chunks."""
    if not 0 <= overlap < max_tokens:
        raise ValueError("overlap must satisfy 0 <= overlap < max_tokens")
    words = text.split()
    step = max_tokens - overlap
    chunks: list[str] = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start : start + max_tokens]))
        if start + max_tokens >= len(words):
            break
    return chunks


def test_449_split_long_document() -> None:
    text = " ".join(f"w{i}" for i in range(10))
    plain = split_to_fit(text, max_tokens=4)
    assert plain == ["w0 w1 w2 w3", "w4 w5 w6 w7", "w8 w9"]
    assert " ".join(plain) == text  # lossless without overlap

    overlapped = split_to_fit(text, max_tokens=4, overlap=2)
    assert overlapped == ["w0 w1 w2 w3", "w2 w3 w4 w5", "w4 w5 w6 w7", "w6 w7 w8 w9"]
    assert all(len(c.split()) <= 4 for c in overlapped)
    assert split_to_fit("", max_tokens=4) == []
    with pytest.raises(ValueError, match="overlap"):
        split_to_fit(text, max_tokens=4, overlap=4)  # overlap == size would never advance


# AI Example 450: Detect over-limit input with a custom exception
class ContextLengthExceeded(Exception):
    def __init__(self, tokens: int, limit: int) -> None:
        super().__init__(f"input is {tokens} tokens; the limit is {limit}")
        self.tokens = tokens
        self.limit = limit


def check_within_limit(text: str, limit: int, counter: Counter = approx_tokens) -> int:
    tokens = counter(text)
    if tokens > limit:
        raise ContextLengthExceeded(tokens, limit)
    return tokens


def test_450_over_limit_raises_custom_exception() -> None:
    assert check_within_limit("x" * 400, limit=100) == 100  # exactly at the limit is allowed
    with pytest.raises(ContextLengthExceeded) as exc_info:
        check_within_limit("x" * 404, limit=100)
    assert exc_info.value.tokens == 101
    assert exc_info.value.limit == 100
    assert "101 tokens" in str(exc_info.value)
    # Failing locally is cheaper than a round trip that ends in a provider 400 error
