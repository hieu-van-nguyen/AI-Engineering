"""Validating and repairing structured LLM output: JSON errors, repair, coercion, retries.

AI Examples 191-200.

Run with: pytest m1-foundations/examples_ai/test_ai_20_structured_output_repair.py -q
"""

import copy
import json
from collections.abc import Callable, Mapping
from enum import StrEnum
from typing import Any

import pytest


# AI Example 191: json.loads errors carry precise location details
def parse_strict(text: str) -> Any:
    return json.loads(text)


def test_191_json_decode_error_details() -> None:
    text = '{\n  "a": 1\n  "b": 2\n}'  # missing comma after 1
    with pytest.raises(json.JSONDecodeError) as info:
        parse_strict(text)
    err = info.value
    assert "delimiter" in err.msg  # "Expecting ',' delimiter"
    assert (err.lineno, err.colno) == (3, 3)  # pinpoints the start of the "b" line
    assert text[err.pos] == '"'
    assert err.doc == text
    # These details are what you feed back to the model (see example 199)


# AI Example 192: Repair single-quoted JSON
def repair_single_quotes(text: str) -> str:
    """Swap ' for " only when the text has no double quotes (apostrophes make it ambiguous)."""
    if '"' in text:
        return text
    return text.replace("'", '"')


def test_192_repair_single_quotes() -> None:
    bad = "{'label': 'positive', 'score': 0.9}"
    with pytest.raises(json.JSONDecodeError):
        json.loads(bad)
    assert json.loads(repair_single_quotes(bad)) == {"label": "positive", "score": 0.9}
    valid = '{"a": 1}'
    assert repair_single_quotes(valid) == valid
    # The guard declines mixed quoting, where a blind replace would corrupt the text
    mixed = """{'msg': "it's fine"}"""
    assert repair_single_quotes(mixed) == mixed


# AI Example 193: Repair truncated JSON by closing open brackets
def close_brackets(text: str) -> str:
    """Append the closers still owed, respecting brackets that appear inside strings."""
    stack: list[str] = []
    in_string = False
    escaped = False
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]" and stack:
            stack.pop()
    return text + ('"' if in_string else "") + "".join(reversed(stack))


def test_193_close_missing_braces() -> None:
    truncated = '{"a": [1, 2, {"b": 3'  # e.g. the model hit max_tokens
    assert close_brackets(truncated) == '{"a": [1, 2, {"b": 3}]}'
    assert json.loads(close_brackets(truncated)) == {"a": [1, 2, {"b": 3}]}
    # Braces inside strings must not be counted
    assert json.loads(close_brackets('{"s": "}{", "n": [1')) == {"s": "}{", "n": [1]}
    assert close_brackets('{"a": "hel') == '{"a": "hel"}'
    assert close_brackets('{"ok": true}') == '{"ok": true}'  # complete input unchanged


# AI Example 194: Validate required keys
def missing_keys(obj: Mapping[str, Any], required: list[str]) -> list[str]:
    return [key for key in required if key not in obj]


def test_194_validate_required_keys() -> None:
    reply = {"name": "Ada", "age": 36}
    assert missing_keys(reply, ["name", "age"]) == []
    assert missing_keys(reply, ["name", "email", "phone"]) == ["email", "phone"]
    assert missing_keys({}, ["x"]) == ["x"]
    # Reporting *all* missing keys at once makes a better retry message than failing on the first


# AI Example 195: Coerce strings to int, float or bool
TRUE_WORDS = {"true", "yes", "y", "1"}
FALSE_WORDS = {"false", "no", "n", "0"}


def coerce(value: object, target: type) -> int | float | bool:
    """Models often return numbers and flags as strings; convert strictly or raise."""
    if target is bool:
        if isinstance(value, bool):
            return value
        word = str(value).strip().lower()
        if word in TRUE_WORDS:
            return True
        if word in FALSE_WORDS:
            return False
        raise ValueError(f"cannot read {value!r} as bool")
    if target is int:
        return int(str(value).strip())  # int("3.5") raises, we do not silently truncate
    if target is float:
        return float(str(value).strip())
    raise TypeError(f"unsupported target type {target}")


def test_195_type_coercion() -> None:
    cases: list[tuple[object, type, object]] = [
        ("42", int, 42),
        (" 7 ", int, 7),
        ("3.5", float, 3.5),
        (2, float, 2.0),
        ("yes", bool, True),
        ("No", bool, False),
    ]
    for raw, target, expected in cases:
        result = coerce(raw, target)
        assert result == expected
        assert type(result) is target  # exact type, not just an equal value
    for raw, target in [("abc", int), ("3.5", int), ("maybe", bool), ("", float)]:
        with pytest.raises(ValueError):
            coerce(raw, target)
    with pytest.raises(TypeError):
        coerce("x", list)


# AI Example 196: Default values for missing optional keys
def apply_defaults(obj: Mapping[str, Any], defaults: Mapping[str, Any]) -> dict[str, Any]:
    """Fill in missing (or null) keys without mutating either input."""
    merged = copy.deepcopy(dict(defaults))
    merged.update({k: v for k, v in obj.items() if v is not None})
    return merged


def test_196_defaults_for_optional_keys() -> None:
    defaults = {"language": "en", "tags": [], "confidence": 0.5}
    reply = {"language": "fr", "confidence": None}
    result = apply_defaults(reply, defaults)
    assert result == {"language": "fr", "tags": [], "confidence": 0.5}  # null -> default
    assert reply == {"language": "fr", "confidence": None}  # input untouched
    result["tags"].append("x")
    assert defaults["tags"] == []  # deepcopy: shared mutable defaults are a classic bug


# AI Example 197: Enum constraint checking
class Sentiment(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


def parse_sentiment(raw: str) -> Sentiment:
    """Map a model's label onto the allowed set or explain what was allowed."""
    try:
        return Sentiment(raw.strip().lower())
    except ValueError:
        allowed = ", ".join(s.value for s in Sentiment)
        raise ValueError(f"{raw!r} is not one of: {allowed}") from None


def test_197_enum_constraint() -> None:
    assert parse_sentiment("  Positive ") is Sentiment.POSITIVE
    assert parse_sentiment("NEUTRAL") == "neutral"  # StrEnum members compare equal to strings
    with pytest.raises(ValueError, match="positive, negative, neutral"):
        parse_sentiment("mixed")
    assert {s.value for s in Sentiment} == {"positive", "negative", "neutral"}


# AI Example 198: Retry loop with a scripted fake model (bad, then good)
class ScriptedModel:
    """Deterministic stand-in for an LLM: replays canned replies and records prompts."""

    def __init__(self, replies: list[str]) -> None:
        self._replies = list(replies)
        self.prompts: list[str] = []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if len(self.prompts) > len(self._replies):
            raise IndexError("scripted model ran out of replies")
        return self._replies[len(self.prompts) - 1]


def generate_json(
    model: Callable[[str], str], prompt: str, max_attempts: int = 3
) -> dict[str, Any] | None:
    """Call the model until it returns a JSON object; None if every attempt fails."""
    for _ in range(max_attempts):
        try:
            data = json.loads(model(prompt))
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict):
            return data
    return None


def test_198_retry_with_scripted_model() -> None:
    model = ScriptedModel(["Sure! Here it is: {oops", '{"label": "positive"}'])
    assert generate_json(model, "classify") == {"label": "positive"}
    assert len(model.prompts) == 2  # one failure, one success, no extra calls
    # When every reply is bad we get None after exactly max_attempts calls
    always_bad = ScriptedModel(["x"] * 5)
    assert generate_json(always_bad, "classify", max_attempts=3) is None
    assert len(always_bad.prompts) == 3


# AI Example 199: Error-feedback message builder
def build_feedback(bad_output: str, error: json.JSONDecodeError, max_snippet: int = 40) -> str:
    """Tell the model what went wrong and where, quoting only a short snippet."""
    return (
        f"Your previous reply was not valid JSON: {error.msg} "
        f"(line {error.lineno}, column {error.colno}).\n"
        f"Start of your reply: {bad_output[:max_snippet]!r}\n"
        "Return only one valid JSON object and no other text."
    )


def test_199_error_feedback_message() -> None:
    bad = '{\n  "a": 1\n  "b": 2\n}'
    with pytest.raises(json.JSONDecodeError) as info:
        json.loads(bad)
    message = build_feedback(bad, info.value)
    assert "line 3, column 3" in message
    assert info.value.msg in message
    assert message.endswith("no other text.")
    # Long outputs are cut so the retry prompt does not balloon
    long_bad = '{"a": ' + "x" * 500
    with pytest.raises(json.JSONDecodeError) as info2:
        json.loads(long_bad)
    assert "x" * 100 not in build_feedback(long_bad, info2.value)


# AI Example 200: Bounded retries raising RuntimeError
def repair_loop(model: Callable[[str], str], prompt: str, max_retries: int = 2) -> dict[str, Any]:
    """Ask, validate, and re-ask with error feedback; give up after 1 + max_retries calls."""
    attempts = 1 + max_retries
    current_prompt = prompt
    last_error: json.JSONDecodeError | None = None
    for _ in range(attempts):
        reply = model(current_prompt)
        try:
            data = json.loads(reply)
        except json.JSONDecodeError as exc:
            last_error = exc
            current_prompt = f"{prompt}\n\n{build_feedback(reply, exc)}"
            continue
        if isinstance(data, dict):
            return data
        current_prompt = f"{prompt}\n\nReturn a JSON object, not {type(data).__name__}."
    detail = last_error.msg if last_error else "reply was not a JSON object"
    raise RuntimeError(f"no valid JSON after {attempts} attempts: {detail}")


def test_200_bounded_retries_raise_runtime_error() -> None:
    # Recovery: the second prompt carries the error feedback from the first reply
    model = ScriptedModel(["{bad", '{"ok": true}'])
    assert repair_loop(model, "Give JSON") == {"ok": True}
    assert model.prompts[0] == "Give JSON"
    assert "not valid JSON" in model.prompts[1]
    # Give-up: the loop is bounded, so a stubborn model cannot hang the pipeline
    stubborn = ScriptedModel(["nope"] * 10)
    with pytest.raises(RuntimeError, match="after 3 attempts"):
        repair_loop(stubborn, "Give JSON", max_retries=2)
    assert len(stubborn.prompts) == 3
    # A valid-but-wrong-shape reply (a list) also counts as a failed attempt
    listy = ScriptedModel(["[1, 2]"] * 2)
    with pytest.raises(RuntimeError, match="not a JSON object"):
        repair_loop(listy, "Give JSON", max_retries=1)
