"""Topic: regular expressions with the re module and simple log parsing.

Examples 121-130. Patterns use raw strings (r"...") to avoid backslash issues.
"""

import re

import pytest


def match_kinds(text: str) -> tuple[bool, bool, bool]:
    pattern = r"\d+"
    return (
        re.search(pattern, text) is not None,  # anywhere in the string
        re.match(pattern, text) is not None,  # only at the start
        re.fullmatch(pattern, text) is not None,  # the whole string
    )


# Example 121: search vs match vs fullmatch differ in where the pattern must match
def test_121_search_match_fullmatch() -> None:
    assert match_kinds("abc123") == (True, False, False)
    assert match_kinds("123abc") == (True, True, False)
    assert match_kinds("123") == (True, True, True)
    assert match_kinds("abc") == (False, False, False)


def split_date(text: str) -> tuple[str, str, str] | None:
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m is None:
        return None
    year, month, day = m.groups()
    return year, month, day


# Example 122: capture groups are numbered from 1; group(0) is the whole match
def test_122_groups() -> None:
    assert split_date("2024-03-09") == ("2024", "03", "09")
    assert split_date("2024-3-9") is None  # fullmatch + {2} rejects it

    m = re.search(r"(\w+)@(\w+)\.com", "mail bob@example.com now")
    assert m is not None
    assert m.group(0) == "bob@example.com"
    assert m.group(1, 2) == ("bob", "example")
    assert m.span() == (5, 20)


def parse_version(text: str) -> dict[str, str] | None:
    m = re.fullmatch(r"v(?P<major>\d+)\.(?P<minor>\d+)(?:\.(?P<patch>\d+))?", text)
    return m.groupdict(default="0") if m else None


# Example 123: named groups (?P<name>...) make results self-documenting
def test_123_named_groups() -> None:
    assert parse_version("v1.2.3") == {"major": "1", "minor": "2", "patch": "3"}
    # An unmatched optional group is None unless default= is given.
    assert parse_version("v4.5") == {"major": "4", "minor": "5", "patch": "0"}
    assert parse_version("1.2") is None


def extract_numbers(text: str) -> list[int]:
    return [int(n) for n in re.findall(r"-?\d+", text)]


# Example 124: findall returns strings, or tuples when the pattern has several groups
def test_124_findall() -> None:
    assert extract_numbers("a1 b-22 c333") == [1, -22, 333]
    # One group -> list of that group's text.
    assert re.findall(r"(\w)=\d", "a=1 b=2") == ["a", "b"]
    # Several groups -> list of tuples.
    assert re.findall(r"(\w)=(\d)", "a=1 b=2") == [("a", "1"), ("b", "2")]
    assert re.findall(r"\d", "none") == []


def double_numbers(text: str) -> str:
    return re.sub(r"\d+", lambda m: str(int(m.group()) * 2), text)


# Example 125: re.sub accepts a function that receives each match object
def test_125_sub_with_function() -> None:
    assert double_numbers("3 apples and 10 pears") == "6 apples and 20 pears"
    # A plain string replacement can refer to groups with \1 or \g<name>.
    assert re.sub(r"(\w+) (\w+)", r"\2 \1", "hello world") == "world hello"
    assert re.sub(r"a", "-", "banana", count=2) == "b-n-na"


PHONE = re.compile(
    r"""
    ^\(?(\d{3})\)?   # area code, optional parentheses
    [\s.-]?          # optional separator
    (\d{3})          # prefix
    [\s.-]?
    (\d{4})$         # line number
    """,
    re.VERBOSE,
)
WORD = re.compile(r"^hello", re.IGNORECASE | re.MULTILINE)


# Example 126: re.compile reuses a pattern; flags like VERBOSE/IGNORECASE/MULTILINE change matching
def test_126_compile_and_flags() -> None:
    m = PHONE.match("(555) 123-4567")
    assert m is not None
    assert m.groups() == ("555", "123", "4567")
    assert PHONE.match("555.123.4567") is not None
    assert PHONE.match("5551234") is None

    # MULTILINE lets ^ match at each line start; IGNORECASE ignores case.
    assert len(WORD.findall("Hello a\nHELLO b\nsay hello")) == 2


def split_fields(text: str) -> list[str]:
    return re.split(r"\s*[,;]\s*", text.strip())


# Example 127: re.split splits on a pattern; capturing groups keep the separators
def test_127_split() -> None:
    assert split_fields(" a , b;c ;d ") == ["a", "b", "c", "d"]
    assert re.split(r"(\d)", "a1b2c") == ["a", "1", "b", "2", "c"]  # separators kept
    assert re.split(r",", "a,b,c", maxsplit=1) == ["a", "b,c"]
    assert re.split(r",", "a,,b") == ["a", "", "b"]  # empty strings are preserved


def strong_passwords(candidates: list[str]) -> list[str]:
    # Lookaheads check a condition without consuming characters.
    rule = re.compile(r"(?=.*\d)(?=.*[A-Z]).{8,}")
    return [c for c in candidates if rule.fullmatch(c)]


# Example 128: lookahead (?=...) and lookbehind (?<=...) assert context without consuming it
def test_128_lookahead_lookbehind() -> None:
    assert strong_passwords(["abcdefgh", "Abcdefg1", "A1", "ABCDEFG9x"]) == [
        "Abcdefg1",
        "ABCDEFG9x",
    ]
    # Match digits only when followed by "px"; "px" is not part of the match.
    assert re.findall(r"\d+(?=px)", "10px 20em 30px") == ["10", "30"]
    # Lookbehind: price digits after a dollar sign.
    assert re.findall(r"(?<=\$)\d+", "cost $5 or 7 or $12") == ["5", "12"]
    # Negative lookahead: whole words not followed by a colon.
    assert re.findall(r"\b\w+\b(?!:)", "key: value") == ["value"]


# Example 129: greedy quantifiers take as much as possible; add ? to make them lazy
def test_129_greedy_vs_lazy() -> None:
    html = "<b>bold</b> and <i>italic</i>"
    greedy = re.search(r"<.+>", html)
    lazy = re.search(r"<.+?>", html)
    assert greedy is not None and lazy is not None
    assert greedy.group() == html  # swallowed everything up to the last ">"
    assert lazy.group() == "<b>"  # stops at the first ">"
    assert re.findall(r"<(.+?)>", html) == ["b", "/b", "i", "/i"]


LOG_LINE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}:\d{2}) "
    r"\[(?P<level>[A-Z]+)\] (?P<message>.*)"
)


def parse_log(line: str) -> dict[str, str]:
    m = LOG_LINE.fullmatch(line)
    if m is None:
        raise ValueError(f"unparseable log line: {line!r}")
    return m.groupdict()


# Example 130: parse structured log lines into dicts, raising on malformed input
def test_130_parse_log_lines() -> None:
    entry = parse_log("2024-03-09 12:30:45 [ERROR] Disk full: /dev/sda1")
    assert entry == {
        "date": "2024-03-09",
        "time": "12:30:45",
        "level": "ERROR",
        "message": "Disk full: /dev/sda1",
    }

    lines = [
        "2024-03-09 12:00:00 [INFO] started",
        "2024-03-09 12:00:01 [WARNING] slow",
        "2024-03-09 12:00:02 [ERROR] boom",
    ]
    levels = [parse_log(line)["level"] for line in lines]
    assert levels == ["INFO", "WARNING", "ERROR"]

    with pytest.raises(ValueError, match="unparseable"):
        parse_log("garbage")
