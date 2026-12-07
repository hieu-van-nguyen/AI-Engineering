"""Extracting structured data from free-form LLM replies: fences, JSON, answers, lists.

AI Examples 181-190.

Run with: pytest m1-foundations/examples_ai/test_ai_19_llm_output_extraction.py -q
"""

import json
import re
from typing import Any

import pytest

FENCE = "`" * 3  # build the triple backtick so this file stays easy to read and edit


# AI Example 181: Regex extraction of a code fence from a model reply
def extract_code_block(reply: str, language: str | None = None) -> str | None:
    """Return the body of the first fenced block (optionally of a given language)."""
    pattern = re.compile(FENCE + r"([\w+-]*)[ \t]*\n(.*?)" + FENCE, flags=re.DOTALL)
    for lang, body in pattern.findall(reply):
        if language is None or lang == language:
            return body.rstrip("\n")
    return None


def test_181_extract_code_fence() -> None:
    reply = (
        "Here you go:\n"
        f"{FENCE}bash\nls -la\n{FENCE}\n"
        "And in Python:\n"
        f"{FENCE}python\ndef add(a, b):\n    return a + b\n{FENCE}\n"
        "Enjoy!"
    )
    assert extract_code_block(reply) == "ls -la"  # first fence wins by default
    assert extract_code_block(reply, "python") == "def add(a, b):\n    return a + b"
    assert extract_code_block(reply, "rust") is None
    assert extract_code_block("no code here") is None


# AI Example 182: Extract the outermost JSON object from surrounding prose
def find_first_json_object(text: str) -> dict[str, Any] | None:
    """Try raw_decode at each '{'; the first one that parses is the outermost object."""
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text, i)
        except json.JSONDecodeError:
            continue  # a stray brace in prose, keep scanning
        return obj  # raw_decode at '{' can only yield a dict
    return None


def test_182_outermost_json_from_prose() -> None:
    reply = 'Sure! Here is the result: {"name": "Ada", "tags": {"x": 1}} Hope that helps.'
    assert find_first_json_object(reply) == {"name": "Ada", "tags": {"x": 1}}
    # Stray braces before the real object are skipped
    assert find_first_json_object('Use {braces} like {"a": 1}') == {"a": 1}
    assert find_first_json_object("nothing structured") is None


# AI Example 183: Parse 'Answer: X' lines (last one wins)
ANSWER_RE = re.compile(r"^[ \t]*answer[ \t]*:[ \t]*(.+?)[ \t]*$", flags=re.IGNORECASE | re.MULTILINE)


def parse_answer(reply: str) -> str | None:
    matches = ANSWER_RE.findall(reply)
    return matches[-1] if matches else None  # chain-of-thought may mention 'Answer:' earlier


def test_183_parse_answer_line() -> None:
    reply = "Let me think.\nAnswer: maybe B\nOn reflection...\nanswer:   C  \n"
    assert parse_answer(reply) == "C"
    assert parse_answer("Answer: 42") == "42"
    assert parse_answer("The answer is 42") is None  # no 'Answer:' line at all


# AI Example 184: Strip <think>...</think> reasoning blocks
def strip_think(text: str) -> str:
    """Remove reasoning-model scratchpad blocks (non-greedy, multi-line)."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()


def test_184_strip_think_tags() -> None:
    reply = "<think>The user wants a number.\nTry 2+2.</think>\nThe answer is 4."
    assert strip_think(reply) == "The answer is 4."
    # Non-greedy matching keeps text between two separate blocks
    two = "<think>a</think>Keep<think>b</think> this"
    assert strip_think(two) == "Keep this"
    assert strip_think("plain text") == "plain text"


# AI Example 185: Parse numbered lists
LIST_RE = re.compile(r"^[ \t]*\d+[.)][ \t]+(.*\S)[ \t]*$", flags=re.MULTILINE)


def parse_numbered_list(reply: str) -> list[str]:
    return LIST_RE.findall(reply)


def test_185_parse_numbered_list() -> None:
    reply = "Steps:\n1. Load data\n2) Clean it\n  3. Train model\nThat's all. 4 is not a list item."
    assert parse_numbered_list(reply) == ["Load data", "Clean it", "Train model"]
    assert parse_numbered_list("no list") == []


# AI Example 186: Parse 'key: value' lines into a dict
def parse_key_values(reply: str) -> dict[str, str]:
    """Split each line at the FIRST colon, so values like '10:30' stay intact."""
    result: dict[str, str] = {}
    for line in reply.splitlines():
        key, sep, value = line.partition(":")
        if sep and key.strip():
            result[key.strip().lower()] = value.strip()
    return result


def test_186_key_value_lines() -> None:
    reply = "Name: Ada Lovelace\nTime: 10:30\njust a sentence\nRole :  Engineer"
    assert parse_key_values(reply) == {
        "name": "Ada Lovelace",
        "time": "10:30",
        "role": "Engineer",
    }
    assert parse_key_values("") == {}


# AI Example 187: Extract a final numeric answer
NUMBER_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def extract_final_number(text: str) -> float | None:
    """Return the last number in the text (math word problems end with the result)."""
    matches = NUMBER_RE.findall(text)
    if not matches:
        return None
    return float(matches[-1].replace(",", ""))


def test_187_final_numeric_answer() -> None:
    assert extract_final_number("3 apples plus 4 apples. The total is 1,234.5.") == 1234.5
    assert extract_final_number("So the change is -3") == -3.0
    assert extract_final_number("It costs 12.") == 12.0  # trailing period is not a decimal point
    assert extract_final_number("no digits at all") is None


# AI Example 188: Clean trailing commas before parsing
def remove_trailing_commas(text: str) -> str:
    """Drop commas directly before } or ]. Naive: it would also edit such text inside strings."""
    return re.sub(r",(\s*[}\]])", r"\1", text)


def test_188_trailing_comma_cleaner() -> None:
    bad = '{"items": [1, 2, 3,], "ok": true,}'
    with pytest.raises(json.JSONDecodeError):
        json.loads(bad)  # strict JSON forbids trailing commas, LLMs emit them anyway
    assert json.loads(remove_trailing_commas(bad)) == {"items": [1, 2, 3], "ok": True}
    good = '{"a": [1, 2]}'
    assert remove_trailing_commas(good) == good  # valid input is untouched


# AI Example 189: Multiple JSON objects in one reply
def find_json_objects(text: str) -> list[dict[str, Any]]:
    decoder = json.JSONDecoder()
    found: list[dict[str, Any]] = []
    i = 0
    while (i := text.find("{", i)) != -1:
        try:
            obj, end = decoder.raw_decode(text, i)
        except json.JSONDecodeError:
            i += 1
            continue
        found.append(obj)
        i = end  # jump past the object so nested objects are not reported separately
    return found


def test_189_multiple_json_objects() -> None:
    reply = 'First: {"id": 1, "meta": {"k": "v"}} then {"id": 2} and {broken} finally {"id": 3}.'
    objects = find_json_objects(reply)
    assert [o["id"] for o in objects] == [1, 2, 3]
    assert objects[0]["meta"] == {"k": "v"}  # nested object stays inside its parent
    assert find_json_objects("none") == []


# AI Example 190: Graceful failure returns None instead of raising
def safe_parse_json(text: str) -> dict[str, Any] | None:
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass
    return find_first_json_object(text)  # fall back to hunting inside prose


@pytest.mark.parametrize("bad", ["", "no json here", '{"a": ', "{broken", "[1, 2]", '"just a string"'])
def test_190_graceful_failure_returns_none(bad: str) -> None:
    assert safe_parse_json(bad) is None  # callers branch on None instead of catching exceptions
    assert safe_parse_json('Reply: {"a": 1}') == {"a": 1}  # the happy path still works
