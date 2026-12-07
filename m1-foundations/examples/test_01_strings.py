"""Python strings: methods, slicing, f-strings, join/split, formatting, encoding.

Examples 001-010.
"""

import pytest


# Example 001: Common string methods return new strings
def clean_title(text: str) -> str:
    # Strings are immutable: every method returns a NEW string.
    return text.strip().title()


def test_001_string_methods_return_new_strings() -> None:
    original = "  hello wORLD  "
    assert clean_title(original) == "Hello World"
    assert original == "  hello wORLD  "  # unchanged


# Example 002: Slicing with start, stop, step
def slice_demo(text: str) -> tuple[str, str, str, str]:
    # Slices are half-open: [start, stop). Negative indexes count from the end.
    return text[1:4], text[-3:], text[::2], text[::-1]


def test_002_slicing() -> None:
    assert slice_demo("abcdefg") == ("bcd", "efg", "aceg", "gfedcba")
    # Out-of-range slice bounds are clamped, not errors.
    assert "abc"[1:100] == "bc"


# Example 003: Indexing out of range raises IndexError
def char_at(text: str, index: int) -> str:
    return text[index]


def test_003_index_error_and_immutability() -> None:
    assert char_at("python", -1) == "n"
    with pytest.raises(IndexError):
        char_at("py", 5)
    with pytest.raises(TypeError):
        s = "abc"
        s[0] = "z"  # type: ignore[index]


# Example 004: f-strings with expressions and format specs
def describe(name: str, score: float) -> str:
    # `!r` uses repr(); `:.1f` fixes one decimal; `=` echoes the expression.
    return f"{name!r} scored {score:.1f} ({score / 100:.0%})"


def test_004_fstrings() -> None:
    assert describe("Ana", 87.456) == "'Ana' scored 87.5 (87%)"
    x = 3
    assert f"{x=}" == "x=3"
    assert f"{x + 1:03d}" == "004"


# Example 005: split and join are inverses (mostly)
def normalize_csv(line: str) -> str:
    parts = [p.strip() for p in line.split(",")]
    return ";".join(parts)


def test_005_split_and_join() -> None:
    assert normalize_csv("a, b ,c") == "a;b;c"
    # split() with no argument splits on any whitespace run and drops empties.
    assert "  a   b\tc\n".split() == ["a", "b", "c"]
    # split(",") keeps empty fields.
    assert "a,,b".split(",") == ["a", "", "b"]
    # maxsplit limits the number of splits.
    assert "k=v=w".split("=", 1) == ["k", "v=w"]


# Example 006: str.format and format-spec mini-language
def format_row(label: str, value: int) -> str:
    # '<' left-align, '>' right-align, ',' thousands separator.
    return "{:<8}|{:>10,}".format(label, value)


def test_006_format_spec() -> None:
    assert format_row("total", 1234567) == "total   | 1,234,567"
    assert "{0}-{1}-{0}".format("a", "b") == "a-b-a"
    assert "{name}".format(name="x") == "x"
    assert format(255, "#x") == "0xff"
    assert format(5, "08b") == "00000101"


# Example 007: Encoding to bytes and decoding back
def utf8_length(text: str) -> int:
    # len(str) counts code points; len(bytes) counts bytes.
    return len(text.encode("utf-8"))


def test_007_encode_decode() -> None:
    assert len("héllo") == 5
    assert utf8_length("héllo") == 6  # 'é' takes two bytes in UTF-8
    assert "héllo".encode("utf-8").decode("utf-8") == "héllo"
    assert "é".encode("latin-1") == b"\xe9"


# Example 008: Encoding errors and error handlers
def to_ascii(text: str) -> bytes:
    return text.encode("ascii", errors="replace")


def test_008_encoding_errors() -> None:
    assert to_ascii("café") == b"caf?"
    with pytest.raises(UnicodeEncodeError):
        "café".encode("ascii")
    with pytest.raises(UnicodeDecodeError):
        b"\xff\xfe".decode("utf-8")
    assert b"\xff".decode("utf-8", errors="ignore") == ""


# Example 009: Searching and replacing
def mask_digits(text: str) -> str:
    return "".join("#" if ch.isdigit() else ch for ch in text)


def test_009_search_and_replace() -> None:
    assert mask_digits("tel 555-1234") == "tel ###-####"
    assert "banana".find("an") == 1
    assert "banana".rfind("an") == 3
    assert "banana".find("zz") == -1  # find returns -1 ...
    with pytest.raises(ValueError):
        "banana".index("zz")  # ... index raises
    assert "banana".replace("a", "o", 2) == "bonona"
    assert "banana".count("a") == 3


# Example 010: startswith/endswith, removeprefix and partition
def split_extension(filename: str) -> tuple[str, str]:
    stem, dot, ext = filename.rpartition(".")
    if not dot:  # no '.' found: rpartition puts everything in the last slot
        return filename, ""
    return stem, ext


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("report.final.pdf", ("report.final", "pdf")),
        ("README", ("README", "")),
        ("a.txt", ("a", "txt")),
    ],
)
def test_010_partition_and_prefixes(filename: str, expected: tuple[str, str]) -> None:
    assert split_extension(filename) == expected
    assert "test_foo".startswith(("test_", "check_"))  # tuple of prefixes
    assert "test_foo".removeprefix("test_") == "foo"
    assert "foo.py".removesuffix(".py") == "foo"
