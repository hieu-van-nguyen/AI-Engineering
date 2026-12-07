"""Text preprocessing for NLP using only the standard library.

Topic: case folding, Unicode normalisation, whitespace and punctuation
cleanup, stopwords, rule-based stemming, sentence splitting, word counts,
near-duplicate removal and PII redaction.

AI Examples 091-100.
"""

import re
import string
import unicodedata
from collections import Counter

import pytest


# AI Example 091: Lowercasing and case folding
def fold(text: str) -> str:
    return text.casefold()  # more aggressive than lower(), meant for comparison


def test_091_lowercasing_and_casefold() -> None:
    assert "Hello WORLD".lower() == "hello world"
    assert "Straße".lower() == "straße"  # lower() keeps the German sharp s
    assert fold("Straße") == "strasse"
    assert fold("STRASSE") == fold("Straße")  # equal after folding
    assert "STRASSE".lower() != "Straße".lower()
    # Lowercasing shrinks vocabulary size: "The" and "the" become one token.
    tokens = "The the THE cat".split()
    assert len({t for t in tokens}) == 4
    assert len({fold(t) for t in tokens}) == 2


# AI Example 092: Unicode NFKC normalisation and accent stripping
def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)  # e + combining acute
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def test_092_unicode_normalisation_and_accents() -> None:
    composed, decomposed = "café", "café"  # look identical
    assert composed != decomposed and len(composed) == 4 and len(decomposed) == 5
    assert unicodedata.normalize("NFC", decomposed) == composed
    assert unicodedata.normalize("NFKC", "ﬁnd") == "find"  # fi ligature
    assert unicodedata.normalize("NFKC", "ＡＢＣ１２３") == "ABC123"  # full-width forms
    assert unicodedata.normalize("NFKC", "x²") == "x2"  # compatibility mapping
    assert strip_accents("Crème Brûlée à la façon") == "Creme Brulee a la facon"
    assert strip_accents(decomposed) == "cafe"


# AI Example 093: Whitespace cleanup
def clean_whitespace(text: str) -> str:
    return " ".join(text.split())  # split() treats all Unicode whitespace alike


def test_093_whitespace_cleanup() -> None:
    messy = "  hello \t\n world again 　 !  "  # nbsp and ideographic space
    assert clean_whitespace(messy) == "hello world again !"
    assert clean_whitespace("") == ""
    assert clean_whitespace(" \n\t ") == ""
    assert re.sub(r"\s+", " ", "a  b\n\nc").strip() == "a b c"  # regex equivalent
    assert clean_whitespace("a b") == "a b"  # idempotent
    assert clean_whitespace(clean_whitespace(messy)) == clean_whitespace(messy)


# AI Example 094: Strip punctuation with str.translate
_PUNCT_TABLE = str.maketrans("", "", string.punctuation)


def strip_punctuation(text: str) -> str:
    return text.translate(_PUNCT_TABLE)  # one pass in C, faster than a loop of replace


def test_094_punctuation_stripping_translate() -> None:
    assert strip_punctuation("Hello, world! It's 5:30.") == "Hello world Its 530"
    assert strip_punctuation("e-mail") == "email"  # may merge tokens: a design choice
    assert strip_punctuation("") == ""
    # string.punctuation is ASCII only; Unicode punctuation survives.
    assert strip_punctuation("“quoted”…") == "“quoted”…"
    assert "".join(c for c in "“q”…" if not unicodedata.category(c).startswith("P")) == "q"
    # maketrans can also map characters, e.g. replace hyphens with spaces.
    assert "a-b_c".translate(str.maketrans("-_", "  ")) == "a b c"


# AI Example 095: Stopword removal
STOPWORDS = frozenset({"a", "an", "the", "is", "of", "and", "to", "in"})  # tiny demo list


def remove_stopwords(tokens: list[str], stopwords: frozenset[str] = STOPWORDS) -> list[str]:
    return [t for t in tokens if t.casefold() not in stopwords]  # O(1) set membership


def test_095_stopword_removal() -> None:
    tokens = "The cat is in the Hat and A dog".split()
    assert remove_stopwords(tokens) == ["cat", "Hat", "dog"]
    assert remove_stopwords([]) == []
    assert remove_stopwords(["the", "of"]) == []
    # Removal is lossy: negations like "not" would change meaning if listed.
    assert remove_stopwords("this is not good".split(), frozenset({"this", "is", "not"})) == ["good"]


# AI Example 096: Hand-written suffix-stripping stemmer
_VOWELS = frozenset("aeiou")


def stem(word: str) -> str:
    w = word.lower()
    if w.endswith("sses"):
        return w[:-2]  # classes -> class
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"  # ponies -> pony
    for suffix in ("ing", "ed"):
        if w.endswith(suffix):
            base = w[: -len(suffix)]
            if len(base) >= 3 and any(c in _VOWELS for c in base):
                # undouble final consonant: runn -> run (but keep ll, ss, zz)
                if len(base) > 3 and base[-1] == base[-2] and base[-1] not in "lsz":
                    base = base[:-1]
                return base
            return w
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


@pytest.mark.parametrize(
    ("word", "expected"),
    [
        ("cats", "cat"),
        ("classes", "class"),
        ("class", "class"),
        ("ponies", "pony"),
        ("running", "run"),
        ("jumped", "jump"),
        ("playing", "play"),
        ("falling", "fall"),
        ("sing", "sing"),  # guard: stem "s" has no vowel and is too short
        ("bed", "bed"),
        ("is", "is"),
    ],
)
def test_096_simple_stemming_rules(word: str, expected: str) -> None:
    assert stem(word) == expected
    # Stemmers should be idempotent on their own output for these cases.
    assert stem(stem(word)) == stem(word)


# AI Example 097: Sentence splitting with a regex
_SENT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'])")


def split_sentences(text: str) -> list[str]:
    return [s for s in _SENT_RE.split(text.strip()) if s]


def test_097_sentence_splitting_regex() -> None:
    text = "Hello there. How are you? I am fine! Pi is 3.14 today."
    assert split_sentences(text) == [
        "Hello there.",
        "How are you?",
        "I am fine!",
        "Pi is 3.14 today.",  # no whitespace after the decimal point: no split
    ]
    assert split_sentences("") == []
    assert split_sentences("One sentence only") == ["One sentence only"]
    # Known limitation of the naive rule: abbreviations cause false splits,
    # which is why real pipelines use trained tokenizers.
    assert split_sentences("Dr. Smith arrived.") == ["Dr.", "Smith arrived."]


# AI Example 098: Language-agnostic word counts with Counter
_WORD_RE = re.compile(r"\w+")  # \w is Unicode-aware in Python 3 str patterns


def word_counts(text: str) -> Counter[str]:
    return Counter(_WORD_RE.findall(text.casefold()))


def test_098_word_counts_counter() -> None:
    counts = word_counts("The cat, the dog; THE bird.")
    assert counts["the"] == 3 and counts["cat"] == 1
    assert counts.most_common(1) == [("the", 3)]
    assert counts["missing"] == 0  # Counter returns 0 instead of KeyError
    # Works for non-Latin scripts because \w and casefold are Unicode aware.
    ru = word_counts("Привет привет мир")
    assert ru == Counter({"привет": 2, "мир": 1})
    assert word_counts("") == Counter()
    # Merging counts across documents (building a corpus vocabulary):
    corpus = word_counts("a b") + word_counts("b c")
    assert corpus == Counter({"b": 2, "a": 1, "c": 1})
    assert sum(corpus.values()) == 4


# AI Example 099: Deduplicating near-identical lines
def dedupe_near_duplicates(lines: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for line in lines:
        key = " ".join(line.casefold().translate(_PUNCT_TABLE).split())
        if key and key not in seen:
            seen.add(key)
            out.append(line)  # keep the first original spelling
    return out


def test_099_dedupe_near_identical_lines() -> None:
    lines = [
        "Buy cheap watches now!",
        "buy  cheap watches NOW",
        "Hello world",
        "Buy cheap watches now!!!",
        "!!!",  # normalises to nothing: dropped
        "Hello, world.",
        "Something different",
    ]
    assert dedupe_near_duplicates(lines) == [
        "Buy cheap watches now!",
        "Hello world",
        "Something different",
    ]
    assert dedupe_near_duplicates([]) == []
    # Removing near-duplicates before training reduces memorisation and
    # train/test leakage in language-model corpora.


# AI Example 100: Redacting emails and phone numbers with regex
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\w)")


def redact(text: str) -> str:
    # Emails first: their digits must not be mistaken for phone numbers.
    return _PHONE_RE.sub("[PHONE]", _EMAIL_RE.sub("[EMAIL]", text))


def test_100_redact_emails_and_phones() -> None:
    text = "Mail jane.doe+ml@example.co.uk or call (555) 123-4567 / +1 555.987.6543."
    assert redact(text) == "Mail [EMAIL] or call [PHONE] / [PHONE]."
    assert redact("Order 12345 shipped") == "Order 12345 shipped"  # short numbers kept
    assert redact("no pii here") == "no pii here"
    assert redact("a@b.com, c@d.org") == "[EMAIL], [EMAIL]"
    assert redact(redact(text)) == redact(text)  # idempotent
    # Redacting before sending text to a model or log limits PII exposure.
