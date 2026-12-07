# pathlib and Context Managers for AI Engineers

AI work is full of files (datasets, JSONL logs, prompts, checkpoints, caches) and resources that must be released (file handles, HTTP clients, DB connections, locks, GPU memory). `pathlib` handles the first, context managers the second. Companion code: `files_demo.py` and `timer_demo.py`.

## Contents

1. Why these matter for AI work
2. `pathlib` basics
3. Building and inspecting paths
4. Creating, reading, and writing files
5. Listing and searching: `glob`, `rglob`, `iterdir`
6. Moving, copying, deleting
7. Paths relative to your script
8. Cross-platform and safety
9. Context managers: the idea
10. The `with` statement in detail
11. Writing your own: class-based
12. Writing your own: `@contextmanager`
13. Useful standard-library context managers
14. Async context managers
15. Putting it together: AI engineering recipes
16. Pitfalls
17. Exercises

---

## 1. Why these matter for AI work

| Task | Tool |
| --- | --- |
| Load prompts, configs, datasets from disk | `Path.read_text`, `Path.open` |
| Write results as JSONL / CSV, one line at a time | `with path.open("a")` |
| Find all `*.jsonl` shards in a directory tree | `Path.rglob` |
| Atomic writes so a crash never leaves a half-written file | temp file plus `Path.replace` |
| Reuse an HTTP client / DB connection safely | `with httpx.Client() as c` |
| Time or profile a block of code | custom context manager |
| Temporary workspace in tests | `tempfile.TemporaryDirectory` |
| Silence or capture output, change env vars temporarily | `contextlib` helpers |

---

## 2. `pathlib` basics

`pathlib.Path` represents a filesystem path as an object, replacing string juggling with `os.path`.

```python
from pathlib import Path

p = Path("data") / "sample.txt"      # the / operator joins paths
print(p)                             # data/sample.txt (backslashes on Windows)
print(type(p).__name__)              # PosixPath (or WindowsPath)
```

Compare:

```python
import os

old = os.path.join("data", "sample.txt")       # string, easy to get wrong
new = Path("data") / "sample.txt"              # object with methods
```

Why it is better:

- One object, many methods: no hunting across `os`, `os.path`, `shutil`, `glob`.
- Works the same on macOS, Linux, and Windows.
- Reads left to right: `root / "data" / "train.jsonl"`.

Pure vs concrete: `PurePath` only manipulates path strings, `Path` can also touch the filesystem. You almost always want `Path`.

---

## 3. Building and inspecting paths

```python
from pathlib import Path

p = Path("/tmp/project/data/train.final.jsonl")

p.name          # 'train.final.jsonl'
p.stem          # 'train.final'
p.suffix        # '.jsonl'
p.suffixes      # ['.final', '.jsonl']
p.parent        # PosixPath('/tmp/project/data')
p.parents[1]    # PosixPath('/tmp/project')
p.parts         # ('/', 'tmp', 'project', 'data', 'train.final.jsonl')
p.anchor        # '/'
p.is_absolute() # True

p.with_suffix(".csv")             # /tmp/project/data/train.final.csv
p.with_name("val.jsonl")          # /tmp/project/data/val.jsonl
p.with_stem("test")               # /tmp/project/data/test.jsonl  (3.9+)
p.relative_to("/tmp/project")     # PosixPath('data/train.final.jsonl')
```

Special locations:

```python
Path.cwd()                  # current working directory
Path.home()                 # user home directory
Path("~/data").expanduser() # expand ~
Path("a/../b").resolve()    # absolute, normalised, symlinks resolved
```

Paths are immutable: methods like `with_suffix` return a new `Path`.

Checks (the path must exist for `stat`):

```python
p.exists()
p.is_file()
p.is_dir()
p.is_symlink()
p.stat().st_size        # bytes
p.stat().st_mtime       # last modified (epoch seconds)
```

---

## 4. Creating, reading, and writing files

### Directories

```python
from pathlib import Path

out = Path("outputs") / "run_001" / "logs"
out.mkdir(parents=True, exist_ok=True)     # create all parents, no error if present
```

- `parents=True`: create missing parent folders (like `mkdir -p`).
- `exist_ok=True`: do not raise if it already exists.

### One-shot read and write (small files)

```python
p = Path("outputs/prompt.txt")
p.parent.mkdir(parents=True, exist_ok=True)

p.write_text("Summarise the following text:\n", encoding="utf-8")
text = p.read_text(encoding="utf-8")

p.write_bytes(b"\x00\x01")
raw = p.read_bytes()
```

These open and close the file for you, so there are no unclosed handles. Always pass `encoding="utf-8"`; the default depends on the OS and locale.

### Streaming with `open` (large files, line by line)

```python
import json
from pathlib import Path

path = Path("outputs/rows.jsonl")

# write one JSON object per line
with path.open("w", encoding="utf-8") as f:
    for i in range(3):
        f.write(json.dumps({"id": i, "text": f"row {i}"}) + "\n")

# append
with path.open("a", encoding="utf-8") as f:
    f.write(json.dumps({"id": 3, "text": "row 3"}) + "\n")

# read lazily: never loads the whole file into memory
with path.open("r", encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        print(row["id"], end=" ")
print()
```

Rule of thumb:

| File size | Use |
| --- | --- |
| Small (config, prompt, JSON blob) | `read_text()` / `write_text()` |
| Large or streaming (datasets, logs) | `with path.open(...) as f:` and iterate |

Open modes: `"r"` read, `"w"` write (truncates!), `"a"` append, `"x"` create-only (error if it exists), add `"b"` for bytes (`"rb"`, `"wb"`).

### JSON helpers

```python
import json
from pathlib import Path

cfg_path = Path("outputs/config.json")
cfg_path.write_text(json.dumps({"model": "small", "temperature": 0.2}, indent=2), encoding="utf-8")
cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
print(cfg["model"])
```

With Pydantic: `Config.model_validate_json(cfg_path.read_text(encoding="utf-8"))`.

---

## 5. Listing and searching

```python
from pathlib import Path

root = Path("outputs")

list(root.iterdir())                  # direct children (files and dirs), unordered
sorted(root.glob("*.txt"))            # pattern match in this directory only
sorted(root.rglob("*.jsonl"))         # recursive: this directory and all below
sorted(root.glob("run_*/logs"))       # patterns can include directories
```

`glob` patterns:

| Pattern | Matches |
| --- | --- |
| `*` | any characters except `/` |
| `?` | exactly one character |
| `[0-9]` | a character in the set |
| `**` | any depth of directories (`rglob` is shorthand for `**/`) |

Results are **unordered** and `glob` returns a generator. Wrap in `sorted(...)` for deterministic order, which matters for reproducible datasets.

```python
files = sorted(Path("outputs").rglob("*.jsonl"))
total = sum(p.stat().st_size for p in files)
print(len(files), "files,", total, "bytes")

only_files = [p for p in Path("outputs").iterdir() if p.is_file()]
```

Use `Path.walk()` (Python 3.12+) when you need `os.walk`-style traversal.

---

## 6. Moving, copying, deleting

```python
import shutil
from pathlib import Path

src = Path("outputs/prompt.txt")
dst = Path("outputs/archive/prompt_v1.txt")
dst.parent.mkdir(parents=True, exist_ok=True)

src.rename(dst)                       # move/rename (same filesystem)
dst.replace(Path("outputs/prompt_v2.txt"))   # like rename but overwrites silently
shutil.copy2(Path("outputs/prompt_v2.txt"), Path("outputs/prompt_copy.txt"))  # copy with metadata

Path("outputs/prompt_copy.txt").unlink(missing_ok=True)   # delete a file
# Path("outputs/archive").rmdir()                         # only works if empty
# shutil.rmtree(Path("outputs/archive"))                  # delete a directory tree (dangerous)
```

`pathlib` has no copy or recursive delete; use `shutil`, which accepts `Path` objects.

### Atomic writes (never leave half-written files)

Write to a temporary file in the same directory, then `replace`, which is atomic on the same filesystem.

```python
from pathlib import Path


def atomic_write_text(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)                 # atomic swap


atomic_write_text(Path("outputs/state.json"), '{"step": 100}')
```

Use this for checkpoints, caches, and state files that other processes may read.

---

## 7. Paths relative to your script

Relative paths like `Path("data/x.txt")` resolve against the **current working directory**, which changes depending on where you launch Python. Anchor to the file instead:

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent         # folder containing this script
DATA_DIR = BASE_DIR / "data"
REPO_ROOT = BASE_DIR.parent
```

This is how `files_demo.py` builds `data/sample.txt`, so it works from any directory. In a notebook `__file__` is undefined; use `Path.cwd()`.

Config via environment variable with a safe default:

```python
import os
from pathlib import Path

DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data")).expanduser().resolve()
```

---

## 8. Cross-platform and safety

- Build paths with `/`, never by string concatenation with `"/"` or `"\\"`.
- Use `Path.as_posix()` when you need forward slashes (URLs, manifests).
- Convert to `str` only at API boundaries: `str(path)` or `os.fspath(path)`. Most modern libraries accept `Path` directly.
- Validate user-supplied paths to prevent **path traversal**:

```python
from pathlib import Path


def safe_join(base: Path, user_part: str) -> Path:
    base = base.resolve()
    target = (base / user_part).resolve()
    if not target.is_relative_to(base):          # Python 3.9+
        raise ValueError(f"path escapes base directory: {user_part!r}")
    return target


safe_join(Path("outputs"), "run_001/log.txt")        # ok
# safe_join(Path("outputs"), "../../etc/passwd")      # raises ValueError
```

This matters when an agent or API lets a model or user choose a filename.

- Never put secrets in file names or commit data directories by accident; add them to `.gitignore`.

---

## 9. Context managers: the idea

A context manager guarantees **setup and cleanup** around a block of code, even if the block raises an exception.

Without one:

```python
f = open("outputs/note.txt", "w", encoding="utf-8")
try:
    f.write("data\n")
finally:
    f.close()                # you must remember this
```

With one:

```python
with open("outputs/note.txt", "w", encoding="utf-8") as f:
    f.write("data\n")        # f is closed automatically, even on error
```

Typical resources: files, network connections, DB transactions, locks, temporary directories, timers, GPU contexts, temporary config changes.

---

## 10. The `with` statement in detail

```text
with expr as name:
    body
```

Roughly equals:

```python
# pseudo-code: not runnable as-is
mgr = expr
name = mgr.__enter__()
try:
    body
except BaseException as exc:
    if not mgr.__exit__(type(exc), exc, exc.__traceback__):
        raise                 # exception propagates unless __exit__ returns True
else:
    mgr.__exit__(None, None, None)
```

Key facts:

- `__enter__` runs first; its return value is bound by `as`.
- `__exit__` always runs, with exception info if the body failed.
- If `__exit__` returns a truthy value, the exception is **suppressed**. Return `None`/`False` to let it propagate (the normal choice).
- Multiple managers in one statement:

```python
from pathlib import Path

src, dst = Path("outputs/rows.jsonl"), Path("outputs/rows_upper.txt")
with src.open("r", encoding="utf-8") as fin, dst.open("w", encoding="utf-8") as fout:
    for line in fin:
        fout.write(line.upper())
```

- Parenthesised form (Python 3.10+) for long lines:

```python
with (
    src.open("r", encoding="utf-8") as fin,
    dst.open("w", encoding="utf-8") as fout,
):
    fout.write(fin.read())
```

---

## 11. Writing your own: class-based

Implement `__enter__` and `__exit__`.

```python
import time
from types import TracebackType


class Timer:
    def __init__(self, label: str = "block") -> None:
        self.label = label
        self.elapsed = 0.0

    def __enter__(self) -> "Timer":
        self._start = time.perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.elapsed = time.perf_counter() - self._start
        print(f"{self.label}: {self.elapsed:.4f}s")


with Timer("sum") as t:
    sum(range(1_000_000))
print(t.elapsed > 0)
```

Choose the class form when the manager holds **state** you want to inspect afterwards (`t.elapsed`), is reused, or needs several methods.

Suppressing a specific exception on purpose:

```python
class Ignore:
    def __init__(self, *exc_types: type[BaseException]) -> None:
        self.exc_types = exc_types

    def __enter__(self) -> None:
        return None

    def __exit__(self, exc_type, exc, tb) -> bool:
        return exc_type is not None and issubclass(exc_type, self.exc_types)


with Ignore(FileNotFoundError):
    open("does-not-exist.txt", encoding="utf-8")       # error swallowed
print("continued")
```

(The standard library already provides this as `contextlib.suppress`.)

---

## 12. Writing your own: `@contextmanager`

Write a generator with exactly one `yield`. Code before `yield` is setup, after is cleanup.

```python
import time
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def timer(label: str = "block") -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:                                   # runs even if the body raises
        print(f"{label}: {time.perf_counter() - start:.4f}s")


with timer("sum"):
    sum(range(1_000_000))
```

Yielding a value (bound by `as`):

```python
from contextlib import contextmanager
from pathlib import Path
from collections.abc import Iterator


@contextmanager
def open_jsonl_writer(path: Path) -> Iterator["callable"]:
    import json
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        def write(row: dict) -> None:
            f.write(json.dumps(row) + "\n")
        yield write                            # file stays open for the body


with open_jsonl_writer(Path("outputs/results.jsonl")) as write:
    write({"id": 1, "ok": True})
    write({"id": 2, "ok": False})
```

Rules:

- Wrap `yield` in `try/finally` if cleanup must run on errors.
- To handle an exception from the body, catch it around `yield`; re-raise if you do not mean to swallow it.
- Class vs generator: the generator form is shorter for simple setup/teardown; the class form is better when you need state or reuse.

| | Class (`__enter__`/`__exit__`) | `@contextmanager` |
| --- | --- | --- |
| Boilerplate | more | less |
| Holds inspectable state | easy | awkward |
| Reusable instance | yes | one use per call |
| Typical use | resource wrappers, timers with `.elapsed` | quick setup/teardown helpers |

`contextmanager` objects can also be used as decorators on functions (they implement `ContextDecorator`).

---

## 13. Useful standard-library context managers

```python
import os
import tempfile
from contextlib import ExitStack, closing, redirect_stdout, suppress
from io import StringIO
from pathlib import Path

# Temporary directory, deleted on exit (great for tests)
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "x.txt"
    p.write_text("hi", encoding="utf-8")
    print(p.exists())
print(p.exists())                       # False: cleaned up

# Ignore a specific error
with suppress(FileNotFoundError):
    Path("missing.txt").unlink()

# Capture stdout
buf = StringIO()
with redirect_stdout(buf):
    print("captured")
print(buf.getvalue().strip())

# Open a dynamic number of resources
paths = [Path("outputs/a.txt"), Path("outputs/b.txt")]
with ExitStack() as stack:
    files = [stack.enter_context(p.open("w", encoding="utf-8")) for p in paths]
    for i, f in enumerate(files):
        f.write(f"file {i}\n")

# Ensure .close() is called on objects that have it but are not context managers
class Legacy:
    def close(self) -> None:
        print("closed")

with closing(Legacy()):
    pass
```

Also worth knowing:

| Tool | Use |
| --- | --- |
| `threading.Lock()` | `with lock:` protects shared state |
| `unittest.mock.patch` | temporarily replace a function or object in tests |
| `pytest.raises` | assert that a block raises |
| `monkeypatch.setenv` (pytest) | temporary environment variables |
| `httpx.Client()` / `AsyncClient()` | pooled HTTP connections |
| `sqlite3.connect()` | `with conn:` commits or rolls back a transaction |
| `torch.no_grad()` | disable gradient tracking during inference |
| `decimal.localcontext()` | temporary numeric precision |

Temporarily set an environment variable:

```python
import os
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def env_var(name: str, value: str) -> Iterator[None]:
    old = os.environ.get(name)
    os.environ[name] = value
    try:
        yield
    finally:
        if old is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = old


with env_var("ANTHROPIC_MODEL", "test-model"):
    print(os.environ["ANTHROPIC_MODEL"])
```

---

## 14. Async context managers

For `async` code (many concurrent LLM calls), use `async with`, implemented with `__aenter__` / `__aexit__` or `@asynccontextmanager`.

```python
import asyncio
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager


@asynccontextmanager
async def atimer(label: str) -> AsyncIterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.2f}s")


async def main() -> None:
    async with atimer("two sleeps"):
        await asyncio.gather(asyncio.sleep(0.1), asyncio.sleep(0.1))


asyncio.run(main())
```

Real-world uses: `async with httpx.AsyncClient() as client:`, `async with asyncio.Semaphore(5):` to cap concurrent API calls, `async with asyncio.timeout(10):` (3.11+) to bound a call.

---

## 15. Putting it together: AI engineering recipes

### Recipe 1: iterate dataset shards and stream-process

```python
import json
from collections.abc import Iterator
from pathlib import Path


def read_jsonl(path: Path) -> Iterator[dict]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def all_rows(root: Path) -> Iterator[dict]:
    for shard in sorted(root.rglob("*.jsonl")):
        yield from read_jsonl(shard)


print(sum(1 for _ in all_rows(Path("outputs"))))
```

The file closes when the generator finishes or is garbage collected. Memory stays flat regardless of dataset size.

### Recipe 2: resumable batch job with an append-only log

```python
import json
from pathlib import Path

done_path = Path("outputs/done_ids.txt")
done_path.parent.mkdir(parents=True, exist_ok=True)
done_path.touch(exist_ok=True)

done = set(done_path.read_text(encoding="utf-8").split())

with done_path.open("a", encoding="utf-8") as log:
    for item_id in ["a", "b", "c"]:
        if item_id in done:
            continue                          # skip finished work after a crash
        # ... call the model here ...
        log.write(item_id + "\n")
        log.flush()                           # persist progress immediately
```

### Recipe 3: cache LLM responses on disk

```python
import hashlib
import json
from pathlib import Path

CACHE = Path("outputs/cache")
CACHE.mkdir(parents=True, exist_ok=True)


def cached_call(prompt: str, call) -> str:
    key = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    path = CACHE / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["response"]
    response = call(prompt)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"prompt": prompt, "response": response}), encoding="utf-8")
    tmp.replace(path)                         # atomic
    return response


print(cached_call("hi", lambda p: p.upper()))
print(cached_call("hi", lambda p: "never called"))     # served from cache
```

### Recipe 4: time and log each model call

```python
import time
from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def timed_call(name: str, sink: list[dict]) -> Iterator[None]:
    start = time.perf_counter()
    status = "ok"
    try:
        yield
    except Exception:
        status = "error"
        raise
    finally:
        sink.append({"name": name, "seconds": time.perf_counter() - start, "status": status})


metrics: list[dict] = []
with timed_call("embed", metrics):
    time.sleep(0.01)
print(metrics[0]["status"])
```

---

## 16. Pitfalls

- **Forgetting `encoding="utf-8"`:** behaviour differs by OS; prompts with non-ASCII text can break.
- **`"w"` truncates immediately** on open. Use `"a"` to append and `"x"` to refuse overwriting.
- **Relative paths depend on the working directory.** Anchor with `Path(__file__).resolve().parent`.
- **Unsorted `glob` / `iterdir`:** order is arbitrary. Sort for reproducibility.
- **Loading huge files with `read_text()`:** iterate with `with path.open()` instead.
- **Leaving files open:** always `with` (or `read_text` / `write_text`). Unclosed handles can lose buffered writes and leak descriptors.
- **`yield` without `try/finally`** in `@contextmanager`: cleanup is skipped if the body raises.
- **Returning `True` from `__exit__` by accident** silently swallows every exception.
- **Reusing a single-use `@contextmanager` object:** call the function again to get a fresh one.
- **Path traversal** when a model or user supplies file names (see `safe_join`).
- **Non-atomic writes of shared files:** use temp file plus `replace`.
- **Blocking file I/O inside `async def`:** it stalls the event loop. Use `await asyncio.to_thread(path.read_text, encoding="utf-8")` for large files.

---

## 17. Exercises

1. Write `ensure_dir(path: Path) -> Path` that creates the directory (with parents) and returns it.
2. Create `data/a.txt`, `data/b.txt`, and `data/sub/c.txt`. Print `sorted(glob("*.txt"))` and `sorted(rglob("*.txt"))` and explain the difference.
3. Write `count_lines(path: Path) -> int` that streams the file with `with path.open(...)` and never loads it all.
4. Implement `read_jsonl(path)` as a generator and `write_jsonl(path, rows)`, then round-trip 1,000 rows.
5. Write `atomic_write_text` and prove it works by raising an exception halfway through writing the temp file; the original file must stay intact.
6. Build a `Timer` class and a `timer` generator with the same behaviour. Add a `.elapsed` result to the generator version by yielding a mutable dict.
7. Write a context manager `change_dir(path)` that does `os.chdir` on entry and restores the old directory on exit, even when an error occurs.
8. Write `safe_join` tests with `pytest.raises` for `"../secret"` and an absolute path argument.
9. Use `ExitStack` to open every `*.txt` under a directory at once and print the first line of each.
10. Wrap an `httpx.Client` in a `with` block and send three requests that share the connection pool.

## Summary

| Concept | Remember |
| --- | --- |
| `Path` | Object-based paths; join with `/` |
| `mkdir(parents=True, exist_ok=True)` | Safe directory creation |
| `read_text` / `write_text` | Small files, auto-closed |
| `with path.open(...)` | Large or streaming files |
| `glob` / `rglob` | Pattern search; `sorted()` for determinism |
| `Path(__file__).resolve().parent` | Anchor paths to the script, not the CWD |
| Atomic write | Temp file plus `replace` |
| Context manager | Guaranteed cleanup around a block |
| Class form | `__enter__` / `__exit__`; holds state |
| `@contextmanager` | Generator with one `yield`; `try/finally` for cleanup |
| `contextlib` | `suppress`, `ExitStack`, `closing`, `redirect_stdout` |
| `async with` | Same idea for async resources |
