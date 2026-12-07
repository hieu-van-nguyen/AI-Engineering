# Pydantic for AI Engineers

Pydantic (v2) validates data against Python type hints. For AI work it is the standard tool for:

- Validating and parsing **LLM output** (structured JSON).
- Defining **tool / function-calling schemas**.
- Validating **API request and response** bodies (FastAPI is built on it).
- Loading typed **configuration and secrets**.
- Defining typed records in RAG, agents, and eval pipelines.

All examples target Pydantic 2.x (this project pins `pydantic>=2.14.1`). Run them with `uv run python`.

## Contents

1. The core idea
2. Defining models
3. Types, constraints, and `Field`
4. Validation: coercion, strict mode, errors
5. Parsing and serialising
6. Validators
7. Nested models, lists, unions
8. JSON Schema and tool calling
9. Validating LLM output (the most important section)
10. Settings and secrets
11. Model configuration
12. Computed fields and custom serialisation
13. `TypeAdapter`
14. Performance and gotchas
15. v1 to v2 cheat sheet
16. Exercises

---

## 1. The core idea

A normal class trusts its inputs. A Pydantic model **checks and converts** them.

```python
from typing import Literal

from pydantic import BaseModel


class Ticket(BaseModel):
    id: int
    title: str
    priority: Literal["low", "medium", "high"]
    tags: list[str] = []


t = Ticket(id="7", title="Login bug", priority="high")   # "7" -> 7
print(t)                      # id=7 title='Login bug' priority='high' tags=[]
print(t.id + 1)               # 8: really an int now
```

If the data is wrong you get a precise error instead of a bug three layers later:

```python
from pydantic import ValidationError

try:
    Ticket(id="abc", title="x", priority="urgent")
except ValidationError as e:
    print(e.error_count())    # 2
    for err in e.errors():
        print(err["loc"], err["type"], err["msg"])
```

Mental model: **type hints become runtime contracts**, enforced at the boundary where untrusted data enters your program.

---

## 2. Defining models

```python
from pydantic import BaseModel


class User(BaseModel):
    name: str                      # required
    age: int = 18                  # optional with default
    email: str | None = None       # optional, may be None
    tags: list[str] = []           # safe: Pydantic copies mutable defaults


u = User(name="Ada")
print(u.name, u.age, u.email)

u.age = 30                         # mutation is allowed by default
print(u.model_fields_set)          # {'name', 'age'}: fields explicitly set
```

Rules:

- A field with no default is **required**.
- `X | None` with no default is still required (it may be `None`, but you must pass it). Give it `= None` to make it optional.
- Models are classes: methods, inheritance, and dunder methods all work.

```python
class Admin(User):
    permissions: list[str] = ["read"]

    def can(self, perm: str) -> bool:
        return perm in self.permissions
```

---

## 3. Types, constraints, and `Field`

Pydantic understands standard typing constructs.

```python
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, HttpUrl, SecretStr


class Role(str, Enum):
    user = "user"
    assistant = "assistant"


class Example(BaseModel):
    n: int
    ratio: float
    price: Decimal
    when: datetime
    ident: UUID
    role: Role
    mode: Literal["fast", "slow"]
    meta: dict[str, Any]
    pair: tuple[int, str]
    unique: set[int]
    url: HttpUrl
    token: SecretStr
```

(`EmailStr` needs the extra: `uv add "pydantic[email]"`.)

### `Field` for constraints, metadata, and aliases

```python
from pydantic import BaseModel, Field


class Prompt(BaseModel):
    text: str = Field(min_length=1, max_length=4000, description="User prompt")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, gt=0, le=8192)
    stop: list[str] = Field(default_factory=list, max_length=4)
    model_name: str = Field(default="small", alias="model")


p = Prompt(text="hi", model="large")          # populate via alias
print(p.model_name)                           # large
```

Common constraints:

| Constraint | Applies to |
| --- | --- |
| `gt`, `ge`, `lt`, `le`, `multiple_of` | numbers |
| `min_length`, `max_length`, `pattern` | strings, lists, sets |
| `description`, `examples`, `title` | schema docs (shown to LLMs in tool schemas) |
| `alias`, `validation_alias`, `serialization_alias` | field name mapping |
| `default`, `default_factory` | defaults |

### `Annotated` for reusable types

```python
from typing import Annotated

from pydantic import BaseModel, Field

Probability = Annotated[float, Field(ge=0, le=1)]
NonEmpty = Annotated[str, Field(min_length=1)]


class Score(BaseModel):
    label: NonEmpty
    p: Probability
```

### Secrets

```python
from pydantic import BaseModel, SecretStr


class Creds(BaseModel):
    api_key: SecretStr


c = Creds(api_key="sk-123")
print(c)                                      # api_key=SecretStr('**********')
print(c.api_key.get_secret_value())           # sk-123 (explicit opt-in)
```

`SecretStr` keeps keys out of logs and `repr`.

---

## 4. Validation: coercion, strict mode, errors

### Lax mode (default) coerces sensibly

```python
class M(BaseModel):
    a: int
    b: bool
    c: float


print(M(a="5", b="yes", c="1.5"))             # a=5 b=True c=1.5
print(M(a=5.0, b=1, c=2))                     # a=5 b=True c=2.0
# M(a=5.7, ...) -> error: fractional float is not a valid int
```

### Strict mode refuses coercion

```python
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Strict(BaseModel):
    model_config = ConfigDict(strict=True)
    n: int


try:
    Strict(n="5")
except ValidationError as e:
    print(e.errors()[0]["type"])              # int_type

class Mixed(BaseModel):
    n: int = Field(strict=True)               # strict per field
    m: int                                    # lax
```

Use strict mode when silent conversion would hide bugs. For LLM output, lax is usually more practical (models often return `"3"` instead of `3`).

### Reading errors

```python
try:
    Ticket(id="x", title=1, priority="nope")
except ValidationError as e:
    print(e.json(indent=2))                   # machine-readable
    for err in e.errors():
        print(err["loc"], "->", err["msg"])   # e.g. ('id',) -> Input should be a valid integer...
```

Each error has `loc` (path to the bad field), `type` (stable code), `msg`, and `input`. Feed `e.errors()` back to an LLM to ask it to fix its output (see section 9).

---

## 5. Parsing and serialising

```python
t = Ticket(id=1, title="Bug", priority="low", tags=["ui"])

t.model_dump()                    # dict
t.model_dump(exclude={"tags"})    # leave out fields
t.model_dump(exclude_none=True)   # drop None values
t.model_dump(mode="json")         # JSON-safe types (datetimes -> str)
t.model_dump_json(indent=2)       # JSON string

Ticket.model_validate({"id": 1, "title": "Bug", "priority": "low"})        # from dict
Ticket.model_validate_json('{"id": 1, "title": "Bug", "priority": "low"}') # from JSON str

t2 = t.model_copy(update={"title": "Renamed"})                              # copy with changes
```

Prefer `model_validate_json(raw)` over `json.loads` then `model_validate`: it is faster and gives better errors.

| v2 method | Purpose |
| --- | --- |
| `model_validate(obj)` | dict (or object with `from_attributes=True`) to model |
| `model_validate_json(s)` | JSON string to model |
| `model_dump()` / `model_dump_json()` | model to dict / JSON |
| `model_json_schema()` | JSON Schema |
| `model_copy(update=...)` | copy |

Constructing with `Ticket(**data)` also validates. `model_construct(...)` skips validation (only for trusted data).

---

## 6. Validators

### Field validators

```python
from pydantic import BaseModel, field_validator


class Doc(BaseModel):
    title: str
    tags: list[str] = []

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("title must not be blank")
        return v

    @field_validator("tags")
    @classmethod
    def lower_tags(cls, v: list[str]) -> list[str]:
        return sorted({t.lower() for t in v})


print(Doc(title="  Hello ", tags=["B", "a", "b"]))   # title='Hello' tags=['a', 'b']
```

### `mode="before"`: clean raw input first

LLMs often wrap values or return strings where you want lists.

```python
from pydantic import BaseModel, field_validator


class Query(BaseModel):
    keywords: list[str]

    @field_validator("keywords", mode="before")
    @classmethod
    def split_csv(cls, v):
        if isinstance(v, str):
            return [k.strip() for k in v.split(",") if k.strip()]
        return v


print(Query(keywords="a, b, c").keywords)             # ['a', 'b', 'c']
```

### Model validators (cross-field rules)

```python
from pydantic import BaseModel, model_validator


class Range(BaseModel):
    low: int
    high: int

    @model_validator(mode="after")
    def check_order(self) -> "Range":
        if self.low > self.high:
            raise ValueError("low must be <= high")
        return self


Range(low=1, high=5)
```

Validators run after built-in type validation (unless `mode="before"`). Raise `ValueError` or `AssertionError`; Pydantic wraps it into a `ValidationError`.

---

## 7. Nested models, lists, unions

```python
from typing import Literal

from pydantic import BaseModel


class Source(BaseModel):
    url: str
    score: float


class Answer(BaseModel):
    text: str
    sources: list[Source] = []


a = Answer.model_validate(
    {"text": "42", "sources": [{"url": "https://x.dev", "score": "0.9"}]}
)
print(a.sources[0].score)                              # 0.9
```

Errors report the full path: `('sources', 0, 'score')`.

### Discriminated unions (agents and tool calls)

When a field can be one of several shapes, a **discriminator** picks the right model fast and gives clean errors.

```python
from typing import Annotated, Literal

from pydantic import BaseModel, Field


class SearchTool(BaseModel):
    tool: Literal["search"]
    query: str


class CalcTool(BaseModel):
    tool: Literal["calc"]
    expression: str


ToolCall = Annotated[SearchTool | CalcTool, Field(discriminator="tool")]


class Step(BaseModel):
    call: ToolCall


s = Step.model_validate({"call": {"tool": "calc", "expression": "2+2"}})
print(type(s.call).__name__)                           # CalcTool
```

### Recursive models

```python
class Node(BaseModel):
    name: str
    children: list["Node"] = []


tree = Node.model_validate({"name": "root", "children": [{"name": "leaf"}]})
```

---

## 8. JSON Schema and tool calling

Models generate JSON Schema, which is what LLM providers need for tool/function definitions and structured output.

```python
import json

from pydantic import BaseModel, Field


class GetWeather(BaseModel):
    """Get the current weather for a city."""

    city: str = Field(description="City name, e.g. 'Paris'")
    unit: str = Field(default="celsius", description="celsius or fahrenheit")


print(json.dumps(GetWeather.model_json_schema(), indent=2))
```

Build an Anthropic-style tool definition from the model:

```python
def to_tool(model: type[BaseModel]) -> dict:
    return {
        "name": model.__name__,
        "description": (model.__doc__ or "").strip(),
        "input_schema": model.model_json_schema(),
    }


tools = [to_tool(GetWeather)]
```

Pass it as `tools=tools` to `client.messages.create(...)`. When the model replies with a `tool_use` block, validate its `input` with the same class:

```python
args = GetWeather.model_validate({"city": "Paris"})     # block.input in real code
```

Tips:

- Docstrings and `Field(description=...)` become the descriptions the LLM reads. Write them for the model.
- Keep schemas small and flat; deeply nested schemas reduce reliability.
- Use `Literal` or `Enum` for closed sets of choices.

---

## 9. Validating LLM output

This is the daily use case: ask for JSON, validate it, retry on failure.

### Step 1: define the target shape

```python
from typing import Literal

from pydantic import BaseModel, Field


class Triage(BaseModel):
    category: Literal["bug", "feature", "question"]
    priority: Literal["low", "medium", "high"]
    summary: str = Field(max_length=120)
    confidence: float = Field(ge=0, le=1)
```

### Step 2: extract JSON from a messy reply

Models sometimes wrap JSON in prose or code fences.

```python
import re


FENCE = "`" * 3                                       # a markdown code fence


def extract_json(text: str) -> str:
    fenced = re.search(rf"{FENCE}(?:json)?\s*(\{{.*?\}})\s*{FENCE}", text, re.S)
    if fenced:
        return fenced.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        return text[start : end + 1]
    return text
```

### Step 3: validate with a repair loop

```python
from collections.abc import Callable

from pydantic import ValidationError


def get_structured(
    ask: Callable[[str], str],
    prompt: str,
    model: type[BaseModel],
    retries: int = 2,
):
    schema = model.model_json_schema()
    message = f"{prompt}\n\nReply with JSON only matching this schema:\n{schema}"
    for attempt in range(retries + 1):
        raw = ask(message)
        try:
            return model.model_validate_json(extract_json(raw))
        except ValidationError as e:
            message = (
                f"{prompt}\n\nYour previous reply was invalid:\n{raw}\n\n"
                f"Validation errors:\n{e.errors(include_url=False)}\n\n"
                "Return corrected JSON only."
            )
    raise RuntimeError("model never produced valid output")
```

Test it without a network by faking the model:

```python
replies = iter(
    [
        "Sure! Here you go: {\"category\": \"bug\", \"priority\": \"urgent\"}",
        f'{FENCE}json\n{{"category": "bug", "priority": "high", "summary": "Crash on login", "confidence": 0.9}}\n{FENCE}',
    ]
)
result = get_structured(lambda _msg: next(replies), "Triage this ticket", Triage)
print(result)
```

The first reply fails (bad `priority`, missing fields), the second passes. In production, `ask` wraps `client.messages.create(...)`.

### Notes

- Many providers also offer native structured output or tool-use modes. Use them when available, and still validate with Pydantic as the final gate.
- Log validation failures: they are the best signal for improving prompts.
- Never `eval` model output. Parse JSON only.

---

## 10. Settings and secrets

`pydantic-settings` loads typed config from environment variables and `.env`.

```bash
uv add pydantic-settings
```

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: SecretStr
    anthropic_base_url: str = "https://api.anthropic.com"
    anthropic_model: str = "claude-sonnet-4-5"
    max_tokens: int = 1024


settings = Settings()                                  # reads ANTHROPIC_API_KEY, etc.
client_key = settings.anthropic_api_key.get_secret_value()
```

Benefits over `os.getenv`: missing required values fail at startup with a clear error, numbers and booleans are converted, and secrets are masked in logs. Environment variable names match field names case-insensitively. Keep `.env` out of git (it is in this repo's `.gitignore`).

---

## 11. Model configuration

```python
from pydantic import BaseModel, ConfigDict


class Strictish(BaseModel):
    model_config = ConfigDict(
        extra="forbid",             # reject unknown fields ("ignore" is the default)
        frozen=True,                # immutable and hashable
        str_strip_whitespace=True,  # strip all str fields
        validate_assignment=True,   # re-validate on attribute assignment
        populate_by_name=True,      # allow field name as well as alias
        use_enum_values=True,       # store enum .value instead of the member
        from_attributes=True,       # read from objects (ORM/dataclass style)
    )

    name: str
```

| Option | Why an AI engineer cares |
| --- | --- |
| `extra="forbid"` | Catch hallucinated or misspelled keys in LLM output |
| `extra="ignore"` | Tolerate extra keys from a provider API |
| `frozen=True` | Immutable messages and cache keys |
| `validate_assignment=True` | Keep invariants when code mutates a model |
| `strict=True` | Disable coercion |

Use `extra="forbid"` on schemas you send to an LLM so the JSON Schema gets `additionalProperties: false`.

---

## 12. Computed fields and custom serialisation

```python
from pydantic import BaseModel, computed_field, field_serializer
from datetime import datetime


class Run(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    started: datetime

    @computed_field
    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @field_serializer("started")
    def ser_started(self, v: datetime) -> str:
        return v.strftime("%Y-%m-%d %H:%M")


r = Run(prompt_tokens=10, completion_tokens=5, started="2026-10-25T10:30:00")
print(r.model_dump())      # includes total_tokens and the formatted date
```

---

## 13. `TypeAdapter`

Validate things that are not models: lists of models, dicts, plain types.

```python
from pydantic import BaseModel, TypeAdapter


class Item(BaseModel):
    name: str
    qty: int


adapter = TypeAdapter(list[Item])
items = adapter.validate_json('[{"name": "a", "qty": "2"}, {"name": "b", "qty": 3}]')
print(items)
print(adapter.dump_json(items))
print(TypeAdapter(int).validate_python("42"))
```

Handy when an LLM returns a top-level JSON array.

---

## 14. Performance and gotchas

- Pydantic v2's core is written in Rust; validation is fast. Build `TypeAdapter`s once, not inside hot loops.
- Models are not dataclasses: use `BaseModel` for untrusted input, `@dataclass` for trusted internal records.
- Lax mode coerces: `"true"` becomes `True`, `"5"` becomes `5`. Use `strict` when that is dangerous.
- `X | None` without a default is still **required**.
- `model_dump()` returns Python objects; use `mode="json"` or `model_dump_json()` for JSON-safe output.
- Mutating a model does **not** re-validate unless `validate_assignment=True`.
- Forward references (`list["Node"]`) work for recursive models; call `Model.model_rebuild()` if you define models out of order.
- Field names starting with `model_` conflict with Pydantic's namespace. Rename them, or set `protected_namespaces=()` in `model_config`.
- Do not catch `ValueError` and swallow it: `ValidationError` subclasses it. Catch `ValidationError` explicitly.
- `json.loads` first and `model_validate` second works, but `model_validate_json` is faster and keeps better error context.

---

## 15. v1 to v2 cheat sheet

Older tutorials and libraries still use v1 names.

| v1 | v2 |
| --- | --- |
| `parse_obj(d)` | `model_validate(d)` |
| `parse_raw(s)` | `model_validate_json(s)` |
| `.dict()` | `.model_dump()` |
| `.json()` | `.model_dump_json()` |
| `.copy(update=...)` | `.model_copy(update=...)` |
| `schema()` | `model_json_schema()` |
| `@validator` | `@field_validator` (needs `@classmethod`) |
| `@root_validator` | `@model_validator` |
| `class Config:` | `model_config = ConfigDict(...)` |
| `Optional[int]` (implied default `None`) | `int \| None = None` (default must be explicit) |
| `BaseSettings` in `pydantic` | `pydantic_settings.BaseSettings` |

---

## 16. Exercises

1. Define `Message(role: Literal["system", "user", "assistant"], content: str)` and a `Conversation` model holding `list[Message]`. Validate a JSON payload with one bad role and read the error `loc`.
2. Add a `model_validator` to `Conversation` that requires the first message to be from `system` or `user`.
3. Create a `Product` model with `price: Decimal` (`gt=0`), `sku: str` (pattern `^[A-Z]{3}-\d{4}$`), and `tags` normalised to lowercase by a validator.
4. Make a discriminated union of `SearchTool`, `CalcTool`, and `FinishTool`. Validate a list of steps using `TypeAdapter`.
5. Generate the JSON Schema for `Triage` (section 9) and wrap it in a tool definition. Print it.
6. Extend `get_structured` to log each failed attempt and stop early if the same error repeats twice.
7. Use `pydantic-settings` to load `ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`, and `ANTHROPIC_MODEL` from `.env`. Confirm `print(settings)` masks the key.
8. Convert `Ticket` from `ticket.py` to forbid extra fields, then pass an unexpected `severity` key and observe the failure.

## Summary

| Concept | Remember |
| --- | --- |
| `BaseModel` | Type hints become validated, parsed data |
| `Field` | Constraints, aliases, descriptions |
| `model_validate_json` | Parse and validate raw JSON in one step |
| `ValidationError` | Structured errors you can feed back to an LLM |
| Validators | Clean (`before`) and check (`after`) data |
| Discriminated unions | Safe parsing of tool calls and agent steps |
| `model_json_schema()` | Tool and function-calling schemas |
| `BaseSettings` / `SecretStr` | Typed config, safe secrets |
| `extra="forbid"` | Reject hallucinated keys |
| `TypeAdapter` | Validate non-model types such as lists |
