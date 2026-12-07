# mypy for AI Engineers

`mypy` is a **static type checker** for Python. It reads your type hints, without running the code, and reports places where the types do not line up.

For AI engineering this matters because:

- LLM apps pass lots of loosely shaped data (dicts, JSON, tool arguments). Types make the shapes explicit and catch mistakes before a paid API call does.
- Pipelines are long. A wrong type in step 2 often surfaces as a confusing crash in step 7.
- Refactoring prompts, tools, and providers is safer when the checker tells you every call site you broke.
- Pydantic, FastAPI, and the Anthropic/OpenAI SDKs are built around type hints, so mypy gets the most out of them.

Message wording below is typical; it varies slightly between mypy versions.

## Contents

1. What mypy does and does not do
2. Install and run
3. Reading mypy output
4. Annotation essentials
5. `None` and `Optional` narrowing
6. `Any`, `object`, and `cast`
7. Structured data: `TypedDict`, `Literal`, dataclasses, Pydantic
8. Callables, generics, and Protocols
9. Overloads
10. Configuration (`pyproject.toml`)
11. Strict mode and the flags that matter
12. Third-party libraries, stubs, and untyped code
13. Silencing errors responsibly
14. Typing common AI-engineering code
15. CI and pre-commit
16. Adopting mypy gradually
17. mypy vs pyright
18. Error code cheat sheet
19. Pitfalls
20. Exercises

---

## 1. What mypy does and does not do

| mypy does | mypy does not |
| --- | --- |
| Check annotated code for type consistency | Run your code |
| Infer types of locals from assignments | Enforce types at runtime |
| Catch `None` misuse, wrong argument types, missing attributes | Validate data that comes from outside (JSON, LLM replies) |
| Verify that calls match function signatures | Find logic bugs or bad prompts |

```python
def add(a: int, b: int) -> int:
    return a + b

print(add("1", "2"))      # runs fine at runtime (prints 12), but mypy rejects it
```

Key idea: **type hints are not enforced at runtime.** To validate untrusted data at runtime use Pydantic (see `pydantic.md`); to check your own code statically use mypy. They complement each other: Pydantic guards the boundary, mypy checks the inside.

Gradual typing: unannotated code is treated as `Any` and mostly skipped, so you can adopt mypy file by file.

---

## 2. Install and run

This project uses `uv`:

```bash
uv add --dev mypy
uv run mypy m1-foundations          # check a folder
uv run mypy m1-foundations/ticket.py  # check a file
uv run mypy .                       # check everything configured
```

Without uv: `pip install mypy` then `mypy path/`.

Useful commands:

```bash
uv run mypy --strict m1-foundations          # strictest checks
uv run mypy --python-version 3.13 .           # target a Python version
uv run mypy --show-error-codes .              # show [codes] (on by default in new versions)
uv run mypy --pretty .                        # multi-line errors with source context
uv run mypy --install-types .                 # offer to install missing stub packages
uv run dmypy run -- .                         # daemon mode: much faster re-checks
```

Exit code is `0` when clean and `1` when errors are found, which is what CI uses.

---

## 3. Reading mypy output

```python
# demo.py
def greet(name: str) -> str:
    return "hello " + name

greet(42)
x: int = "a"
```

```text
demo.py:4: error: Argument 1 to "greet" has incompatible type "int"; expected "str"  [arg-type]
demo.py:5: error: Incompatible types in assignment (expression has type "str", variable has type "int")  [assignment]
Found 2 errors in 1 file (checked 1 source file)
```

Format: `file:line: severity: message  [error-code]`.

- Severity is `error`, `note` (extra hint), or `warning`.
- The **error code** in brackets is what you use to look up the issue or silence it precisely (`# type: ignore[arg-type]`).

### `reveal_type`: ask mypy what it thinks

```python
nums = [1, 2, 3]
reveal_type(nums)                    # mypy prints: Revealed type is "builtins.list[builtins.int]"

def f(x: int | None) -> None:
    reveal_type(x)                   # int | None
    if x is not None:
        reveal_type(x)               # int
```

`reveal_type` is understood by mypy only; remove it before running (it exists at runtime in Python 3.11+ via `typing.reveal_type`, which just prints).

---

## 4. Annotation essentials

```python
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from typing import Any, Literal

count: int = 0
ratio: float = 0.5
name: str = "x"
flag: bool = True
raw: bytes = b""

names: list[str] = []
scores: dict[str, float] = {}
pair: tuple[int, str] = (1, "a")
point: tuple[float, ...] = (1.0, 2.0, 3.0)      # variable-length tuple
ids: set[int] = set()

def top(items: Sequence[str], k: int = 3) -> list[str]:
    return list(items[:k])

def parse(s: str) -> int | None:
    return int(s) if s.isdigit() else None
```

Guidelines:

- Annotate **function signatures** (parameters and return type). Local variables are usually inferred.
- Accept the broadest type you can (`Sequence`, `Iterable`, `Mapping`), return concrete types (`list`, `dict`).
- Use built-in generics (`list[int]`, `dict[str, int]`, `X | None`) on Python 3.10+; older code uses `List`, `Dict`, `Optional`.
- A function with no return value returns `None`: `def f() -> None:`.
- Empty containers need a hint because mypy cannot infer the element type: `items: list[str] = []`.

Inference works from assignment:

```python
n = 5                  # int
s = "a"                # str
xs = [1, 2, 3]         # list[int]
d = {"a": 1.5}         # dict[str, float]
n = "x"                # error: str assigned to int variable
```

Annotating `self`-attributes: assign them (with a type) in `__init__`.

```python
class Cache:
    def __init__(self) -> None:
        self.data: dict[str, str] = {}
```

---

## 5. `None` and `Optional` narrowing

The most common real bug mypy finds: using a value that might be `None`.

```python
import os

key = os.getenv("ANTHROPIC_API_KEY")        # type: str | None
print(key.upper())                           # error: Item "None" of "str | None" has no attribute "upper"  [union-attr]
```

Fix by **narrowing**: mypy understands these checks.

```python
import os

key = os.getenv("ANTHROPIC_API_KEY")

if key is None:
    raise RuntimeError("ANTHROPIC_API_KEY is not set")
print(key.upper())                           # key is str here

if key:                                      # truthiness also narrows (but "" is falsy too)
    print(key.upper())

value = os.environ["ANTHROPIC_API_KEY"]      # str: raises KeyError if missing
default = os.getenv("ANTHROPIC_MODEL", "small")   # str: default makes it non-optional
```

Other narrowing forms:

```python
def size(x: int | str | list[int]) -> int:
    if isinstance(x, int):
        return x
    if isinstance(x, str):
        return len(x)
    return sum(x)                             # remaining type: list[int]
```

Narrowing also works with `assert x is not None`, early `return`/`raise`, `callable(x)`, `x in (...)` on literals, and `match` statements.

`TypeGuard` / `TypeIs` let you write your own narrowing functions:

```python
from typing import Any, TypeGuard

def is_str_list(val: list[Any]) -> TypeGuard[list[str]]:
    return all(isinstance(v, str) for v in val)
```

---

## 6. `Any`, `object`, and `cast`

`Any` switches checking off for that value; everything is allowed and nothing is checked. It spreads silently (an expression involving `Any` is usually `Any`).

```python
from typing import Any, cast

def risky(data: Any) -> int:
    return data["count"] + 1          # no errors, no safety

def safer(data: object) -> int:
    if isinstance(data, dict) and isinstance(data.get("count"), int):
        return data["count"] + 1
    raise ValueError("bad shape")
```

| Type | Meaning |
| --- | --- |
| `Any` | Anything goes; mypy stops checking |
| `object` | Anything is accepted in, but you can do almost nothing with it until you narrow |

Prefer `object` (then narrow) over `Any` for unknown input. For parsed JSON use `dict[str, Any]` at the boundary, then convert into a typed model.

`cast` tells mypy "trust me" with **no runtime check**:

```python
payload = cast(dict[str, int], {"a": 1})     # no validation happens
```

Use `cast` sparingly and only when you truly know the type. A runtime validator (Pydantic, `isinstance`) is safer.

---

## 7. Structured data: `TypedDict`, `Literal`, dataclasses, Pydantic

LLM APIs use dict-shaped data. Give those dicts a type.

### `TypedDict`

```python
from typing import Literal, NotRequired, TypedDict

Role = Literal["system", "user", "assistant"]


class Message(TypedDict):
    role: Role
    content: str
    name: NotRequired[str]            # optional key


def last_user(msgs: list[Message]) -> str | None:
    for m in reversed(msgs):
        if m["role"] == "user":
            return m["content"]
    return None


ok: Message = {"role": "user", "content": "hi"}
bad: Message = {"role": "bot", "content": "hi"}        # error: "role" must be a Role literal
missing: Message = {"role": "user"}                    # error: missing key "content"
```

`TypedDict` costs nothing at runtime (it is still a plain dict), which is why it fits JSON-like API payloads.

### `Literal` and `Enum` for closed sets

```python
from typing import Literal

def set_mode(mode: Literal["fast", "slow"]) -> None: ...

set_mode("fast")
set_mode("medium")                  # error
```

### `Final` and constants

```python
from typing import Final

MAX_TOKENS: Final = 1024
MAX_TOKENS = 2048                   # error: cannot assign to final name
```

### Dataclasses

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Doc:
    id: str
    text: str
    tags: list[str] = field(default_factory=list)


d = Doc("1", "hello")
d.text = "x"                        # error: frozen dataclass attribute is read-only
Doc(id=1, text="x")                 # error: "id" expects str
```

mypy understands the generated `__init__` of dataclasses automatically.

### Pydantic

Pydantic models are typed classes, and pydantic ships a mypy plugin that improves checking of generated `__init__` signatures and field defaults.

```toml
[tool.mypy]
plugins = ["pydantic.mypy"]
```

```python
from pydantic import BaseModel


class Ticket(BaseModel):
    id: int
    title: str


t = Ticket(id=1, title="x")
print(t.id + 1)                     # int: mypy knows
print(t.nope)                       # error: "Ticket" has no attribute "nope"  [attr-defined]
```

Division of labour:

| Layer | Tool |
| --- | --- |
| Untrusted data entering the program | Pydantic validation (runtime) |
| Code that uses the validated models | mypy (static) |

---

## 8. Callables, generics, and Protocols

### Callables

```python
from collections.abc import Callable

Handler = Callable[[str], str]               # takes str, returns str

def apply(h: Handler, text: str) -> str:
    return h(text)

apply(str.upper, "hi")                       # ok
apply(len, "hi")                             # error: len returns int, not str

Callback = Callable[..., None]               # any arguments, returns None
```

### Generics and `TypeVar`

```python
from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


def first(items: Sequence[T]) -> T:
    return items[0]


reveal_type(first([1, 2]))                   # int
reveal_type(first(["a"]))                    # str
```

Python 3.12+ syntax:

```python
def first[T](items: Sequence[T]) -> T:
    return items[0]


class Box[T]:
    def __init__(self, item: T) -> None:
        self.item = item
```

Constrained or bounded variables:

```python
from typing import TypeVar

Num = TypeVar("Num", int, float)                  # exactly int or float
Comparable = TypeVar("Comparable", bound="SupportsLessThan")
```

### Protocols (structural typing)

A `Protocol` describes the methods an object needs, with no inheritance. This is the key tool for swapping LLM providers or faking models in tests.

```python
from typing import Protocol


class LLM(Protocol):
    def complete(self, prompt: str) -> str: ...


class EchoLLM:                              # no base class
    def complete(self, prompt: str) -> str:
        return f"echo: {prompt}"


class BrokenLLM:
    def complete(self, prompt: str, extra: int) -> str:     # wrong signature
        return ""


def run(model: LLM, prompt: str) -> str:
    return model.complete(prompt)


run(EchoLLM(), "hi")                        # ok
run(BrokenLLM(), "hi")                      # error: incompatible type "BrokenLLM"; expected "LLM"
```

Protocol members can also be attributes and properties. Add `@runtime_checkable` if you need `isinstance` checks at runtime.

### Abstract base classes

```python
from abc import ABC, abstractmethod


class Tool(ABC):
    @abstractmethod
    def run(self, arg: str) -> str: ...


Tool()                                      # error: cannot instantiate abstract class
```

### `Self`

```python
from typing import Self


class Builder:
    def __init__(self) -> None:
        self.parts: list[str] = []

    def add(self, p: str) -> Self:          # returns the subclass type when subclassed
        self.parts.append(p)
        return self
```

---

## 9. Overloads

Describe functions whose return type depends on the argument types or values.

```python
from typing import Literal, overload


@overload
def load(path: str, as_text: Literal[True]) -> str: ...
@overload
def load(path: str, as_text: Literal[False]) -> bytes: ...
def load(path: str, as_text: bool) -> str | bytes:
    with open(path, "rb") as f:
        raw = f.read()
    return raw.decode("utf-8") if as_text else raw
```

mypy picks the matching overload at each call site, so callers get `str` or `bytes` precisely without casting. The `@overload` stubs are for the checker; the final definition holds the real code.

---

## 10. Configuration (`pyproject.toml`)

Put config in `pyproject.toml` (or `mypy.ini`) so everyone and CI use the same rules.

```toml
[tool.mypy]
python_version = "3.13"
files = ["m1-foundations"]
plugins = ["pydantic.mypy"]

warn_unused_ignores = true
warn_redundant_casts = true
warn_return_any = true
warn_unreachable = true
no_implicit_optional = true
show_error_codes = true
pretty = true

[[tool.mypy.overrides]]
module = "some_untyped_lib.*"
ignore_missing_imports = true

[[tool.mypy.overrides]]
module = "legacy.*"
ignore_errors = true
```

Per-module overrides let you be strict in new code and relaxed in old code.

Inline per-file control:

```python
# mypy: disallow-untyped-defs
```

---

## 11. Strict mode and the flags that matter

`strict = true` turns on a bundle of checks. Start strict on new projects.

```toml
[tool.mypy]
strict = true
```

Important flags inside it:

| Flag | Effect |
| --- | --- |
| `disallow_untyped_defs` | Every function needs annotations |
| `disallow_incomplete_defs` | No half-annotated functions |
| `disallow_any_generics` | `list` must be `list[int]`, not bare `list` |
| `no_implicit_optional` | `x: int = None` is an error; write `int | None = None` |
| `warn_return_any` | Flag functions that return `Any` where a type was declared |
| `warn_unused_ignores` | Flag `# type: ignore` comments that are no longer needed |
| `check_untyped_defs` | Check the *bodies* of unannotated functions too |
| `strict_equality` | Flag comparisons that can never be true (`1 == "a"`) |
| `disallow_untyped_calls` | Typed code may not call untyped functions |

```python
def f(x):                  # strict: error: Function is missing a type annotation  [no-untyped-def]
    return x

def g(items: list) -> None:   # strict: error: Missing type parameters for generic type "list"  [type-arg]
    ...
```

Even without `strict`, enable at least `check_untyped_defs`, `warn_unused_ignores`, and `no_implicit_optional`.

---

## 12. Third-party libraries, stubs, and untyped code

When you import a package, mypy looks for types in this order:

1. The package itself, if it ships a `py.typed` marker (inline types).
2. A separate **stub package** (`types-requests`, `pandas-stubs`).
3. Otherwise the import is untyped: error `import-untyped` or `import-not-found`.

```text
error: Library stubs not installed for "requests"  [import-untyped]
note: Hint: "python3 -m pip install types-requests"
error: Cannot find implementation or library stub for module named "foo"  [import-not-found]
```

Fixes:

```bash
uv add --dev types-requests types-PyYAML pandas-stubs
uv run mypy --install-types
```

or ignore a library you cannot type, in config:

```toml
[[tool.mypy.overrides]]
module = ["faiss.*", "some_ml_lib.*"]
ignore_missing_imports = true
```

Libraries an AI engineer meets:

| Library | Typing status |
| --- | --- |
| `anthropic`, `openai`, `httpx`, `pydantic` | Ship inline types; work out of the box |
| `numpy` | Typed. Use `numpy.typing.NDArray[np.float64]` for arrays |
| `pandas` | Install `pandas-stubs` |
| `requests`, `PyYAML` | Install `types-requests`, `types-PyYAML` |
| `torch` | Typed, but many dynamic APIs fall back to `Any` |
| Many research libs | Partially typed or untyped: use overrides |

NumPy example:

```python
import numpy as np
from numpy.typing import NDArray


def cosine(u: NDArray[np.float64], v: NDArray[np.float64]) -> float:
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))
```

Wrap untyped libraries behind a small typed function so the untyped part stays isolated:

```python
from typing import Any, cast


def embed(texts: list[str]) -> list[list[float]]:
    raw: Any = untyped_lib.encode(texts)          # untyped call, treated as Any
    return cast(list[list[float]], raw.tolist())   # typed boundary for the rest of your code
```

---

## 13. Silencing errors responsibly

```python
x: int = "a"  # type: ignore                    # silences everything on this line: avoid
x: int = "a"  # type: ignore[assignment]        # silences only that error code: better
```

Rules:

- Always include the error code in brackets.
- Add a comment saying why.
- Turn on `warn_unused_ignores` so stale ignores are reported (`[unused-ignore]`).
- Prefer fixing the types, narrowing, or a typed wrapper over ignoring.
- `# type: ignore` at the top of a file (before any code) skips the whole file; use per-module config overrides instead.

`cast`, `Any`, and `type: ignore` are escape hatches. Each one removes a safety net, so keep them few, small, and at the edges of your code.

---

## 14. Typing common AI-engineering code

### Chat messages and an LLM client

```python
from typing import Literal, Protocol, TypedDict

Role = Literal["system", "user", "assistant"]


class Message(TypedDict):
    role: Role
    content: str


class ChatClient(Protocol):
    def chat(self, messages: list[Message], *, max_tokens: int = 1024) -> str: ...


def ask(client: ChatClient, question: str) -> str:
    msgs: list[Message] = [{"role": "user", "content": question}]
    return client.chat(msgs)


class FakeClient:
    def chat(self, messages: list[Message], *, max_tokens: int = 1024) -> str:
        return "42"


print(ask(FakeClient(), "meaning of life?"))
```

### Parsing JSON into a typed model

```python
import json
from pydantic import BaseModel


class Triage(BaseModel):
    category: str
    confidence: float


def parse_reply(raw: str) -> Triage:
    data = json.loads(raw)                  # type: Any: untrusted
    return Triage.model_validate(data)      # validated and typed from here on
```

### Generators and iterators

```python
from collections.abc import Iterator
from pathlib import Path


def read_lines(path: Path) -> Iterator[str]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")
```

### Async

```python
import asyncio
from collections.abc import Awaitable, Callable


async def gather_limited(
    fn: Callable[[str], Awaitable[str]],
    items: list[str],
    limit: int = 5,
) -> list[str]:
    sem = asyncio.Semaphore(limit)

    async def one(item: str) -> str:
        async with sem:
            return await fn(item)

    return await asyncio.gather(*(one(i) for i in items))
```

Forgetting `await` is a classic bug: mypy reports `"Coroutine[Any, Any, str]" has no attribute ...` or an incompatible type.

### Decorators that preserve signatures

```python
import functools
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def timed(fn: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            print(f"{fn.__name__}: {time.perf_counter() - start:.3f}s")
    return wrapper
```

`ParamSpec` keeps the decorated function's parameter types, so mypy still checks calls to it.

---

## 15. CI and pre-commit

CI step (fails the build on type errors):

```bash
uv run mypy
```

Pre-commit hook (`.pre-commit-config.yaml`):

```yaml
repos:
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        additional_dependencies: ["pydantic"]
```

Notes:

- Pre-commit runs in an isolated environment, so list the packages whose types mypy needs under `additional_dependencies`.
- Pin the mypy version, because new releases add checks and can turn a green build red.
- Use `dmypy` locally for fast feedback in large projects; use plain `mypy` in CI.
- Cache directory `.mypy_cache/` should be in `.gitignore`.

Tests are worth typing too (`def test_x() -> None:`), especially fixtures and mocks.

---

## 16. Adopting mypy gradually

On an existing, untyped codebase:

1. Run `mypy` with defaults; fix import and stub errors first.
2. Add a config with `check_untyped_defs = true`.
3. Turn on `ignore_errors = true` for legacy modules via overrides, then remove them one at a time.
4. Require annotations in **new** modules: override `disallow_untyped_defs = true` for them.
5. Fix `Any` leaks starting at the boundaries (API calls, JSON loading, config).
6. Move to `strict = true` module by module.
7. Add the mypy run to CI once the baseline is green so it cannot regress.

```toml
[[tool.mypy.overrides]]
module = "myapp.new_code.*"
disallow_untyped_defs = true
disallow_any_generics = true
```

---

## 17. mypy vs pyright

| | mypy | pyright (Pylance) |
| --- | --- | --- |
| Implementation | Python | TypeScript |
| Speed | slower (daemon helps) | fast |
| Editor integration | via plugin | built into VS Code (Pylance) |
| Plugins | yes (Pydantic, Django, SQLAlchemy) | no plugin system |
| Strictness | opt-in `--strict` | `strict` / `basic` modes |
| Inference of unannotated code | conservative | more aggressive |

They disagree in edge cases. Many teams use pyright in the editor and mypy in CI, or just one of them. Pick one as the CI source of truth and keep its config in `pyproject.toml`. Newer checkers such as `ty` and `pyrefly` are emerging, but mypy and pyright remain the common choices.

---

## 18. Error code cheat sheet

| Code | Typical message | Usual fix |
| --- | --- | --- |
| `assignment` | Incompatible types in assignment | Fix the value or the annotation |
| `arg-type` | Argument 1 has incompatible type | Pass the right type or widen the parameter |
| `return-value` | Incompatible return value type | Fix the return or the declared type |
| `union-attr` | Item "None" of "X \| None" has no attribute | Narrow with `is None` check |
| `attr-defined` | "X" has no attribute "y" | Typo, or add the attribute or type |
| `call-arg` | Missing positional argument / Too many arguments | Fix the call |
| `index` | Value of type X is not indexable | Narrow or fix the type |
| `operator` | Unsupported operand types for + | Convert types |
| `no-untyped-def` | Function is missing a type annotation | Add annotations |
| `type-arg` | Missing type parameters for generic type | `list[int]` instead of `list` |
| `no-any-return` | Returning Any from function declared to return X | Validate or cast at the boundary |
| `import-untyped` | Library stubs not installed | Install `types-...` or override |
| `import-not-found` | Cannot find implementation or library stub | Install the package or override |
| `override` | Signature incompatible with supertype | Match the base method |
| `abstract` | Cannot instantiate abstract class | Implement abstract methods |
| `unused-ignore` | Unused "type: ignore" comment | Delete the comment |
| `misc` | Many miscellaneous errors | Read the message |

---

## 19. Pitfalls

- **Believing types are enforced at runtime.** They are not; validate external data with Pydantic.
- **`Any` creep.** One `Any` can hide errors across a whole call chain. Watch `warn_return_any` and `disallow_any_generics`.
- **Mutable default arguments** are still a runtime bug that mypy will not always catch.
- **`list[int]` is not `list[float]`.** Containers are invariant: use `Sequence[float]` (covariant) for read-only parameters.

```python
def mean(xs: list[float]) -> float: ...

ints: list[int] = [1, 2]
mean(ints)                    # error: list[int] is not list[float]

from collections.abc import Sequence
def mean2(xs: Sequence[float]) -> float: ...
mean2(ints)                   # ok
```

- **`dict` vs `Mapping`:** accept `Mapping[str, X]` when you only read, for the same reason.
- **`X = None` defaults** without `| None` (an error once `no_implicit_optional` is on).
- **Bare `# type: ignore`** hides future, unrelated errors on that line.
- **Narrowing is lost** after reassignment, inside lambdas and nested functions, or when the value can be mutated between check and use. Assign to a local variable first.
- **Unreachable code is silently skipped** after something mypy believes always raises or returns; enable `warn_unreachable` to see it.
- **Untyped functions are skipped** by default. Turn on `check_untyped_defs`.
- **Pre-commit environments** missing dependency types give different results from your local run.
- **Version drift:** pin mypy so upgrades are deliberate.
- **Stale cache:** if results look wrong, delete `.mypy_cache/` or run with `--no-incremental`.

---

## 20. Exercises

1. Add `mypy` as a dev dependency. Run it on `m1-foundations/py_refresh.py` and `ticket.py`. Fix any reports.
2. Write `def mean(xs: list[float]) -> float`, call it with `list[int]`, read the error, then fix it using `Sequence[float]`.
3. Read `os.getenv("X")` and call `.upper()` on it. Fix the `union-attr` error three ways: `is None` check, default value, `os.environ[...]`.
4. Define a `Message` `TypedDict` with a `Literal` role. Build one valid and two invalid values and read the errors.
5. Write a `Protocol` named `Embedder`, one conforming class and one non-conforming class. Confirm mypy accepts one and rejects the other.
6. Use `reveal_type` on `first([1, 2])` with a `TypeVar` generic. Then write the same function with Python 3.12 `def first[T]` syntax.
7. Write an `@overload` pair for a function returning `str` or `bytes` depending on a `Literal[True]` / `Literal[False]` argument.
8. Enable `strict = true` in `pyproject.toml`. Fix every error in one small module without using `# type: ignore`.
9. Add `plugins = ["pydantic.mypy"]` and confirm that `Ticket(id="x", title="y")` is reported.
10. Add a typed `timed` decorator using `ParamSpec` and verify that calling the decorated function with a wrong argument type is still caught.

## Summary

| Concept | Remember |
| --- | --- |
| mypy | Static checker; reads hints, does not run code |
| Run it | `uv run mypy path/`; exit code 1 on errors |
| Boundary vs inside | Pydantic validates data at runtime, mypy checks your code |
| `X \| None` | Narrow with `is None`, defaults, or `os.environ[...]` |
| `Any` vs `object` | `Any` disables checks; `object` forces narrowing |
| `TypedDict`, `Literal`, `Protocol` | Type API payloads, closed choices, and swappable providers |
| `strict = true` | Best default for new code; adopt gradually for old code |
| Stubs | `types-*` / `*-stubs` packages or `ignore_missing_imports` overrides |
| Ignores | `# type: ignore[code]` with a reason, plus `warn_unused_ignores` |
| CI | Pin the version, run on every PR |
