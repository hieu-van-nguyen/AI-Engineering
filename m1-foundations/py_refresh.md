# Python Refresh for AI Engineers

Target audience: a senior software engineer who knows another language well and wants the Python that matters for AI work.
Estimated time: about 2 hours, including exercises.

## How to use this guide

- Read each section, run every snippet in a REPL or scratch file, then do the exercise at the end.
- Companion code lives in `py_refresh.py` (type-hinted helpers).
- Python 3.11+ is assumed. Check with `python3 --version`.

## Time plan

| # | Section | Minutes |
| --- | --- | --- |
| 1 | Tooling and environment | 10 |
| 2 | Core language essentials | 15 |
| 3 | Type hints | 10 |
| 4 | Data modelling: dataclasses and Pydantic | 10 |
| 5 | Iterators, generators, comprehensions | 10 |
| 6 | Decorators, closures, context managers | 10 |
| 7 | Files, JSON, paths, env vars | 10 |
| 8 | Errors, logging, retries | 10 |
| 9 | HTTP and async I/O | 15 |
| 10 | NumPy and pandas essentials | 10 |
| 11 | Testing with pytest | 5 |
| 12 | Capstone exercise | 15 |

Total: about 130 minutes.

---

## 1. Tooling and environment (10 min)

### Virtual environments with uv

This repo uses `uv` (see `pyproject.toml` and `uv.lock`).

```bash
uv init                    # create pyproject.toml
uv add anthropic python-dotenv pydantic httpx pytest
uv run python m1-foundations/py_refresh.py
uv run pytest
uv sync                    # install exactly what uv.lock says
```

Why it matters: AI projects pull in heavy, version-sensitive dependencies. Pin them and never install into the system Python.

### Secrets via `.env`

```python
import os
from dotenv import load_dotenv

load_dotenv()                                  # reads .env into os.environ
api_key = os.getenv("ANTHROPIC_API_KEY")       # None if missing
base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")
required = os.environ["ANTHROPIC_API_KEY"]     # raises KeyError if missing
```

Rules:

- `.env` is gitignored, `.env.example` holds names only.
- Never `print()` a key or token.

### Useful REPL habits

```python
help(str.split)
dir("abc")
type(3.0), isinstance(3, int)
```

**Exercise 1:** create a venv with uv, add `pydantic`, and import it in a one-line script.

---

## 2. Core language essentials (15 min)

### Truthiness, `None`, and identity

```python
if not []:            # empty containers are falsy
    print("empty")

x = None
if x is None:         # use `is` for None, never `==`
    print("unset")

a = b = [1]
a is b                # True: same object
a == [1]              # True: equal value
```

### Strings and f-strings

```python
name, score = "Ada", 0.91234
print(f"{name:>10} | {score:.2%} | {score!r}")
print(f"{1_000_000:,}")           # 1,000,000
print(f"{name=}")                 # name='Ada' (debug form)

text = "  The quick brown fox  "
text.strip().lower().split()      # ['the', 'quick', 'brown', 'fox']
", ".join(["a", "b", "c"])        # 'a, b, c'
"abc".startswith(("a", "z"))      # True
```

Multi-line prompts:

```python
prompt = f"""You are a helpful assistant.

Question: {text.strip()}
Answer concisely."""
```

### Collections cheat sheet

| Type | Mutable | Ordered | Typical use |
| --- | --- | --- | --- |
| `list` | yes | yes | sequences, batches of messages |
| `tuple` | no | yes | fixed records, dict keys |
| `dict` | yes | insertion order | JSON-like data, API payloads |
| `set` | yes | no | membership tests, dedup |
| `frozenset` | no | no | hashable sets |

```python
messages = [{"role": "user", "content": "hi"}]
messages.append({"role": "assistant", "content": "hello"})

d = {"a": 1}
d.get("b", 0)                    # 0
d.setdefault("c", []).append(1)  # {'a': 1, 'c': [1]}
d | {"z": 26}                    # merge (3.9+)

a, *rest = [1, 2, 3, 4]          # unpacking: a=1, rest=[2, 3, 4]
first, (x, y) = "k", (1, 2)
```

### `collections` you will actually use

```python
from collections import Counter, defaultdict, deque

Counter("mississippi").most_common(2)   # [('i', 4), ('s', 4)]

groups: defaultdict[str, list[int]] = defaultdict(list)
groups["even"].append(2)

window = deque(maxlen=3)                # rolling context window
for t in range(5):
    window.append(t)
print(list(window))                     # [2, 3, 4]
```

### Functions

```python
def chunk(items: list[str], size: int = 2, *, drop_last: bool = False) -> list[list[str]]:
    out = [items[i : i + size] for i in range(0, len(items), size)]
    if drop_last and out and len(out[-1]) < size:
        out.pop()
    return out

def call(*args: int, **kwargs: str) -> None: ...
```

Pitfall: mutable default arguments.

```python
def bad(x: int, acc: list[int] = []) -> list[int]:   # shared across calls!
    acc.append(x)
    return acc

def good(x: int, acc: list[int] | None = None) -> list[int]:
    acc = [] if acc is None else acc
    acc.append(x)
    return acc
```

### Classes in 60 seconds

```python
class Tokenizer:
    def __init__(self, vocab: dict[str, int]) -> None:
        self.vocab = vocab

    def encode(self, text: str) -> list[int]:
        return [self.vocab.get(w, 0) for w in text.split()]

    def __len__(self) -> int:
        return len(self.vocab)

    def __repr__(self) -> str:
        return f"Tokenizer(size={len(self)})"
```

Dunder methods worth knowing: `__repr__`, `__eq__`, `__hash__`, `__len__`, `__iter__`, `__getitem__`, `__enter__`/`__exit__`, `__call__`.

**Exercise 2:** write `top_k(text: str, k: int) -> list[tuple[str, int]]` returning the k most common words.

---

## 3. Type hints (10 min)

Type hints are not enforced at runtime, but they power editors, `mypy`/`pyright`, Pydantic, and FastAPI.

```python
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from typing import Any, Literal, Optional, TypedDict, Protocol, TypeVar

def mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs)

def parse(s: str) -> int | None:           # 3.10+ union syntax
    return int(s) if s.isdigit() else None

Role = Literal["system", "user", "assistant"]

class Message(TypedDict):
    role: Role
    content: str

def last_user(msgs: list[Message]) -> str | None:
    for m in reversed(msgs):
        if m["role"] == "user":
            return m["content"]
    return None
```

### Generics and protocols

```python
T = TypeVar("T")

def first(items: Sequence[T]) -> T:
    return items[0]

class Embedder(Protocol):
    def embed(self, text: str) -> list[float]: ...

def index(docs: Iterable[str], model: Embedder) -> list[list[float]]:
    return [model.embed(d) for d in docs]
```

Any class with a matching `embed` method satisfies `Embedder` (structural typing); no inheritance needed. This is how you swap providers or mock models in tests.

### Callables

```python
Handler = Callable[[str], str]

def apply(handler: Handler, text: str) -> str:
    return handler(text)
```

### Static checking

```bash
uv add --dev pyright
uv run pyright m1-foundations
```

**Exercise 3:** add type hints to a function that takes a `dict[str, list[float]]` of embeddings and returns the key with the largest vector sum.

---

## 4. Data modelling: dataclasses and Pydantic (10 min)

### dataclasses

```python
from dataclasses import dataclass, field, asdict

@dataclass(frozen=True, slots=True)
class Document:
    id: str
    text: str
    tags: tuple[str, ...] = ()

@dataclass
class Batch:
    docs: list[Document] = field(default_factory=list)

    def add(self, d: Document) -> None:
        self.docs.append(d)

doc = Document("1", "hello")
asdict(doc)            # {'id': '1', 'text': 'hello', 'tags': ()}
```

You get `__init__`, `__repr__`, and `__eq__` for free. Use `default_factory` for mutable defaults.

### Pydantic (validation and structured output)

Pydantic is central to AI work: validating LLM JSON output, tool schemas, and API payloads.

```python
from pydantic import BaseModel, Field, ValidationError, field_validator

class Ticket(BaseModel):
    title: str = Field(min_length=3)
    priority: int = Field(ge=1, le=5)
    labels: list[str] = []

    @field_validator("labels")
    @classmethod
    def lower(cls, v: list[str]) -> list[str]:
        return [x.lower() for x in v]

raw = '{"title": "Login bug", "priority": "2", "labels": ["UI", "Auth"]}'
t = Ticket.model_validate_json(raw)     # coerces "2" -> 2
print(t.model_dump())

try:
    Ticket.model_validate({"title": "x", "priority": 9})
except ValidationError as e:
    print(e.error_count(), "errors")

Ticket.model_json_schema()              # JSON Schema for tool/function calling
```

When to use which:

| Need | Choose |
| --- | --- |
| Simple internal record | `dataclass` |
| Untrusted input, JSON, LLM output | Pydantic `BaseModel` |
| Typed dict for existing dict-shaped data | `TypedDict` |

**Exercise 4:** define a Pydantic `ToolCall(name: str, arguments: dict[str, Any])` and validate a JSON string against it.

---

## 5. Iterators, generators, comprehensions (10 min)

### Comprehensions

```python
squares = [n * n for n in range(10) if n % 2 == 0]
lookup = {w: len(w) for w in ["a", "bb", "ccc"]}
unique = {w.lower() for w in ["A", "a", "B"]}
pairs = [(i, j) for i in range(3) for j in range(i)]
```

### Generators (lazy, memory-friendly)

```python
from collections.abc import Iterator

def read_lines(path: str) -> Iterator[str]:
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")

def batched(items: list[str], n: int) -> Iterator[list[str]]:
    for i in range(0, len(items), n):
        yield items[i : i + n]

total = sum(len(l) for l in read_lines("notes/progress.md"))   # generator expression
```

Why it matters: streaming LLM tokens, huge datasets, and batching for embedding calls all use this pattern.

### `itertools` and friends

```python
import itertools as it

list(it.islice(it.count(), 5))                   # [0, 1, 2, 3, 4]
list(it.chain([1, 2], [3]))                      # [1, 2, 3]
list(it.batched(range(7), 3))                    # 3.12+: [(0,1,2), (3,4,5), (6,)]
list(it.pairwise("abcd"))                        # [('a','b'), ('b','c'), ('c','d')]
{k: list(g) for k, g in it.groupby(sorted("aabbc"))}

list(zip([1, 2], "ab", strict=True))             # [(1, 'a'), (2, 'b')]
list(enumerate(["x", "y"], start=1))             # [(1, 'x'), (2, 'y')]
sorted(["bb", "a", "ccc"], key=len, reverse=True)
max(["bb", "a"], key=len)
any(x > 2 for x in [1, 3]), all(x > 0 for x in [1, 3])
```

### Making your own iterable

```python
class Countdown:
    def __init__(self, n: int) -> None:
        self.n = n

    def __iter__(self) -> Iterator[int]:
        while self.n > 0:
            yield self.n
            self.n -= 1
```

**Exercise 5:** write a generator `sliding_windows(tokens: list[str], size: int, stride: int)` for chunking text with overlap.

---

## 6. Decorators, closures, context managers (10 min)

### Closures and decorators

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
            print(f"{fn.__name__} took {time.perf_counter() - start:.3f}s")
    return wrapper

@timed
def slow(n: int) -> int:
    time.sleep(0.1)
    return n * 2
```

Decorator with arguments:

```python
def retry(times: int) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def deco(fn: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last: Exception | None = None
            for _ in range(times):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:      # narrow this in real code
                    last = e
            assert last is not None
            raise last
        return wrapper
    return deco
```

Built-ins to know: `functools.lru_cache`, `functools.cache`, `functools.partial`, `@property`, `@staticmethod`, `@classmethod`.

```python
@functools.lru_cache(maxsize=1024)
def embed_cached(text: str) -> tuple[float, ...]:
    return tuple(float(ord(c)) for c in text)      # stand-in for a real model call
```

### Context managers

```python
from contextlib import contextmanager
from collections.abc import Iterator

@contextmanager
def stopwatch(label: str) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f}s")

with stopwatch("encode"):
    sum(range(1_000_000))
```

Use them for files, HTTP clients, DB sessions, locks, temporary directories, and GPU/inference scopes.

**Exercise 6:** write a `@retry` decorator with exponential backoff and apply it to a function that randomly fails.

---

## 7. Files, JSON, paths, env vars (10 min)

### `pathlib`

```python
from pathlib import Path

root = Path(__file__).resolve().parent
notes = root.parent / "notes"
notes.mkdir(parents=True, exist_ok=True)

p = notes / "scratch.txt"
p.write_text("hello\n", encoding="utf-8")
p.read_text(encoding="utf-8")
list(root.glob("*.py"))
p.suffix, p.stem, p.name, p.exists()
```

Always pass `encoding="utf-8"` explicitly.

### JSON and JSONL

```python
import json

data = {"model": "m", "scores": [0.1, 0.9]}
text = json.dumps(data, indent=2, ensure_ascii=False)
back = json.loads(text)

# JSON Lines: one object per line, the standard for datasets and logs
with open("out.jsonl", "w", encoding="utf-8") as f:
    for row in [{"id": 1}, {"id": 2}]:
        f.write(json.dumps(row) + "\n")

with open("out.jsonl", encoding="utf-8") as f:
    rows = [json.loads(line) for line in f if line.strip()]
```

### CSV

```python
import csv

with open("scores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["day", "done"])
    w.writeheader()
    w.writerow({"day": 1, "done": True})
```

### Command-line arguments

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("path")
parser.add_argument("--top", type=int, default=5)
args = parser.parse_args()
```

**Exercise 7:** read `notes/progress.md`, count the unchecked days, and write the result to `out.json`.

---

## 8. Errors, logging, retries (10 min)

### Exceptions

```python
class ModelError(Exception):
    """Base error for model calls."""

class RateLimited(ModelError):
    def __init__(self, retry_after: float) -> None:
        super().__init__(f"rate limited, retry after {retry_after}s")
        self.retry_after = retry_after

def risky() -> None:
    try:
        raise KeyError("missing")
    except KeyError as e:
        raise ModelError("lookup failed") from e     # preserve the cause
    finally:
        print("cleanup")
```

Guidelines:

- Catch specific exceptions, never bare `except:`.
- Use `raise ... from e` to keep tracebacks useful.
- Use `else:` for code that should run only if `try` succeeded.

### Logging (not `print`)

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

log.info("calling model=%s tokens=%d", "qwen", 512)
log.exception("call failed")        # inside except: logs traceback
```

Never log secrets or full user prompts without scrubbing.

### Retry with exponential backoff and jitter

```python
import random
import time

def call_with_backoff(fn: Callable[[], str], attempts: int = 5, base: float = 0.5) -> str:
    for i in range(attempts):
        try:
            return fn()
        except RateLimited as e:
            if i == attempts - 1:
                raise
            delay = max(e.retry_after, base * 2**i) + random.uniform(0, 0.25)
            time.sleep(delay)
    raise RuntimeError("unreachable")
```

For production, prefer a library such as `tenacity`. The Anthropic and OpenAI SDKs also retry automatically (`max_retries`).

**Exercise 8:** wrap the Anthropic call in `anthropic_eg_01.py` with logging and a try/except that reports `anthropic.APIConnectionError` cleanly.

---

## 9. HTTP and async I/O (15 min)

### Synchronous HTTP with httpx

```python
import httpx

with httpx.Client(timeout=30.0, headers={"Accept": "application/json"}) as client:
    r = client.get("https://httpbin.org/get", params={"q": "ai"})
    r.raise_for_status()
    print(r.json()["args"])
```

Always set a timeout. Reuse one `Client` for connection pooling.

### Calling an LLM (Anthropic SDK)

```python
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(
    base_url=os.getenv("ANTHROPIC_BASE_URL"),
    api_key=os.getenv("ANTHROPIC_API_KEY"),
)

msg = client.messages.create(
    model="qwen2.5-coder:7b",
    max_tokens=1024,                      # required
    system="You are a terse assistant.",
    messages=[{"role": "user", "content": "Explain generators in one line."}],
)
print(msg.content[0].text)
```

Streaming:

```python
with client.messages.stream(
    model="qwen2.5-coder:7b",
    max_tokens=512,
    messages=[{"role": "user", "content": "Count to five."}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

### `async` / `await`

Use async when you have many concurrent I/O-bound calls (LLM requests, web fetches, DB queries).

```python
import asyncio
import httpx

async def fetch(client: httpx.AsyncClient, url: str) -> int:
    r = await client.get(url)
    return r.status_code

async def main() -> None:
    urls = ["https://httpbin.org/status/200"] * 5
    async with httpx.AsyncClient(timeout=10.0) as client:
        codes = await asyncio.gather(*(fetch(client, u) for u in urls))
    print(codes)

asyncio.run(main())
```

Limit concurrency to respect rate limits:

```python
async def bounded(sem: asyncio.Semaphore, coro_fn, *args):
    async with sem:
        return await coro_fn(*args)

sem = asyncio.Semaphore(5)
```

Rules of thumb:

- `await` only works inside `async def`.
- Never call blocking code (`time.sleep`, `requests.get`) inside async code; use `await asyncio.sleep` or `asyncio.to_thread(...)`.
- `asyncio.run` is called once at the program entry point.
- Threads or processes (`concurrent.futures`) are the answer for CPU-bound work. Note the GIL.

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(len, ["a", "bb", "ccc"]))
```

**Exercise 9:** send 10 prompts concurrently with `AsyncAnthropic`, capped at 3 in flight, and print the elapsed time.

---

## 10. NumPy and pandas essentials (10 min)

### NumPy: vectors and broadcasting

```python
import numpy as np

a = np.array([1.0, 2.0, 3.0])
b = np.array([4.0, 5.0, 6.0])

a + b, a * 2, a @ b                 # elementwise, scalar, dot product
a.shape, a.dtype

M = np.arange(12).reshape(3, 4)
M[:, 1], M[1:, :2], M.mean(axis=0)  # slicing and reduction

def cosine(u: np.ndarray, v: np.ndarray) -> float:
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))

emb = np.random.default_rng(0).normal(size=(100, 8))
query = emb[0]
scores = emb @ query / (np.linalg.norm(emb, axis=1) * np.linalg.norm(query))
top5 = np.argsort(-scores)[:5]      # nearest-neighbour search in 3 lines
```

Avoid Python loops over arrays; use vectorized operations.

### pandas: tabular data

```python
import pandas as pd

df = pd.DataFrame(
    {
        "model": ["a", "a", "b", "b"],
        "task": ["qa", "code", "qa", "code"],
        "score": [0.8, 0.6, 0.9, 0.7],
    }
)

df[df["score"] > 0.7]
df.groupby("model")["score"].mean()
df.pivot(index="model", columns="task", values="score")
df.sort_values("score", ascending=False).head(2)
df.to_csv("scores.csv", index=False)
pd.read_json("out.jsonl", lines=True)
```

**Exercise 10:** compute cosine similarity between one query vector and 1,000 random vectors, without a Python `for` loop.

---

## 11. Testing with pytest (5 min)

```python
# m1-foundations/test_py_refresh.py
import pytest
from py_refresh import find_duplicates, moving_average, word_count

def test_word_count() -> None:
    assert word_count("a A b") == {"a": 2, "b": 1}

def test_moving_average() -> None:
    assert moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]

def test_bad_window() -> None:
    with pytest.raises(ValueError):
        moving_average([1], 0)

@pytest.mark.parametrize(
    ("items", "expected"),
    [(["a", "a"], {"a"}), (["a", "b"], set()), ([], set())],
)
def test_find_duplicates(items: list[str], expected: set[str]) -> None:
    assert find_duplicates(items) == expected
```

```bash
uv run pytest -q m1-foundations
```

Mocking an LLM: depend on a `Protocol`, then pass a fake.

```python
class FakeEmbedder:
    def embed(self, text: str) -> list[float]:
        return [float(len(text))]
```

Fixtures and `monkeypatch` cover environment variables and HTTP stubs.

```python
def test_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
```

---

## 12. Capstone exercise (15 min)

Build `m1-foundations/mini_rag_utils.py`:

1. A Pydantic `Chunk(id: str, text: str, source: str)`.
2. `chunk_text(text: str, size: int, overlap: int) -> list[Chunk]` using a generator internally.
3. `embed(text: str) -> np.ndarray`: a fake embedder (hash words into a fixed-size vector).
4. `search(query: str, chunks: list[Chunk], k: int = 3) -> list[tuple[Chunk, float]]` using cosine similarity, vectorized.
5. A `@timed` decorator on `search`.
6. Three pytest tests, including one parametrized.
7. A CLI: `uv run python mini_rag_utils.py notes/progress.md "day 12" --top 3`.

Done criteria: type hints everywhere, passes `pyright`, no secrets in code, tests green.

---

## Appendix A: Gotchas checklist

- Mutable default arguments (use `None` plus a default inside).
- Late-binding closures in loops: `[lambda: i for i in range(3)]` all return 2. Fix with `lambda i=i: i`.
- Shallow vs deep copy: `list.copy()` is shallow; use `copy.deepcopy` for nested data.
- Integer division: `/` is float, `//` is floor.
- Float comparison: use `math.isclose`.
- `is` vs `==`.
- Modifying a list while iterating over it.
- Forgetting `encoding="utf-8"` and request timeouts.
- Blocking calls inside `async def`.
- Circular imports: move shared types into a separate module.
- Name collisions with the standard library (do not name a file `json.py`, `random.py`, or `typing.py`).

## Appendix B: Python vs other languages

| Concept | Python | Note |
| --- | --- | --- |
| Interfaces | `Protocol`, ABC | Structural typing is idiomatic |
| Generics | `TypeVar`, `list[T]` | Erased at runtime |
| Null | `None` | Use `X \| None` |
| Threads | GIL limits CPU parallelism | Use processes or native extensions |
| Packages | `pyproject.toml` + `uv` | Replaces `requirements.txt` workflows |
| Immutability | `frozen=True`, tuples | Not enforced by default |

## Appendix C: Reference links to study next

- Python docs: `typing`, `asyncio`, `dataclasses`, `contextlib`, `itertools`.
- Pydantic v2 documentation.
- NumPy "broadcasting" and pandas "10 minutes to pandas".
- Anthropic SDK: messages, streaming, tool use.

## Self-check

Before moving to `m2-ml-dl`, you should be able to:

- [ ] Explain generators vs lists and when each is appropriate.
- [ ] Write a typed decorator and a context manager from memory.
- [ ] Validate untrusted JSON with Pydantic.
- [ ] Run N async API calls with a concurrency limit.
- [ ] Compute cosine similarity over a matrix with NumPy.
- [ ] Write parametrized pytest tests and mock a dependency.
