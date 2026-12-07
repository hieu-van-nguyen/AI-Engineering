"""Pydantic v2 for validating structured LLM output: schemas, coercion, errors, JSON, tool schemas.

AI Examples 401-410.

LLMs return text. Before any downstream code trusts that text, parse it into a typed model
so malformed replies fail loudly at the boundary instead of deep inside your pipeline.

Run with: pytest m1-foundations/examples_ai/test_ai_41_pydantic_llm_output.py -q
"""

import json
from typing import Any, Literal

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


# AI Example 401: Define an LLM answer schema with BaseModel
class LLMAnswer(BaseModel):
    """The shape we ask the model to reply with (e.g. via JSON mode)."""

    answer: str
    confidence: float
    sources: list[str]


def test_401_basemodel_answer_schema() -> None:
    reply = LLMAnswer(answer="Paris", confidence=0.93, sources=["wiki/France"])
    assert reply.answer == "Paris"
    assert reply.confidence == 0.93
    assert reply.sources == ["wiki/France"]
    # The schema is introspectable: field names come from the annotations
    assert list(LLMAnswer.model_fields) == ["answer", "confidence", "sources"]


# AI Example 402: model_validate coerces compatible types (lax mode)
def test_402_model_validate_coercion() -> None:
    # Models often emit numbers as strings; lax mode converts what is safely convertible
    raw: dict[str, Any] = {"answer": "42", "confidence": "0.75", "sources": ("a", "b")}
    parsed = LLMAnswer.model_validate(raw)
    assert parsed.confidence == pytest.approx(0.75)
    assert isinstance(parsed.confidence, float)
    assert parsed.sources == ["a", "b"]  # tuple -> list
    # ...but pydantic v2 does NOT turn an int into a str: that is a real schema violation
    with pytest.raises(ValidationError) as exc_info:
        LLMAnswer.model_validate({"answer": 42, "confidence": 0.5, "sources": []})
    assert exc_info.value.errors()[0]["type"] == "string_type"


# AI Example 403: Read ValidationError.errors() loc and type
class SimpleAnswer(BaseModel):
    answer: str
    confidence: float


def test_403_validation_error_loc_and_type() -> None:
    with pytest.raises(ValidationError) as exc_info:
        SimpleAnswer.model_validate({"confidence": "high"})
    err = exc_info.value
    assert err.error_count() == 2
    # loc is a tuple path to the offending field; type is a stable machine-readable code
    by_loc = {e["loc"]: e["type"] for e in err.errors()}
    assert by_loc == {("answer",): "missing", ("confidence",): "float_parsing"}
    # These (loc, type) pairs are what you feed back to the model in a "fix your JSON" retry


# AI Example 404: Literal and Field(ge/le) constrain model output
class Classification(BaseModel):
    label: Literal["positive", "negative", "neutral"]
    confidence: float = Field(ge=0.0, le=1.0)


def test_404_literal_and_field_bounds() -> None:
    ok = Classification(label="positive", confidence=1.0)
    assert ok.label == "positive"

    with pytest.raises(ValidationError) as bad_label:
        Classification.model_validate({"label": "happy", "confidence": 0.5})
    assert bad_label.value.errors()[0]["type"] == "literal_error"

    with pytest.raises(ValidationError) as too_high:
        Classification.model_validate({"label": "neutral", "confidence": 1.5})
    assert too_high.value.errors()[0]["type"] == "less_than_equal"

    with pytest.raises(ValidationError) as too_low:
        Classification.model_validate({"label": "neutral", "confidence": -0.1})
    assert too_low.value.errors()[0]["type"] == "greater_than_equal"


# AI Example 405: field_validator with @classmethod cleans and checks a field
class CleanAnswer(BaseModel):
    answer: str

    @field_validator("answer")
    @classmethod
    def strip_and_require_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("answer must not be empty")
        return cleaned


def test_405_field_validator_classmethod() -> None:
    assert CleanAnswer(answer="  Paris \n").answer == "Paris"  # models love trailing newlines
    with pytest.raises(ValidationError) as exc_info:
        CleanAnswer(answer="   ")
    (error,) = exc_info.value.errors()
    assert error["type"] == "value_error"
    assert error["loc"] == ("answer",)
    assert "answer must not be empty" in error["msg"]


# AI Example 406: model_validate_json parses a raw model reply string
def test_406_model_validate_json_on_reply() -> None:
    reply_text = '{"answer": "Paris", "confidence": 0.9, "sources": ["wiki"]}'
    parsed = LLMAnswer.model_validate_json(reply_text)
    assert parsed == LLMAnswer(answer="Paris", confidence=0.9, sources=["wiki"])

    # A reply truncated by max_tokens is invalid JSON, reported with a distinct error type
    with pytest.raises(ValidationError) as exc_info:
        LLMAnswer.model_validate_json('{"answer": "Par')
    assert exc_info.value.errors()[0]["type"] == "json_invalid"


# AI Example 407: model_dump and model_dump_json round trip
class Record(BaseModel):
    prompt: str
    completion: str
    note: str | None = None


def test_407_dump_round_trip() -> None:
    record = Record(prompt="2+2?", completion="4")
    assert record.model_dump() == {"prompt": "2+2?", "completion": "4", "note": None}
    assert record.model_dump(exclude_none=True) == {"prompt": "2+2?", "completion": "4"}

    as_json = record.model_dump_json()
    assert json.loads(as_json) == record.model_dump()  # valid JSON text
    assert Record.model_validate_json(as_json) == record  # lossless round trip
    # Typical use: append one record per line to a JSONL fine-tuning / eval file


# AI Example 408: model_json_schema builds a tool definition for function calling
class SearchArgs(BaseModel):
    """Arguments for the search tool."""

    query: str = Field(description="Search text")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of results")


def test_408_json_schema_for_tool_definition() -> None:
    schema = SearchArgs.model_json_schema()
    assert schema["required"] == ["query"]  # fields with defaults are not required
    assert schema["properties"]["query"]["type"] == "string"
    assert schema["properties"]["top_k"]["minimum"] == 1
    assert schema["properties"]["top_k"]["maximum"] == 20
    assert schema["properties"]["top_k"]["default"] == 5

    # Chat APIs take the JSON schema as the tool's "parameters"
    tool = {
        "type": "function",
        "function": {"name": "search", "description": "Search the docs", "parameters": schema},
    }
    assert json.loads(json.dumps(tool)) == tool  # fully JSON-serialisable


# AI Example 409: Optional fields and default_factory avoid shared mutable defaults
class Reply(BaseModel):
    text: str
    citations: list[str] = Field(default_factory=list)
    followup: str | None = None
    metadata: dict[str, str] = Field(default_factory=dict)


def test_409_optional_and_default_factory() -> None:
    first = Reply(text="hi")
    second = Reply(text="yo")
    first.citations.append("doc-1")
    assert second.citations == []  # each instance gets its own list
    assert first.followup is None
    # The model remembers which fields the caller actually supplied
    assert first.model_fields_set == {"text"}
    # Mutating a defaulted field afterwards does not mark it as "set"
    assert first.model_dump(exclude_unset=True) == {"text": "hi"}
    assert Reply.model_validate({"text": "x", "followup": "more?"}).followup == "more?"


class Lenient(BaseModel):
    answer: str


# AI Example 410: strict mode and extra='forbid' reject sloppy model output
class StrictAnswer(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    answer: str
    confidence: float


def test_410_strict_and_extra_forbid() -> None:
    assert StrictAnswer.model_validate({"answer": "x", "confidence": 0.9}).confidence == 0.9

    with pytest.raises(ValidationError) as as_string:
        StrictAnswer.model_validate({"answer": "x", "confidence": "0.9"})  # no str -> float
    assert as_string.value.errors()[0]["type"] == "float_type"

    # Hallucinated extra keys are rejected instead of silently dropped
    payload = {"answer": "x", "confidence": 0.9, "reasoning": "because"}
    with pytest.raises(ValidationError) as extra:
        StrictAnswer.model_validate(payload)
    assert extra.value.errors()[0]["type"] == "extra_forbidden"
    assert extra.value.errors()[0]["loc"] == ("reasoning",)

    # Default config ignores extras: handy for exploration, risky in production
    assert not hasattr(Lenient.model_validate(payload), "reasoning")
