# pytest for AI Engineers

pytest is the standard test framework for Python. It is small to start with (plain functions and plain `assert`) and deep when you need it (fixtures, parametrization, markers, plugins, hooks). For an AI engineer it matters more than usual: LLM applications mix deterministic code (parsing, chunking, ranking, metrics) with non-deterministic, slow, paid, networked components. A good test suite isolates the first kind, fakes the second kind, and keeps the two clearly separated.

Audience: a senior software engineer who already writes tests in another language or framework.
Reading time: about 2 hours. The exercises at the end take about 45 more.

Command output below was captured with `--no-header`, with timings normalised to `0.01s` and the project path shown as `<project>`. Everything here was run with pytest 9.1 on Python 3.14 (this repo requires Python 3.13 or newer and pins `pytest>=9.1.1`). Each example in a code block that starts with a `# file:` comment is a real file from one example project and was executed; the output blocks that start with `$ pytest` were captured from real runs. The few parts that depend on plugins that are not installed in this repo (`pytest-cov`, `pytest-xdist`, `pytest-mock`, `pytest-asyncio`, `hypothesis`) are labelled **not run here**.

## Time plan

| # | Section | Minutes |
| --- | --- | --- |
| 1 | Why pytest, and the mental model | 3 |
| 2 | Project setup, configuration, running tests | 6 |
| 3 | Writing tests: discovery, `assert`, classes | 6 |
| 4 | Exceptions, warnings, and approximate comparison | 6 |
| 5 | Fixtures | 19 |
| 6 | Parametrization | 8 |
| 7 | Markers: skip, xfail, custom | 5 |
| 8 | Built-in fixtures | 8 |
| 9 | Test doubles and mocking | 10 |
| 10 | Testing async code | 4 |
| 11 | Testing AI and LLM code | 12 |
| 12 | Organising tests and imports | 5 |
| 13 | Command line and debugging | 6 |
| 14 | Plugins and the ecosystem | 4 |
| 15 | Hooks and customisation | 6 |
| 16 | Test design | 5 |
| 17 | CI and coverage | 3 |
| 18 | Pitfalls | 4 |

---

## 1. Why pytest, and the mental model

### What you get

- **Plain functions and plain `assert`.** No base class, no `self.assertEqual`. pytest rewrites `assert` statements at import time so a failure shows the values on both sides, a diff, and the sub-expressions.
- **Fixtures.** Dependency injection for test setup and teardown, with scopes, composition, parametrization, and automatic cleanup.
- **Parametrization.** One test body, many data cases, each reported separately.
- **Markers.** Tag tests (`slow`, `network`, `llm`), skip or expect failures, and select subsets from the command line.
- **Rich failure output and introspection.** Diffs for dicts, lists, strings, dataclasses; locals on request; `--pdb` to drop into a debugger.
- **A plugin system.** Coverage, parallelism, async support, mocking helpers, property-based testing, snapshots, and your own hooks.
- It also runs `unittest` test cases and doctests, so you can adopt it gradually.

### The lifecycle of a test run

```text
configure -> collect -> for each test: setup -> call -> teardown -> report
```

1. **Configure.** pytest finds the rootdir and the config file, loads plugins and `conftest.py` files.
2. **Collect.** It imports test modules and turns functions, classes, and parametrized cases into **items**, each with a **node id** like `tests/test_text_utils.py::test_mean`.
3. **Run.** For each item: build the fixtures it needs (**setup**), run the test function (**call**), then tear the fixtures down in reverse order (**teardown**).
4. **Report.** Each phase can fail independently.

### Outcomes

- **passed** (`.`): the call phase finished without an exception.
- **failed** (`F`): an `assert` failed or an exception escaped the test body.
- **error** (`E`): a failure in **setup or teardown** (usually a fixture). The test body never ran, or cleanup failed. Reading `E` versus `F` correctly saves time: `E` means "look at the fixture", `F` means "look at the code under test".
- **skipped** (`s`): not run on purpose.
- **xfailed** (`x`): expected to fail, and did.
- **xpassed** (`X`): expected to fail, but passed.

### The testing pyramid for AI applications

```text
          few         end-to-end evals against a real model (slow, paid, non-deterministic)
        some          integration tests: real HTTP stack against a fake server, real files, real DB
      many            unit tests: parsing, prompts, chunking, ranking, metrics, validation (fast, deterministic)
```

Keep the base large. Anything that calls a real model belongs in a separately marked, opt-in tier (section 11).

---

## 2. Project setup, configuration, running tests

### Install and run

This repo already depends on pytest (`pyproject.toml`). In another project:

```bash
uv add --dev pytest          # or: pip install pytest
uv run pytest                # run everything pytest can find
uv run pytest -q             # quieter
python -m pytest             # same, but also puts the current directory on sys.path
```

`python -m pytest` and `pytest` differ in one way that bites people: the former adds the **current working directory** to `sys.path`. If imports work with one and not the other, that is why. Prefer the explicit `pythonpath` setting below.

### The example project used in this guide

Every example below belongs to one small project, so files can import each other:

```text
llm_toolkit/
├── pytest.ini
├── src/
│   ├── text_utils.py       chunking and counting helpers
│   ├── retry.py            retry with an injectable sleep
│   ├── llm_client.py       ChatClient protocol, HTTP client, structured output loop
│   ├── ticket.py           the Pydantic model from m1-foundations/ticket.py
│   └── message.py          the dataclasses from m1-foundations/message.py
└── tests/
    ├── conftest.py
    └── test_*.py
```

`ticket.py` and `message.py` are copied unchanged from this repo's `m1-foundations/`. The code under test is deliberately small so the testing techniques stay in focus.

### Configuration

pytest reads settings from the first config file it finds, searching upwards from the arguments. The usual choices:

- `pytest.ini`: only pytest settings.
- `pyproject.toml`: `[tool.pytest]` (native TOML, new in pytest 9) or `[tool.pytest.ini_options]` (the older, string-based form that still works).
- `tox.ini` or `setup.cfg`: legacy.

A solid starting `pytest.ini`:

```ini
# file: pytest.ini
[pytest]
minversion = 9.0
testpaths = tests
pythonpath = src
addopts = -ra --strict-markers --strict-config
markers =
    slow: tests that take more than about a second
    network: tests that call real external services
    llm: tests that call a real LLM (need --run-llm)
    temperature(value): sampling temperature read by the temperature fixture
filterwarnings =
    error
```

What each line does:

- `minversion`: fail early on an old pytest.
- `testpaths`: where to look when no path is given on the command line.
- `pythonpath`: directories added to `sys.path` before collection, so `from text_utils import ...` works without installing the package.
- `addopts`: options always applied. `-ra` prints a summary line for every non-passing test (skipped, xfailed, failed, errors). `--strict-markers` turns a typo like `@pytest.mark.slwo` into an error instead of a silent no-op. `--strict-config` does the same for unknown config keys.
- `markers`: register your custom markers.
- `filterwarnings = error`: any warning becomes a test failure, so deprecations are fixed instead of accumulating.

The same configuration as native TOML in `pyproject.toml` (pytest 9):

```toml
[tool.pytest]
minversion = "9.0"
testpaths = ["tests"]
pythonpath = ["src"]
addopts = ["-ra", "--strict-markers", "--strict-config"]
markers = [
    "slow: tests that take more than about a second",
    "network: tests that call real external services",
    "llm: tests that call a real LLM (need --run-llm)",
    "temperature(value): sampling temperature read by the temperature fixture",
]
filterwarnings = ["error"]
```

Native TOML has real types (lists and booleans) instead of space-separated strings. The older `[tool.pytest.ini_options]` table accepts the same keys but as strings for list values.

pytest 9 also has a single switch, `strict = true`, which turns on all strictness options (`strict_config`, `strict_markers`, `strict_xfail`, `strict_parametrization_ids`). Use it for new projects.

For this repo specifically (tests live next to code in `m1-foundations/`), the equivalent would be:

```toml
[tool.pytest]
minversion = "9.0"
testpaths = ["m1-foundations"]
pythonpath = ["m1-foundations"]
addopts = ["-ra"]
strict = true
```

Other useful settings: `norecursedirs` (skip directories), `python_files` / `python_classes` / `python_functions` (discovery patterns), `log_cli` and `log_cli_level` (live logging), `tmp_path_retention_policy`, `faulthandler_timeout`, `xfail_strict`, `required_plugins`, `anyio_mode`.

### Where does the rootdir come from?

The **rootdir** is the common ancestor of the arguments, moved up to the directory holding the config file if there is one. It is shown in the header (`rootdir: ...`) and anchors node ids and the cache directory. When your config does not seem to be picked up, look at the header of a normal run: it prints `rootdir:` and `configfile:`.

---

## 3. Writing tests: discovery, `assert`, classes

### Discovery rules

By default pytest collects:

- files named `test_*.py` or `*_test.py`,
- inside them, functions named `test_*`,
- classes named `Test*` that have **no `__init__` method**, and their `test_*` methods,
- `unittest.TestCase` subclasses.

Nothing else runs. A function called `check_mean` is never a test; a `TestFoo` class with an `__init__` is skipped with a warning.

### The code under test

```python
# file: src/text_utils.py
from collections import Counter


def word_count(text: str) -> dict[str, int]:
    """Case-insensitive word frequencies."""
    return dict(Counter(text.lower().split()))


def chunk_text(text: str, size: int, overlap: int = 0) -> list[str]:
    """Split text into chunks of `size` characters that overlap by `overlap`."""
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must satisfy 0 <= overlap < size")
    if not text:
        return []
    step = size - overlap
    return [text[i : i + size] for i in range(0, max(len(text) - overlap, 1), step)]


def mean(values: list[float]) -> float:
    if not values:
        raise ValueError("mean of empty list")
    return sum(values) / len(values)
```

### The first tests

```python
# file: tests/test_s03_basics.py
import pytest
from text_utils import chunk_text, mean, word_count


def test_word_count_is_case_insensitive():
    assert word_count("the The THE cat") == {"the": 3, "cat": 1}


def test_chunk_text_without_overlap():
    assert chunk_text("abcdefghij", size=4) == ["abcd", "efgh", "ij"]


def test_chunk_text_with_overlap():
    assert chunk_text("abcdefghij", size=4, overlap=1) == ["abcd", "defg", "ghij"]


def test_chunk_text_of_empty_string_is_empty():
    assert chunk_text("", size=4) == []


def test_mean():
    assert mean([1, 2, 3, 4]) == 2.5


class TestChunkTextValidation:
    """A class groups related tests. It needs no base class and no __init__."""

    def test_size_must_be_positive(self):
        with pytest.raises(ValueError, match="size must be positive"):
            chunk_text("abc", size=0)

    def test_overlap_must_be_smaller_than_size(self):
        with pytest.raises(ValueError, match="overlap"):
            chunk_text("abc", size=2, overlap=2)
```

Run it:

```text
$ pytest -v tests/test_s03_basics.py
============================= test session starts ==============================
collecting ... collected 7 items

tests/test_s03_basics.py::test_word_count_is_case_insensitive PASSED     [ 14%]
tests/test_s03_basics.py::test_chunk_text_without_overlap PASSED         [ 28%]
tests/test_s03_basics.py::test_chunk_text_with_overlap PASSED            [ 42%]
tests/test_s03_basics.py::test_chunk_text_of_empty_string_is_empty PASSED [ 57%]
tests/test_s03_basics.py::test_mean PASSED                               [ 71%]
tests/test_s03_basics.py::TestChunkTextValidation::test_size_must_be_positive PASSED [ 85%]
tests/test_s03_basics.py::TestChunkTextValidation::test_overlap_must_be_smaller_than_size PASSED [100%]

============================== 7 passed in 0.01s ===============================
```

Reading the output: each line is a **node id** (`file::function` or `file::Class::method`). You can run exactly one test by passing its node id:

```bash
pytest tests/test_s03_basics.py::test_mean
pytest tests/test_s03_basics.py::TestChunkTextValidation
pytest tests/test_s03_basics.py::TestChunkTextValidation::test_size_must_be_positive
```

Classes are only for grouping and for sharing fixtures (`@pytest.mark.usefixtures`); there is **one new instance of the class per test**, so instance attributes set in one test never leak into another.

### Plain `assert` and its introspection

Use ordinary Python expressions: `==`, `in`, `is`, `isinstance`, `any(...)`, comparisons, anything. pytest's assertion rewriting re-evaluates the pieces on failure and explains them. A scratch file with deliberately failing tests:

```python
# file: demos/test_assert_demo.py
import pytest


def test_dict_diff():
    assert {"a": 1, "b": 2} == {"a": 1, "b": 3}


def test_list_diff():
    assert [1, 2, 3] == [1, 2, 4]


def test_membership():
    assert "cat" in "the dog sat"


def test_float():
    assert 0.1 + 0.2 == pytest.approx(0.31)


def test_multiline_string():
    assert "line1\nline2\nline3" == "line1\nlineX\nline3"
```

```text
$ pytest --tb=short -q demos/test_assert_demo.py
FFFFF                                                                    [100%]
=================================== FAILURES ===================================
________________________________ test_dict_diff ________________________________
demos/test_assert_demo.py:5: in test_dict_diff
    assert {"a": 1, "b": 2} == {"a": 1, "b": 3}
E   AssertionError: assert {'a': 1, 'b': 2} == {'a': 1, 'b': 3}
E     
E     Omitting 1 identical items, use -vv to show
E     Differing items:
E     {'b': 2} != {'b': 3}
E     Use -v to get more diff
________________________________ test_list_diff ________________________________
demos/test_assert_demo.py:9: in test_list_diff
    assert [1, 2, 3] == [1, 2, 4]
E   assert [1, 2, 3] == [1, 2, 4]
E     
E     At index 2 diff: 3 != 4
E     Use -v to get more diff
_______________________________ test_membership ________________________________
demos/test_assert_demo.py:13: in test_membership
    assert "cat" in "the dog sat"
E   AssertionError: assert 'cat' in 'the dog sat'
__________________________________ test_float __________________________________
demos/test_assert_demo.py:17: in test_float
    assert 0.1 + 0.2 == pytest.approx(0.31)
E   assert 0.30000000000000004 == 0.31 ± 3.1e-07
E     
E     comparison failed
E     Obtained: 0.30000000000000004
E     Expected: 0.31 ± 3.1e-07
____________________________ test_multiline_string _____________________________
demos/test_assert_demo.py:21: in test_multiline_string
    assert "line1\nline2\nline3" == "line1\nlineX\nline3"
E   AssertionError: assert 'line1\nline2\nline3' == 'line1\nlineX\nline3'
E     
E       line1
E     - lineX
E     ?     ^
E     + line2
E     ?     ^
E       line3
=========================== short test summary info ============================
FAILED demos/test_assert_demo.py::test_dict_diff - AssertionError: assert {'a...
FAILED demos/test_assert_demo.py::test_list_diff - assert [1, 2, 3] == [1, 2, 4]
FAILED demos/test_assert_demo.py::test_membership - AssertionError: assert 'c...
FAILED demos/test_assert_demo.py::test_float - assert 0.30000000000000004 == ...
FAILED demos/test_assert_demo.py::test_multiline_string - AssertionError: ass...
5 failed in 0.01s
```

Things to notice:

- Dicts show the **differing items** and say how many identical ones were omitted. `-v` or `-vv` shows the full diff.
- Lists point at the **first index that differs**.
- Strings show a line-by-line diff with `?` markers under the differing characters.
- `pytest.approx` reports the value, the expected value, and the tolerance.

### Assertion rules of thumb

- Assert **one behaviour** per test. Several `assert` lines are fine if they describe the same outcome, but remember the first failing one stops the test. When you want every check to run, use subtests (below) or `pytest-check`-style soft assertions.
- Add a message only when the expression is not self-explanatory: `assert score > 0.9, f"score too low for {doc_id}"`.
- **Never** write `assert (cond, "message")`. A non-empty tuple is always true, so it can never fail. Python warns about this at compile time.
- Do not compare floats with `==`. Use `pytest.approx` (next section).
- Assert on the **result or observable effect**, not on how it was computed.

### Subtests

pytest 9 has subtests built in. Each `with subtests.test(...)` block is reported on its own, and one failing iteration does not stop the others:

```python
# file: tests/test_s03_subtests.py
from text_utils import chunk_text


def test_every_chunk_fits_in_size(subtests):
    text = "abcdefghijklmnopqrstuvwxyz"
    for size in (1, 2, 3, 5, 8):
        with subtests.test(msg="chunk size", size=size):
            assert all(len(c) <= size for c in chunk_text(text, size=size))
```

Use subtests when the cases are generated inside the test or are too dynamic for parametrization. When the cases are known up front, prefer `@pytest.mark.parametrize` (section 6), which gives each case its own node id and lets you select it with `-k`.

---

## 4. Exceptions, warnings, and approximate comparison

### `pytest.raises`

```python
# file: tests/test_s04_errors.py
import pytest
from text_utils import chunk_text, mean


class QuotaError(Exception):
    def __init__(self, remaining: int) -> None:
        super().__init__(f"quota exceeded ({remaining} left)")
        self.remaining = remaining


def test_raises_with_match():
    # `match` is a regular expression searched in str(exception)
    with pytest.raises(ValueError, match=r"size must be positive"):
        chunk_text("abc", size=0)


def test_inspect_the_exception():
    with pytest.raises(ValueError) as excinfo:
        mean([])
    assert excinfo.type is ValueError
    assert str(excinfo.value) == "mean of empty list"
    assert excinfo.exconly() == "ValueError: mean of empty list"


def test_raises_with_check_callable():
    # `check` receives the exception and must return True for the test to pass
    with pytest.raises(QuotaError, check=lambda e: e.remaining == 0):
        raise QuotaError(0)


def test_exception_group():
    def run_batch():
        raise ExceptionGroup("batch failed", [ValueError("a"), TypeError("b")])

    with pytest.RaisesGroup(ValueError, TypeError):
        run_batch()
```

Key points:

- Only the **last statement that raises** matters. Keep the `with` block to a single call. Extra code inside can raise the expected exception for the wrong reason.
- Use `match=` to pin the message so an unrelated `ValueError` does not make the test pass. It uses `re.search`, so escape regex characters (`re.escape(...)`) when matching literal text.
- If nothing is raised the test fails with `DID NOT RAISE`; if a different exception is raised it propagates as a normal failure.
- `pytest.RaisesGroup` (and `pytest.RaisesExc`) match `ExceptionGroup`s from `asyncio.TaskGroup` and similar.
- `pytest.raises(..., check=...)` is the clean way to assert on exception attributes.

What a failing `raises` looks like:

```python
# file: demos/test_raises_demo.py
import pytest


def test_nothing_raised():
    with pytest.raises(ValueError):
        pass


def test_wrong_message():
    with pytest.raises(ValueError, match="size"):
        raise ValueError("bad overlap")
```

```text
$ pytest --tb=short -q demos/test_raises_demo.py
FF                                                                       [100%]
=================================== FAILURES ===================================
_____________________________ test_nothing_raised ______________________________
demos/test_raises_demo.py:5: in test_nothing_raised
    with pytest.raises(ValueError):
         ^^^^^^^^^^^^^^^^^^^^^^^^^
E   Failed: DID NOT RAISE ValueError
______________________________ test_wrong_message ______________________________
demos/test_raises_demo.py:10: in test_wrong_message
    with pytest.raises(ValueError, match="size"):
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E   AssertionError: Regex pattern did not match.
E     Expected regex: 'size'
E     Actual message: 'bad overlap'
=========================== short test summary info ============================
FAILED demos/test_raises_demo.py::test_nothing_raised - Failed: DID NOT RAISE...
FAILED demos/test_raises_demo.py::test_wrong_message - AssertionError: Regex ...
2 failed in 0.01s
```

### Warnings

```python
# file: tests/test_s04_warnings.py
import warnings

import pytest


def old_api() -> int:
    warnings.warn("old_api is deprecated, use new_api", DeprecationWarning, stacklevel=2)
    return 1


def test_warns_with_match():
    with pytest.warns(DeprecationWarning, match="new_api"):
        assert old_api() == 1


def test_deprecated_call_shortcut():
    with pytest.deprecated_call():
        old_api()
```

With `filterwarnings = error` in the config, an unexpected warning fails the test, which is exactly what you want for catching deprecations early. `pytest.warns` captures the warning so it does not escape.

### Approximate comparison

Floating-point results should never be compared with `==`.

```python
# file: tests/test_s04_approx.py
import pytest


def test_scalar():
    assert 0.1 + 0.2 == pytest.approx(0.3)


def test_tolerances():
    assert 100.4 == pytest.approx(100, rel=0.01)       # within 1 percent
    assert 0.001 == pytest.approx(0, abs=0.01)         # absolute tolerance, needed near zero


def test_collections():
    assert [0.1 + 0.2, 1.0] == pytest.approx([0.3, 1.0])
    assert {"p": 0.1 + 0.2} == pytest.approx({"p": 0.3})
    assert (0.1 + 0.2, 0.2 + 0.4) == pytest.approx((0.3, 0.6))
```

The default tolerance is relative `1e-6` with an absolute floor of `1e-12`. Near zero a purely relative tolerance is meaningless, so set `abs=` when the expected value can be `0`. `approx` also works with NumPy arrays (section 11).

### Imperative outcomes

```python
# file: tests/test_s04_imperative.py
import pytest


def test_skip_from_inside():
    pytest.skip("shows how to skip imperatively")


def test_importorskip():
    numpy = pytest.importorskip("numpy")           # skips the test if the import fails
    assert numpy.array([1, 2, 3]).sum() == 6


def test_xfail_from_inside():
    pytest.xfail("known bug, tracked elsewhere")


def test_explicit_failure():
    if False:
        pytest.fail("never reached")
```

- `pytest.skip(reason)` and `pytest.xfail(reason)` stop the test immediately. Prefer the declarative markers in section 7 when the condition is known at import time.
- `pytest.fail(msg)` fails with a message and hides the helper frames from the traceback.
- `pytest.importorskip("pkg")` returns the module or skips.

---

## 5. Fixtures

A **fixture** is a function that provides something a test needs (data, an object, a temporary directory, a fake client) and optionally cleans it up afterwards. Tests ask for fixtures **by naming them as parameters**; pytest finds the fixture with that name, runs it, and passes in the result. This is dependency injection with the test as the consumer.

### The simplest fixture

```python
# file: tests/test_s05_basics.py
import itertools

import pytest
from message import Conversation
from ticket import Ticket


@pytest.fixture
def numbers() -> list[int]:
    return [1, 2, 3]


def test_mutates_the_list(numbers):
    numbers.append(4)
    assert numbers == [1, 2, 3, 4]


def test_gets_a_fresh_list(numbers):
    assert numbers == [1, 2, 3]            # the previous test's append is gone


@pytest.fixture
def conversation() -> Conversation:
    convo = Conversation()
    convo.add("system", "You are terse.")
    return convo


def test_fixtures_can_return_domain_objects(conversation):
    conversation.add("user", "hi")
    assert [m.role for m in conversation.messages] == ["system", "user"]


@pytest.fixture
def make_ticket():
    """A factory fixture: returns a function so each test can customise what it builds."""
    ids = itertools.count(1)

    def _make(**overrides) -> Ticket:
        data = {"id": next(ids), "title": "Login bug", "priority": "medium", **overrides}
        return Ticket.model_validate(data)

    return _make


def test_factory_gives_unique_ids(make_ticket):
    first, second = make_ticket(), make_ticket(priority="high")
    assert (first.id, second.id) == (1, 2)
    assert second.priority == "high"
```

Rules of the road:

- **Function scope is the default.** The fixture runs again for every test that requests it, so tests cannot affect each other through it.
- The fixture's **name** is what tests ask for. The return value is what they receive.
- **Factory fixtures** (a fixture that returns a function) are the right tool when tests need several variations of an object, or several instances in one test.
- Fixtures can ask for other fixtures, and pytest builds the dependency graph for you.

### Teardown with `yield`

Use `yield` instead of `return` when the fixture needs cleanup. Everything before `yield` is setup; everything after is teardown, and **teardown runs even if the test failed**.

```python
# file: tests/test_s05_yield.py
import pytest


class FakeDB:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.closed = False

    def insert(self, row: dict) -> None:
        self.rows.append(row)

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def db():
    conn = FakeDB()
    yield conn                  # this value is handed to the test
    conn.close()                # teardown: runs after the test, pass or fail


@pytest.fixture
def seeded_db(db):
    db.insert({"id": 1})
    return db


def test_insert(seeded_db):
    seeded_db.insert({"id": 2})
    assert [row["id"] for row in seeded_db.rows] == [1, 2]
    assert not seeded_db.closed
```

`--setup-show` prints exactly when each fixture is set up and torn down. Teardown happens in the **reverse order** of setup:

```text
$ pytest --setup-show tests/test_s05_yield.py
============================= test session starts ==============================
collected 1 item

tests/test_s05_yield.py 
        SETUP    F monkeypatch
        SETUP    F _no_real_credentials (fixtures used: monkeypatch)
        SETUP    F db
        SETUP    F seeded_db (fixtures used: db)
        tests/test_s05_yield.py::test_insert (fixtures used: _no_real_credentials, db, monkeypatch, request, seeded_db) .
        TEARDOWN F seeded_db
        TEARDOWN F db
        TEARDOWN F _no_real_credentials
        TEARDOWN F monkeypatch

============================== 1 passed in 0.01s ===============================
```

The `F` after `SETUP` and `TEARDOWN` is the fixture's scope (function). `monkeypatch` and `_no_real_credentials` appear because the autouse fixture in `tests/conftest.py` (introduced below) applies to every test and itself requests `monkeypatch`. Teardown order is `seeded_db`, then `db`: the fixture that depended on another is released first.

Alternatives to `yield` are `request.addfinalizer(fn)` (callable cleanup, registered even when setup fails halfway) and context managers (`with` blocks around a `yield`):

```python
# pseudo-code: fragment, not run on its own
@pytest.fixture
def server():
    with start_test_server() as srv:        # hypothetical context manager
        yield srv                            # cleanup happens when the with block exits
```

### What setup and teardown failures look like

```python
# file: demos/test_fixture_errors.py
import pytest


@pytest.fixture
def resource():
    print("resource: setup")
    yield "r"
    print("resource: teardown")


@pytest.fixture
def broken(resource):
    raise RuntimeError("cannot connect")


def test_body_fails(resource):
    assert False, "assertion inside the test body"


def test_setup_fails(broken):
    pass
```

```text
$ pytest --tb=line -q demos/test_fixture_errors.py
FE                                                                       [100%]
==================================== ERRORS ====================================
______________________ ERROR at setup of test_setup_fails ______________________
E   RuntimeError: cannot connect
---------------------------- Captured stdout setup -----------------------------
resource: setup
=================================== FAILURES ===================================
E   AssertionError: assertion inside the test body
    assert False
---------------------------- Captured stdout setup -----------------------------
resource: setup
<project>/demos/test_fixture_errors.py:17: AssertionError: assertion inside the test body
=========================== short test summary info ============================
ERROR demos/test_fixture_errors.py::test_setup_fails - RuntimeError: cannot c...
FAILED demos/test_fixture_errors.py::test_body_fails - AssertionError: assert...
1 failed, 1 error in 0.01s
```

`F` marks a failure in the test body; `E` marks a failure while building a fixture. Even when `broken` raised, `resource`, which was already set up, was still torn down (run with `-s` to watch `resource: teardown` print after each test, including the failing ones).

### Scopes

`scope` controls how long a fixture value lives and how many times it is built:

- `function` (default): once per test.
- `class`: once per test class.
- `module`: once per test file.
- `package`: once per package directory.
- `session`: once per run.

Wider scopes are for **expensive and effectively read-only** resources: loading an embedding model, starting a container, compiling a regex table, building a big immutable dataset.

```python
# file: tests/test_s05_scopes.py
import pytest

loads: list[str] = []


@pytest.fixture(scope="module")
def embedding_model():
    loads.append("model loaded")        # imagine a slow download or load here
    return {"name": "tiny-embedder", "dim": 8}


def test_first_user_of_the_model(embedding_model):
    assert embedding_model["dim"] == 8


def test_second_user_of_the_model(embedding_model):
    assert loads == ["model loaded"]    # built once, shared by both tests
```

```text
$ pytest --setup-show tests/test_s05_scopes.py
============================= test session starts ==============================
collected 2 items

tests/test_s05_scopes.py 
    SETUP    M embedding_model
        SETUP    F monkeypatch
        SETUP    F _no_real_credentials (fixtures used: monkeypatch)
        tests/test_s05_scopes.py::test_first_user_of_the_model (fixtures used: _no_real_credentials, embedding_model, monkeypatch, request) .
        TEARDOWN F _no_real_credentials
        TEARDOWN F monkeypatch
        SETUP    F monkeypatch
        SETUP    F _no_real_credentials (fixtures used: monkeypatch)
        tests/test_s05_scopes.py::test_second_user_of_the_model (fixtures used: _no_real_credentials, embedding_model, monkeypatch, request) .
        TEARDOWN F _no_real_credentials
        TEARDOWN F monkeypatch
    TEARDOWN M embedding_model

============================== 2 passed in 0.01s ===============================
```

`M` means module scope. The model was set up once before the first test and torn down after the last one in the file.

Scope rules:

- A fixture may only depend on fixtures with the **same or a wider** scope. A session fixture cannot use a function fixture, because the narrower one would not exist yet. pytest reports this as `ScopeMismatch`.
- Wide-scope fixtures that return **mutable** objects leak state between tests. Either return something immutable, return a fresh copy per test through a function-scoped wrapper fixture, or reset state in an autouse function fixture.
- `scope` can also be a callable `(fixture_name, config) -> str` for dynamic scoping, for example to widen a scope when an option is passed.

```python
# file: demos/test_scope_mismatch.py
import pytest


@pytest.fixture
def per_test():
    return 1


@pytest.fixture(scope="session")
def session_level(per_test):
    return per_test


def test_mismatch(session_level):
    pass
```

```text
$ pytest --tb=line -q demos/test_scope_mismatch.py
E                                                                        [100%]
==================================== ERRORS ====================================
_______________________ ERROR at setup of test_mismatch ________________________
ScopeMismatch: You tried to access the function scoped fixture per_test with a session scoped request object. Requesting fixture stack:
demos/test_scope_mismatch.py:9:  def session_level(per_test)
Requested fixture:
demos/test_scope_mismatch.py:4:  def per_test()
=========================== short test summary info ============================
ERROR demos/test_scope_mismatch.py::test_mismatch - Failed: ScopeMismatch: Yo...
1 error in 0.01s
```

### Fixtures that need other fixtures and built-ins

```python
# file: tests/test_s05_composition.py
import pytest


@pytest.fixture
def prompt_dir(tmp_path):                      # built-in fixture used inside yours
    d = tmp_path / "prompts"
    d.mkdir()
    (d / "summarize.txt").write_text("Summarise: {text}", encoding="utf-8")
    return d


@pytest.fixture
def prompt_template(prompt_dir):
    return (prompt_dir / "summarize.txt").read_text(encoding="utf-8")


def test_template_renders(prompt_template):
    assert prompt_template.format(text="hello") == "Summarise: hello"
```

### Autouse fixtures and `conftest.py`

`autouse=True` applies a fixture to every test in its scope without being requested. Use it sparingly, for setup that **must** always happen, such as isolating the environment.

Fixtures defined in a `conftest.py` are available to every test in that directory and below, without any import. This is the shared fixtures file for the example project:

```python
# file: tests/conftest.py
import numpy as np
import pytest


@pytest.fixture(autouse=True)
def _no_real_credentials(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """No test may pick up a real key from the developer's shell or .env file."""
    if request.node.get_closest_marker("llm"):
        return                                   # opt-in live tests (section 11) need real credentials
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def model_name() -> str:
    return "default-model"


@pytest.fixture
def rng() -> np.random.Generator:
    """A seeded generator: random test data that is identical on every run."""
    return np.random.default_rng(1234)
```

```python
# file: tests/test_s05_autouse.py
import os


def test_no_real_credentials_leak_into_tests():
    assert os.getenv("ANTHROPIC_API_KEY") is None
    assert os.getenv("OPENAI_API_KEY") is None
```

The leading underscore on `_no_real_credentials` signals "side-effect fixture, nobody should request me by name". This one fixture guarantees that no test in the suite can accidentally call a real, paid API with credentials from your shell.

### Parametrized fixtures and the `request` object

`params` runs every test that uses the fixture once per parameter. The current value is on `request.param`:

```python
# file: tests/test_s05_params.py
import pytest


@pytest.fixture(params=["tiny", "large"])
def model_cfg(request):
    max_tokens = 16 if request.param == "tiny" else 1024
    return {"name": request.param, "max_tokens": max_tokens}


def test_every_model_config_has_a_token_limit(model_cfg):
    assert model_cfg["max_tokens"] > 0


def test_request_object_introspection(request, model_name):
    assert request.node.name == "test_request_object_introspection"
    assert request.getfixturevalue("model_name") == model_name == "default-model"
```

```text
$ pytest -v tests/test_s05_params.py
============================= test session starts ==============================
collecting ... collected 3 items

tests/test_s05_params.py::test_every_model_config_has_a_token_limit[tiny] PASSED [ 33%]
tests/test_s05_params.py::test_every_model_config_has_a_token_limit[large] PASSED [ 66%]
tests/test_s05_params.py::test_request_object_introspection PASSED       [100%]

============================== 3 passed in 0.01s ===============================
```

The `request` fixture describes the **requesting context**:

- `request.param`: the current parameter in a parametrized fixture.
- `request.node`: the test item (name, markers, and so on); `request.node.get_closest_marker("name")` reads marker arguments.
- `request.config`: the pytest config (options, ini values).
- `request.getfixturevalue("name")`: fetch a fixture dynamically, only when needed.
- `request.addfinalizer(fn)`: register cleanup.
- `request.scope`, `request.function`, `request.module`, `request.cls`.

### Overriding fixtures

A fixture can be overridden closer to the test. The closest definition wins, in this order: **parameter value, class, module, `conftest.py` nearest to the test, parent `conftest.py` files, plugins**.

```python
# file: tests/test_s05_override.py
import pytest


@pytest.fixture
def model_name():
    return "module-model"


def test_module_overrides_conftest(model_name):
    assert model_name == "module-model"


class TestClassOverride:
    @pytest.fixture
    def model_name(self):
        return "class-model"

    def test_class_overrides_module(self, model_name):
        assert model_name == "class-model"


@pytest.mark.parametrize("model_name", ["direct-value"])
def test_parametrize_overrides_fixture(model_name):
    assert model_name == "direct-value"
```

A fixture can also **extend** the one it overrides by requesting it under the same name:

```python
# file: tests/api/conftest.py
import pytest


@pytest.fixture
def model_name(model_name):
    return f"{model_name}+api"       # `model_name` on the right is the parent conftest's fixture
```

```python
# file: tests/api/test_s05_api_override.py
def test_subdirectory_conftest_extends_parent(model_name):
    assert model_name == "default-model+api"
```

Directory-level conftest layering is how you specialise a suite: a `tests/integration/conftest.py` can swap the fake client for a real one without touching any test.

### `usefixtures`, `name=`, and xunit-style setup

```python
# file: tests/test_s05_misc.py
import os

import pytest


@pytest.fixture
def fake_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))


@pytest.mark.usefixtures("fake_home")          # run the fixture without receiving its value
class TestWithFakeHome:
    def test_home_is_the_temp_directory(self, tmp_path):
        assert os.environ["HOME"] == str(tmp_path)


@pytest.fixture(name="client_cfg")             # the public name differs from the function name
def _client_cfg_fixture():
    return {"timeout": 5}


def test_named_fixture(client_cfg):
    assert client_cfg["timeout"] == 5


class TestXUnitStyle:
    """pytest also supports the older setup_method / teardown_method style."""

    def setup_method(self, method):
        self.items = []

    def test_a(self):
        self.items.append(1)
        assert self.items == [1]

    def test_b(self):
        assert self.items == []                 # setup_method ran again: fresh state
```

Prefer fixtures to `setup_method` / `setup_class` / `setup_module`: fixtures are composable, explicit, scoped, and show up in `--setup-show`.

### Inspecting fixtures

```bash
pytest --fixtures                   # list every fixture visible to the collected tests, with docstrings
pytest --fixtures-per-test -k mean  # which fixtures each selected test uses
pytest --setup-show                 # live setup/teardown trace
pytest --setup-plan                 # what would be set up, without running tests
```

Fixture docstrings appear in `--fixtures`, so write one for anything shared.

### Fixture design rules

- **Request what you use.** Prefer an explicit parameter over `autouse`. Reserve autouse for isolation (env vars, current directory, caches, global state).
- **Name fixtures after what they provide** (`conversation`, `db`, `make_ticket`), not after what they do.
- **Keep fixtures small and composable.** Build bigger ones by requesting smaller ones.
- **Factories over shared mutable objects.** If tests tweak the object, give each test its own through a factory or function scope.
- **Match scope to cost and mutability.** Cheap or mutable: function. Expensive and immutable: module or session.
- **Do the cleanup in the fixture**, not at the end of a test, so it runs on failure too.
- A fixture should not silently depend on test execution order or on files left behind by other tests.

---

## 6. Parametrization

`@pytest.mark.parametrize` runs one test function against many inputs. Each case is its own test with its own node id and its own pass/fail result.

```python
# file: tests/test_s06_param.py
import contextlib
from dataclasses import dataclass

import pytest
from text_utils import chunk_text, mean, word_count


@pytest.mark.parametrize(
    "text, expected",
    [
        ("a b a", {"a": 2, "b": 1}),
        ("", {}),
        ("Hello hello", {"hello": 2}),
    ],
)
def test_word_count(text, expected):
    assert word_count(text) == expected


@pytest.mark.parametrize(
    "values, expected",
    [
        pytest.param([1, 2, 3], 2.0, id="ints"),
        pytest.param([0.5, 1.5], 1.0, id="floats"),
        pytest.param(
            [],
            None,
            id="empty-list",
            marks=pytest.mark.xfail(raises=ValueError, reason="mean([]) raises by design"),
        ),
    ],
)
def test_mean_cases(values, expected):
    assert mean(values) == expected


# Stacked decorators multiply: 2 texts x 3 sizes = 6 tests
@pytest.mark.parametrize("text", ["abcdef", "abcdefg"])
@pytest.mark.parametrize("size", [1, 2, 3])
def test_chunks_reassemble_to_the_text(text, size):
    assert "".join(chunk_text(text, size=size)) == text


# Cases that sometimes expect an exception
@pytest.mark.parametrize(
    "size, overlap, error",
    [
        (3, 0, None),
        (0, 0, "size must be positive"),
        (3, 3, "overlap must satisfy"),
        (3, -1, "overlap must satisfy"),
    ],
)
def test_chunk_validation(size, overlap, error):
    context = pytest.raises(ValueError, match=error) if error else contextlib.nullcontext()
    with context:
        chunk_text("abcdef", size=size, overlap=overlap)


# Structured cases: a dataclass per case, with readable ids
@dataclass(frozen=True)
class Case:
    name: str
    text: str
    size: int
    expected: list[str]


CASES = [
    Case("exact-fit", "abcd", 2, ["ab", "cd"]),
    Case("with-remainder", "abcde", 2, ["ab", "cd", "e"]),
    Case("single-chunk", "abc", 10, ["abc"]),
]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.name)
def test_chunk_cases(case):
    assert chunk_text(case.text, case.size) == case.expected
```

See the generated ids with `--collect-only -q`:

```text
$ pytest --collect-only -q tests/test_s06_param.py
tests/test_s06_param.py::test_word_count[a b a-expected0]
tests/test_s06_param.py::test_word_count[-expected1]
tests/test_s06_param.py::test_word_count[Hello hello-expected2]
tests/test_s06_param.py::test_mean_cases[ints]
tests/test_s06_param.py::test_mean_cases[floats]
tests/test_s06_param.py::test_mean_cases[empty-list]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[1-abcdef]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[1-abcdefg]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[2-abcdef]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[2-abcdefg]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[3-abcdef]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[3-abcdefg]
tests/test_s06_param.py::test_chunk_validation[3-0-None]
tests/test_s06_param.py::test_chunk_validation[0-0-size must be positive]
tests/test_s06_param.py::test_chunk_validation[3-3-overlap must satisfy]
tests/test_s06_param.py::test_chunk_validation[3--1-overlap must satisfy]
tests/test_s06_param.py::test_chunk_cases[exact-fit]
tests/test_s06_param.py::test_chunk_cases[with-remainder]
tests/test_s06_param.py::test_chunk_cases[single-chunk]

19 tests collected in 0.01s
```

Notes:

- Argument names are given as one comma-separated string (`"text, expected"`) or a list. The test function must accept parameters with exactly those names.
- Without `ids`, pytest builds ids from the values (`a b a-expected0`). Strings and numbers read fine; objects become `case0`, `case1`. **Give cases readable ids** with `ids=[...]`, `ids=callable`, or `pytest.param(..., id="...")`. Good ids make failures self-explanatory and let you run one case with `-k`.
- `pytest.param(..., marks=...)` attaches `skip`, `xfail`, or custom marks to a single case.
- Stacked `parametrize` decorators produce the **cartesian product**.
- Replace conditional logic in the test body with a `context` argument (as above) or split the cases into two tests. A test with `if` branches is hard to trust.
- Parametrization happens at **collection time**. Do not compute parameters from things that only exist at run time (open connections, results of other tests).
- With `strict_parametrization_ids` (part of `strict = true`) duplicate ids are an error instead of being silently suffixed.

### Parametrizing through a fixture (`indirect`)

`indirect=True` sends the parameter value to a fixture of the same name, via `request.param`, so the fixture can build the real object:

```python
# file: tests/test_s06_indirect.py
import pytest


class Backend:
    def __init__(self, kind: str) -> None:
        self.kind = kind

    def complete(self, prompt: str) -> str:
        return f"{self.kind}:{prompt}"


@pytest.fixture
def backend(request) -> Backend:
    return Backend(request.param)


@pytest.mark.parametrize("backend", ["fast", "accurate"], indirect=True)
def test_backends_echo_their_kind(backend):
    assert backend.complete("hi") == f"{backend.kind}:hi"
```

### Generating parameters dynamically

For cases that depend on configuration, files, or options, implement `pytest_generate_tests`:

```python
# file: tests/test_s06_generate.py
from text_utils import chunk_text


def pytest_generate_tests(metafunc):
    if "size" in metafunc.fixturenames:
        metafunc.parametrize("size", [1, 2, 4], ids=lambda s: f"size{s}")


def test_no_chunk_exceeds_size(size):
    assert all(len(chunk) <= size for chunk in chunk_text("abcdefghij", size=size))
```

The same hook in a `conftest.py` applies to every test below it, which is how you run an entire suite against several backends or models.

### Parametrize vs subtests vs loops

- **`parametrize`**: known cases, one node id per case, selectable and individually reported. First choice.
- **`subtests`**: cases generated inside the test; reported separately but not selectable.
- **A `for` loop with plain asserts**: stops at the first failure and hides which case failed. Avoid it for independent cases.

---

## 7. Markers: skip, xfail, custom

Markers attach metadata to tests. pytest gives meaning to a few (`skip`, `skipif`, `xfail`, `parametrize`, `usefixtures`, `filterwarnings`); the rest are yours.

```python
# file: tests/test_s07_markers.py
import sys

import pytest


@pytest.mark.skip(reason="demonstrates an unconditional skip")
def test_always_skipped():
    raise AssertionError("never runs")


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX-only path handling")
def test_posix_separator():
    assert "/".join(["a", "b"]) == "a/b"


@pytest.mark.skipif(sys.version_info < (3, 13), reason="repo requires Python 3.13+")
def test_python_version():
    assert sys.version_info >= (3, 13)


@pytest.mark.xfail(reason="bug #123: split keeps an empty trailing field", strict=True)
def test_known_bug():
    assert "a ".split(" ") == ["a"]


@pytest.mark.xfail(raises=ZeroDivisionError, reason="documented limitation")
def test_xfail_only_for_one_exception_type():
    1 / 0


@pytest.mark.slow
def test_a_slow_path():
    assert sum(range(1000)) == 499500


@pytest.fixture
def temperature(request) -> float:
    """Reads the marker argument; 0.7 when the test has no @pytest.mark.temperature."""
    marker = request.node.get_closest_marker("temperature")
    return marker.args[0] if marker else 0.7


@pytest.mark.temperature(0.0)
def test_marker_argument_is_visible_to_fixtures(temperature):
    assert temperature == 0.0


def test_default_temperature(temperature):
    assert temperature == 0.7
```

```text
$ pytest -v tests/test_s07_markers.py
============================= test session starts ==============================
collecting ... collected 8 items

tests/test_s07_markers.py::test_always_skipped SKIPPED (demonstrates...) [ 12%]
tests/test_s07_markers.py::test_posix_separator PASSED                   [ 25%]
tests/test_s07_markers.py::test_python_version PASSED                    [ 37%]
tests/test_s07_markers.py::test_known_bug XFAIL (bug #123: split kee...) [ 50%]
tests/test_s07_markers.py::test_xfail_only_for_one_exception_type XFAIL  [ 62%]
tests/test_s07_markers.py::test_a_slow_path PASSED                       [ 75%]
tests/test_s07_markers.py::test_marker_argument_is_visible_to_fixtures PASSED [ 87%]
tests/test_s07_markers.py::test_default_temperature PASSED               [100%]

=========================== short test summary info ============================
SKIPPED [1] tests/test_s07_markers.py:6: demonstrates an unconditional skip
XFAIL tests/test_s07_markers.py::test_known_bug - bug #123: split keeps an empty trailing field
XFAIL tests/test_s07_markers.py::test_xfail_only_for_one_exception_type - documented limitation
=================== 5 passed, 1 skipped, 2 xfailed in 0.01s ====================
```

### skip, skipif, xfail

- `skip`: do not run. Use for tests that cannot run right now.
- `skipif(condition, reason=...)`: skip on a condition evaluated at import time (platform, version, missing package). **Always give a reason**; `-ra` prints it.
- `xfail`: the test is **expected to fail**. It runs, and a failure is reported as `xfailed` (not a failure). Use it to record a known bug without turning CI red.
- `xfail(strict=True)`: if the test unexpectedly **passes**, the run fails. Without `strict`, an unexpected pass is just `XPASS`. Strict mode is what keeps stale xfails from lingering after the bug is fixed.
- `xfail(raises=SomeError)`: only that exception counts as the expected failure; any other error is a real failure.
- `xfail(run=False)`: do not even run it (useful for crashes or hangs).

What an unexpected pass looks like under `strict=True`:

```python
# file: demos/test_xpass_strict.py
import pytest


@pytest.mark.xfail(reason="bug was fixed, nobody removed the marker", strict=True)
def test_fixed_bug():
    assert 1 + 1 == 2
```

```text
$ pytest --tb=short -q demos/test_xpass_strict.py
F                                                                        [100%]
=================================== FAILURES ===================================
________________________________ test_fixed_bug ________________________________
[XPASS(strict)] bug was fixed, nobody removed the marker
=========================== short test summary info ============================
FAILED demos/test_xpass_strict.py::test_fixed_bug - [XPASS(strict)] bug was f...
1 failed in 0.01s
```

### Custom markers

Register them (see `pytest.ini` in section 2) so typos are caught with `--strict-markers`. Then select by expression:

```text
$ pytest --collect-only -q -m "not slow" tests/test_s07_markers.py
tests/test_s07_markers.py::test_always_skipped
tests/test_s07_markers.py::test_posix_separator
tests/test_s07_markers.py::test_python_version
tests/test_s07_markers.py::test_known_bug
tests/test_s07_markers.py::test_xfail_only_for_one_exception_type
tests/test_s07_markers.py::test_marker_argument_is_visible_to_fixtures
tests/test_s07_markers.py::test_default_temperature

7/8 tests collected (1 deselected) in 0.01s
```

```bash
pytest -m slow                    # only slow tests
pytest -m "not slow"              # everything except slow
pytest -m "slow and not network"  # boolean expressions
pytest --markers                  # list registered markers
```

Apply a marker to a whole module or class:

```python
# pseudo-code: fragment, not run on its own
pytestmark = pytest.mark.slow                      # at module level: every test in the file

@pytest.mark.slow
class TestEmbeddingIndexBuild: ...                 # every method in the class

pytestmark = [pytest.mark.network, pytest.mark.slow]   # several markers
```

Markers can carry arguments (`@pytest.mark.temperature(0.0)`) that fixtures and hooks read through `request.node.get_closest_marker(...)`, as above. Sections 11 and 15 show markers driving `skip` logic from `conftest.py`.

### Choosing between skip and a marker

- A condition about the **environment** (OS, Python version, optional package): `skipif` or `pytest.importorskip`.
- A condition about the **run** (do you want the slow or paid tests now?): a **custom marker** plus `-m` or an option.
- A **known bug**: `xfail(strict=True)` with the ticket in `reason`.

---

## 8. Built-in fixtures

pytest ships fixtures for the situations that otherwise need ad-hoc hacks. List them with `pytest --fixtures`.

### `tmp_path` and `tmp_path_factory`: temporary files

```python
# file: tests/test_s08_tmp.py
import pytest


def test_write_and_read_a_temporary_file(tmp_path):
    notes = tmp_path / "notes.txt"                  # tmp_path is a pathlib.Path
    notes.write_text("hello", encoding="utf-8")
    assert notes.read_text(encoding="utf-8") == "hello"
    assert [p.name for p in tmp_path.iterdir()] == ["notes.txt"]


@pytest.fixture(scope="session")
def shared_data_dir(tmp_path_factory):
    """Wider-scope fixtures cannot use tmp_path; use tmp_path_factory instead."""
    directory = tmp_path_factory.mktemp("shared")
    (directory / "a.txt").write_text("a", encoding="utf-8")
    return directory


def test_shared_directory(shared_data_dir):
    assert (shared_data_dir / "a.txt").read_text(encoding="utf-8") == "a"
```

Each test gets its own empty directory, so tests can write files freely and in parallel. pytest keeps the directories of the last few runs (see `tmp_path_retention_count` and `tmp_path_retention_policy`) so you can inspect them after a failure. Use `tmp_path` rather than the older `tmpdir` (which returns a `py.path.local`).

### `monkeypatch`: temporary changes to the environment

```python
# file: tests/test_s08_monkeypatch.py
import os
import time
from pathlib import Path

import pytest


def test_setenv_and_delenv(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_MODEL", "tiny")
    assert os.environ["ANTHROPIC_MODEL"] == "tiny"
    monkeypatch.delenv("ANTHROPIC_MODEL")
    assert "ANTHROPIC_MODEL" not in os.environ


def test_delenv_of_a_missing_variable_needs_raising_false(monkeypatch):
    monkeypatch.delenv("DEFINITELY_NOT_SET_12345", raising=False)    # no KeyError


def test_setattr_replaces_a_function(monkeypatch):
    monkeypatch.setattr(time, "time", lambda: 1_700_000_000.0)
    assert time.time() == 1_700_000_000.0


def test_setitem_on_a_dict(monkeypatch):
    config = {"retries": 3}
    monkeypatch.setitem(config, "retries", 0)
    assert config["retries"] == 0


def test_chdir(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert Path.cwd().resolve() == tmp_path.resolve()


def test_everything_is_undone_after_each_test():
    assert time.time() > 1_700_000_001.0                     # the real clock is back


def test_monkeypatch_context_for_wider_scopes():
    # Inside session/module fixtures the function-scoped `monkeypatch` is unavailable.
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("TEMPORARY_FLAG", "1")
        assert os.environ["TEMPORARY_FLAG"] == "1"
    assert "TEMPORARY_FLAG" not in os.environ
```

`monkeypatch` records every change and **undoes all of them at teardown**, even after a failure. That is the difference from assigning to `os.environ` or a module attribute directly, which leaks into later tests. Other methods: `setattr` with a string target (`monkeypatch.setattr("module.attr", value)`), `delattr`, `delitem`, `syspath_prepend`, `setattr(..., raising=False)`.

`test_everything_is_undone_after_each_test` relies on the real clock being later than late 2023, which it will always be.

### `capsys`, `capfd`: captured output

```python
# file: tests/test_s08_capture.py
import logging
import sys
import warnings

log = logging.getLogger("llm_toolkit.retry")


def greet() -> None:
    print("hello")
    print("oops", file=sys.stderr)


def test_capsys_reads_stdout_and_stderr(capsys):
    greet()
    captured = capsys.readouterr()
    assert captured.out == "hello\n"
    assert captured.err == "oops\n"


def retrying() -> None:
    log.warning("retrying after %s", "timeout")


def test_caplog_captures_log_records(caplog):
    with caplog.at_level(logging.INFO, logger="llm_toolkit.retry"):
        retrying()
    assert "retrying after timeout" in caplog.text
    assert [r.levelname for r in caplog.records] == ["WARNING"]
    assert caplog.records[0].getMessage() == "retrying after timeout"


def test_recwarn_collects_warnings(recwarn):
    warnings.warn("careful", UserWarning)
    assert len(recwarn) == 1
    assert recwarn.pop(UserWarning).message.args[0] == "careful"
```

- pytest captures stdout and stderr of every test and shows them only when the test fails. `-s` disables capturing; `capsys` lets a test **assert** on printed output.
- `capfd` captures at the file-descriptor level, so it also sees output from subprocesses and C extensions.
- `caplog` captures the `logging` records. Use `caplog.at_level(level, logger=...)` to set levels for one block, and assert on `caplog.records` (structured) rather than `caplog.text` (formatted).
- `recwarn` records every warning raised in the test.

### `request`, `pytestconfig`, and `cache`

```python
# file: tests/test_s08_config.py
def test_pytestconfig_exposes_settings(pytestconfig):
    assert pytestconfig.getini("testpaths") == ["tests"]
    assert pytestconfig.rootpath.name != ""


def test_cache_persists_values_between_runs(cache):
    cache.set("example/value", 42)
    assert cache.get("example/value", None) == 42
```

- `pytestconfig`: the config object (`getoption`, `getini`, `rootpath`).
- `cache`: a small key-value store that survives between runs (it is what powers `--lf` and `--ff`). Keys should contain a `/` namespace.

### Other built-ins worth knowing

- `doctest_namespace`: extra names for doctests (`--doctest-modules`).
- `capsysbinary` and `capfdbinary`: byte-level capture.
- `pytester`: runs pytest inside a test, for authors of plugins (enable with `-p pytester`).
- `record_property`, `record_xml_attribute`: add data to JUnit XML reports.
- `subtests`: described in section 3.

---

## 9. Test doubles and mocking

### Vocabulary

- **Dummy**: a placeholder that is passed around and never used.
- **Stub**: returns canned answers.
- **Fake**: a working but simplified implementation (an in-memory database, a scripted LLM client). Usually the best choice.
- **Spy**: records how it was called so the test can assert on that.
- **Mock**: a spy plus expectations; verifies interactions.

### Design for injection first

The easiest code to test takes its collaborators as parameters. `retry` accepts the `sleep` function instead of hard-coding `time.sleep`, so tests run instantly and can see the delays:

```python
# file: src/retry.py
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry(
    fn: Callable[[], T],
    attempts: int = 3,
    base_delay: float = 0.5,
    sleep: Callable[[float], None] = time.sleep,
    retry_on: tuple[type[Exception], ...] = (ConnectionError, TimeoutError),
) -> T:
    """Call fn until it succeeds, sleeping base_delay * 2**i between failures."""
    for i in range(attempts):
        try:
            return fn()
        except retry_on:
            if i == attempts - 1:
                raise
            sleep(base_delay * 2**i)
    raise RuntimeError("unreachable")
```

```python
# file: tests/test_s09_doubles.py
import pytest
from retry import retry


class Flaky:
    """A stub with behaviour: fails `failures` times, then succeeds."""

    def __init__(self, failures: int) -> None:
        self.failures = failures
        self.calls = 0

    def __call__(self) -> str:
        self.calls += 1
        if self.calls <= self.failures:
            raise ConnectionError("boom")
        return "ok"


def test_retry_succeeds_after_two_failures():
    sleeps: list[float] = []                       # the list's append is a perfect fake sleep
    flaky = Flaky(failures=2)
    assert retry(flaky, attempts=3, base_delay=0.5, sleep=sleeps.append) == "ok"
    assert flaky.calls == 3
    assert sleeps == [0.5, 1.0]                    # exponential backoff, observed without waiting


def test_retry_gives_up_and_reraises():
    flaky = Flaky(failures=5)
    with pytest.raises(ConnectionError):
        retry(flaky, attempts=3, sleep=lambda seconds: None)
    assert flaky.calls == 3


def test_retry_does_not_swallow_unexpected_errors():
    def boom():
        raise KeyError("not retryable")

    with pytest.raises(KeyError):
        retry(boom, sleep=lambda seconds: None)
```

When you can pass the dependency in, you do not need a mocking library at all.

### `unittest.mock`

`Mock` and `MagicMock` accept any attribute access and call, and record everything:

```python
# file: tests/test_s09_mock.py
from unittest.mock import Mock, call, create_autospec

import pytest


class RealClient:
    def complete(self, prompt: str) -> str:
        raise NotImplementedError


def test_return_value_and_call_assertions():
    client = Mock()
    client.complete.return_value = "pong"
    assert client.complete("ping") == "pong"
    client.complete.assert_called_once_with("ping")


def test_side_effect_as_a_sequence():
    client = Mock()
    client.complete.side_effect = [ConnectionError("down"), "pong"]
    with pytest.raises(ConnectionError):
        client.complete("a")
    assert client.complete("b") == "pong"
    assert client.complete.call_count == 2
    assert client.complete.call_args_list == [call("a"), call("b")]


def test_side_effect_as_a_function():
    client = Mock()
    client.complete.side_effect = lambda prompt: prompt.upper()
    assert client.complete("hi") == "HI"


def test_a_bare_mock_hides_typos_but_spec_catches_them():
    loose = Mock()
    loose.compelte("x")                            # typo: silently accepted, returns another Mock
    strict = Mock(spec=RealClient)
    with pytest.raises(AttributeError):
        strict.compelte("x")


def test_autospec_checks_signatures_too():
    fake = create_autospec(RealClient, instance=True)
    fake.complete.return_value = "x"
    assert fake.complete("hello") == "x"
    with pytest.raises(TypeError):
        fake.complete()                            # missing the required `prompt` argument
```

Useful pieces:

- `return_value`, and `side_effect` (an exception, an iterable of results/exceptions, or a function).
- `assert_called_once_with`, `assert_called_with`, `assert_any_call`, `assert_not_called`, `call_count`, `call_args`, `call_args_list`, `mock_calls`.
- **`spec`, `spec_set`, `create_autospec`**: constrain the mock to the real object's attributes and signature. A bare `Mock` will happily accept a misspelled method and any argument list, so tests keep passing while the real code breaks. Use autospec by default.
- `Mock(wraps=real)` makes a **spy**: it calls through to the real object while recording calls.
- `MagicMock` also supports dunder methods (`__len__`, `__iter__`, context manager protocol).

### Patch where the name is looked up

`patch("a.b")` replaces the attribute `b` on module `a`. A module that did `from a import b` holds its **own reference** to the original, so patching `a.b` does not affect it. Patch the name in the module that **uses** it:

```python
# file: src/settings_loader.py
from os import getenv


def model() -> str:
    return getenv("ANTHROPIC_MODEL", "default")
```

```python
# file: tests/test_s09_patch.py
import os
from unittest.mock import patch

import settings_loader


def test_patch_the_name_where_it_is_used():
    with patch("settings_loader.getenv", return_value="tiny") as fake_getenv:
        assert settings_loader.model() == "tiny"
    fake_getenv.assert_called_once_with("ANTHROPIC_MODEL", "default")


def test_patching_the_original_module_has_no_effect(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)
    with patch("os.getenv", return_value="tiny"):
        # settings_loader bound `getenv` at import time, before this patch
        assert settings_loader.model() == "default"


def test_patch_dict_for_environment_like_mappings():
    with patch.dict(os.environ, {"ANTHROPIC_MODEL": "tiny"}):
        assert settings_loader.model() == "tiny"
    assert os.environ.get("ANTHROPIC_MODEL") != "tiny"
```

Forms of patching:

- `with patch("pkg.mod.name", ...) as m:` scoped to a block.
- `@patch("pkg.mod.name")` as a decorator: the mock is passed as an **extra positional argument**, before fixtures, and when stacked the bottom decorator supplies the first argument. This ordering catches people out.
- `patch.object(obj, "attr", ...)` and `patch.dict(mapping, values)`.
- `monkeypatch.setattr(...)` is the pytest-native equivalent. It does not create a `Mock`, so it fits when you only need to swap in a plain function or value.

### Time, randomness, and other hidden inputs

Make hidden inputs explicit parameters, or patch **the one seam** your code uses:

```python
# file: src/greeter.py
from datetime import datetime, timezone


def now() -> datetime:
    return datetime.now(timezone.utc)


def greeting(name: str) -> str:
    part = "morning" if now().hour < 12 else "afternoon"
    return f"Good {part}, {name}"
```

```python
# file: tests/test_s09_clock.py
from datetime import datetime, timezone

import greeter
import pytest


@pytest.mark.parametrize(
    "hour, expected",
    [(9, "Good morning, Ada"), (15, "Good afternoon, Ada")],
)
def test_greeting_depends_on_the_hour(monkeypatch, hour, expected):
    monkeypatch.setattr(greeter, "now", lambda: datetime(2026, 1, 1, hour, tzinfo=timezone.utc))
    assert greeter.greeting("Ada") == expected
```

For randomness, use a seeded generator (the `rng` fixture) or pass the generator in. For time-heavy code, libraries such as `freezegun` and `time-machine` freeze the clock globally (**not run here**).

### How much to mock

- **Mock at the boundary of your system** (network, clock, filesystem when needed, the LLM), not inside it. Asserting that internal function A called internal function B ties the test to the implementation and breaks on every refactor.
- **Do not mock what you do not own.** Wrap a third-party SDK in a thin adapter you control (a `ChatClient` protocol), fake the adapter in unit tests, and verify the adapter against the real service in a small number of opt-in contract tests.
- **Prefer fakes to mocks** for anything with behaviour. An in-memory fake store with `add` and `search` is more realistic than a `Mock` with a dozen `return_value`s.
- If a test needs many mocks to set up, the code under test probably does too much.

With the **`pytest-mock`** plugin (**not run here**) the same tools come as a fixture that undoes patches automatically:

```python
# pseudo-code: fragment, not run on its own
def test_with_pytest_mock(mocker):                     # not run here: needs pytest-mock
    fake = mocker.patch("settings_loader.getenv", return_value="tiny")
    assert settings_loader.model() == "tiny"
    fake.assert_called_once()
```

---

## 10. Testing async code

Async code needs an event loop around each test. pytest does not provide one itself; a plugin does. This repo's environment has **anyio** installed, and anyio ships a pytest plugin, so the examples below were run for real. `pytest-asyncio` is the other common choice (**not run here**, shown at the end).

```python
# file: src/async_utils.py
import asyncio
from collections.abc import Awaitable, Callable


async def gather_limited(
    fn: Callable[[str], Awaitable[str]], items: list[str], limit: int = 2
) -> list[str]:
    """Run fn over items concurrently, never more than `limit` at once; keep input order."""
    semaphore = asyncio.Semaphore(limit)

    async def one(item: str) -> str:
        async with semaphore:
            return await fn(item)

    return list(await asyncio.gather(*(one(item) for item in items)))
```

```python
# file: tests/test_s10_async.py
import asyncio
from unittest.mock import AsyncMock

import pytest
from async_utils import gather_limited

pytestmark = pytest.mark.anyio                 # every async test in this module runs in an event loop


@pytest.fixture
def anyio_backend():
    return "asyncio"                            # run on asyncio only (anyio can also drive trio)


async def test_results_keep_input_order():
    async def upper(text: str) -> str:
        await asyncio.sleep(0)
        return text.upper()

    assert await gather_limited(upper, ["a", "b", "c"]) == ["A", "B", "C"]


async def test_concurrency_limit_is_respected():
    running = peak = 0

    async def work(text: str) -> str:
        nonlocal running, peak
        running += 1
        peak = max(peak, running)
        await asyncio.sleep(0.01)
        running -= 1
        return text

    await gather_limited(work, list("abcdef"), limit=2)
    assert peak == 2


async def test_async_mock_records_awaits():
    fn = AsyncMock(return_value="x")
    assert await gather_limited(fn, ["a", "b"]) == ["x", "x"]
    assert fn.await_count == 2
    fn.assert_any_await("a")


@pytest.fixture
async def tokens() -> list[str]:                # async fixtures work under the same marker
    await asyncio.sleep(0)
    return ["Hel", "lo"]


async def test_async_fixture(tokens):
    assert "".join(tokens) == "Hello"


async def stream_tokens():
    for token in ("a", "b", "c"):
        yield token


async def test_consume_an_async_generator():
    assert [token async for token in stream_tokens()] == ["a", "b", "c"]


async def test_a_hung_call_fails_instead_of_hanging_the_suite():
    async with asyncio.timeout(1):              # Python 3.11+
        await asyncio.sleep(0)
```

```text
$ pytest -v tests/test_s10_async.py
============================= test session starts ==============================
collecting ... collected 6 items

tests/test_s10_async.py::test_results_keep_input_order PASSED            [ 16%]
tests/test_s10_async.py::test_concurrency_limit_is_respected PASSED      [ 33%]
tests/test_s10_async.py::test_async_mock_records_awaits PASSED           [ 50%]
tests/test_s10_async.py::test_async_fixture PASSED                       [ 66%]
tests/test_s10_async.py::test_consume_an_async_generator PASSED          [ 83%]
tests/test_s10_async.py::test_a_hung_call_fails_instead_of_hanging_the_suite PASSED [100%]

============================== 6 passed in 0.01s ===============================
```

Notes:

- `pytest.mark.anyio` (here applied to the whole module with `pytestmark`) tells the plugin to run the coroutine test in an event loop. Without a marker or a configured mode an `async def` test **fails** with `async def functions are not natively supported` (pytest never awaits it itself).
- Test ids carry the backend name (`[asyncio]`). Defining `anyio_backend` yourself pins the backend; the plugin's own default also uses asyncio.
- Setting `anyio_mode = "auto"` in the config marks every async test automatically, so the explicit marker becomes unnecessary.
- **Wrap awaits that could hang in a timeout** (`asyncio.timeout`, `anyio.fail_after`). A deadlocked async test otherwise stalls the whole run.
- `AsyncMock` is the async counterpart of `Mock`: awaiting it returns `return_value`, and it has `assert_awaited`, `assert_any_await`, `await_count`.
- Keep the event-loop plumbing in fixtures and keep tests themselves short. For code with real network or sleeps, pass in a fake client and a fake `sleep`, exactly as in section 9.

With `pytest-asyncio` (**not run here**):

```ini
# pytest.ini (not run here: needs pytest-asyncio)
[pytest]
asyncio_mode = auto
```

```python
# pseudo-code, not run here: needs pytest-asyncio
async def test_something():
    assert await fetch() == "ok"
```

If both plugins are installed, mark tests explicitly and read each plugin's documentation on mode and loop scope so they do not both try to run the same test.

---

## 11. Testing AI and LLM code

The strategy in one sentence: **deterministic code gets ordinary unit tests; the model sits behind an interface you can fake; real model calls are rare, opt-in, and judged by properties and metrics rather than exact strings.**

### 11.1 Put the model behind a small interface

```python
# file: src/llm_client.py
import json
from typing import Protocol, TypeVar

import httpx
from pydantic import BaseModel, ValidationError


class ChatClient(Protocol):
    def complete(self, prompt: str) -> str: ...


M = TypeVar("M", bound=BaseModel)


def extract_json(text: str) -> str:
    """Pull the outermost JSON object out of a reply that may include prose."""
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1] if start != -1 and end > start else text


def get_structured(client: ChatClient, prompt: str, model: type[M], retries: int = 2) -> M:
    """Ask for JSON, validate it, and feed validation errors back for another attempt."""
    message = prompt
    for _ in range(retries + 1):
        raw = client.complete(message)
        try:
            return model.model_validate_json(extract_json(raw))
        except ValidationError as err:
            message = (
                f"{prompt}\n\nYour previous reply was invalid: {raw}\n"
                f"Validation errors: {json.dumps(err.errors(include_url=False, include_input=False), default=str)}\n"
                "Return corrected JSON only."
            )
    raise RuntimeError("model never produced valid output")


class RateLimited(Exception):
    def __init__(self, retry_after: float) -> None:
        super().__init__(f"rate limited, retry after {retry_after}s")
        self.retry_after = retry_after


class HttpLLM:
    """A tiny client for a hypothetical POST /v1/complete endpoint."""

    def __init__(self, base_url: str, api_key: str, client: httpx.Client | None = None) -> None:
        self._client = client or httpx.Client(timeout=30.0)
        self._url = f"{base_url.rstrip('/')}/v1/complete"
        self._headers = {"authorization": f"Bearer {api_key}"}

    def complete(self, prompt: str) -> str:
        response = self._client.post(self._url, json={"prompt": prompt}, headers=self._headers)
        if response.status_code == 429:
            raise RateLimited(float(response.headers.get("retry-after", "1")))
        response.raise_for_status()
        return response.json()["text"]
```

Anything that needs a model takes a `ChatClient` (or just a function). Unit tests pass a **scripted fake**. This code is the same `get_structured` loop described in `pydantic.md`.

### 11.2 A scripted fake client

```python
# file: tests/test_s11_fake_client.py
from typing import Literal

import pytest
from llm_client import get_structured
from pydantic import BaseModel, Field


class Triage(BaseModel):
    category: Literal["bug", "feature", "question"]
    priority: Literal["low", "medium", "high"]
    confidence: float = Field(ge=0, le=1)


class ScriptedClient:
    """A fake ChatClient: replies are scripted, and every prompt is recorded."""

    def __init__(self, *replies: str) -> None:
        self.replies = list(replies)
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.replies.pop(0)


GOOD = '{"category": "bug", "priority": "high", "confidence": 0.9}'


def test_valid_reply_is_parsed_on_the_first_try():
    client = ScriptedClient(GOOD)
    result = get_structured(client, "Triage this", Triage)
    assert result == Triage(category="bug", priority="high", confidence=0.9)
    assert len(client.prompts) == 1


def test_json_wrapped_in_prose_is_extracted():
    client = ScriptedClient(f"Sure! Here you go: {GOOD} Hope that helps.")
    assert get_structured(client, "Triage this", Triage).category == "bug"


def test_invalid_reply_is_retried_with_the_errors_in_the_prompt():
    client = ScriptedClient('{"category": "bug", "priority": "urgent", "confidence": 2}', GOOD)
    result = get_structured(client, "Triage this", Triage)
    assert result.priority == "high"
    assert len(client.prompts) == 2
    assert "previous reply was invalid" in client.prompts[1]
    assert "priority" in client.prompts[1]                 # the validation error names the bad field


def test_gives_up_after_the_retry_budget():
    client = ScriptedClient("not json", "still not json", "nope")
    with pytest.raises(RuntimeError, match="never produced valid output"):
        get_structured(client, "Triage this", Triage, retries=2)
    assert len(client.prompts) == 3                        # 1 attempt + 2 retries
```

These tests run in milliseconds, need no network, cost nothing, and cover the code that actually breaks in production: parsing, validation, and retry logic. The fake **records the prompts**, so you can assert on what your code sent, not only on what it returned.

### 11.3 Testing an HTTP client without a network

`httpx.MockTransport` lets a test supply the "server" as a Python function. Your real client code, including headers, serialization, status handling, and retries, runs unchanged.

```python
# file: tests/test_s11_http.py
import json

import httpx
import pytest
from llm_client import HttpLLM, RateLimited
from retry import retry


def make_llm(handler) -> HttpLLM:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return HttpLLM("http://llm.test", api_key="test-key", client=client)


def test_success_sends_the_prompt_and_the_auth_header():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers["authorization"]
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"text": "pong"})

    assert make_llm(handler).complete("ping") == "pong"
    assert seen == {"auth": "Bearer test-key", "body": {"prompt": "ping"}}


def test_429_becomes_rate_limited_with_the_retry_after_value():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, headers={"retry-after": "7"})

    with pytest.raises(RateLimited) as excinfo:
        make_llm(handler).complete("ping")
    assert excinfo.value.retry_after == 7.0


def test_server_errors_raise_http_status_error():
    llm = make_llm(lambda request: httpx.Response(500, text="oops"))
    with pytest.raises(httpx.HTTPStatusError):
        llm.complete("ping")


def test_rate_limit_then_success_with_retry_and_a_fake_sleep():
    responses = iter([httpx.Response(429, headers={"retry-after": "1"}), httpx.Response(200, json={"text": "ok"})])
    llm = make_llm(lambda request: next(responses))
    sleeps: list[float] = []
    result = retry(lambda: llm.complete("ping"), retry_on=(RateLimited,), sleep=sleeps.append)
    assert result == "ok"
    assert sleeps == [0.5]
```

The same technique works with the official SDKs, because they accept a custom HTTP client. The SDK in this repo's lock file is built on `httpx2` (older SDK versions use `httpx`); pass the client class your SDK version expects, or the SDK raises a `TypeError` that names the right one:

```python
# file: tests/test_s11_anthropic_sdk.py
import json

import pytest

httpx2 = pytest.importorskip("httpx2")           # the SDK in this repo uses httpx2
anthropic = pytest.importorskip("anthropic")


def test_sdk_call_against_a_fake_server():
    seen = {}

    def handler(request):
        seen["path"] = request.url.path
        seen["body"] = json.loads(request.content)
        return httpx2.Response(
            200,
            json={
                "id": "msg_1",
                "type": "message",
                "role": "assistant",
                "model": seen["body"]["model"],
                "content": [{"type": "text", "text": "pong"}],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 3, "output_tokens": 1},
            },
        )

    client = anthropic.Anthropic(
        api_key="test-key",
        base_url="http://mock.test",
        http_client=httpx2.Client(transport=httpx2.MockTransport(handler)),
        max_retries=0,
    )
    message = client.messages.create(
        model="any-model",
        max_tokens=16,
        system="Be terse.",
        messages=[{"role": "user", "content": "ping"}],
    )

    assert message.content[0].text == "pong"
    assert seen["path"] == "/v1/messages"
    assert seen["body"]["max_tokens"] == 16                 # required by the API
    assert seen["body"]["system"] == "Be terse."            # system prompt is a top-level field
    assert seen["body"]["messages"] == [{"role": "user", "content": "ping"}]
```

This verifies what your code actually puts on the wire (`max_tokens` present, `system` outside `messages`) without a key or a network.

### 11.4 Testing validation of model output

Treat model output as untrusted input: test that good payloads parse and that each kind of bad payload is rejected **with the right error location**. This is the repo's own `ticket.py` and `message.py`:

```python
# file: tests/test_s11_repo_models.py
import json
from dataclasses import FrozenInstanceError

import pytest
from message import Conversation, Message
from pydantic import ValidationError
from ticket import Ticket


def test_ticket_coerces_and_defaults():
    ticket = Ticket.model_validate({"id": "7", "title": "  Login bug ", "priority": "high"})
    assert ticket.id == 7                              # "7" was coerced to an int
    assert ticket.title == "Login bug"                 # the validator stripped whitespace
    assert ticket.tags == []


@pytest.mark.parametrize(
    "payload, field, error_type",
    [
        pytest.param({"id": "abc", "title": "x", "priority": "low"}, "id", "int_parsing", id="wrong-type"),
        pytest.param({"id": 1, "priority": "low"}, "title", "missing", id="missing-field"),
        pytest.param({"id": 1, "title": "x", "priority": "urgent"}, "priority", "literal_error", id="bad-priority"),
        pytest.param({"id": 1, "title": "   ", "priority": "low"}, "title", "value_error", id="blank-title"),
    ],
)
def test_ticket_rejects_bad_payloads_at_the_right_field(payload, field, error_type):
    with pytest.raises(ValidationError) as excinfo:
        Ticket.model_validate(payload)
    first_error = excinfo.value.errors()[0]
    assert first_error["loc"] == (field,)
    assert first_error["type"] == error_type


def test_ticket_json_round_trip():
    original = Ticket(id=1, title="Bug", priority="low", tags=["ui"])
    assert Ticket.model_validate_json(original.model_dump_json()) == original


def test_ticket_json_schema_documents_every_field():
    schema = Ticket.model_json_schema()
    assert set(schema["required"]) == {"id", "title", "priority"}
    assert all("description" in prop for prop in schema["properties"].values())
    assert schema["properties"]["priority"]["enum"] == ["low", "medium", "high"]


def test_message_is_immutable():
    message = Message("user", "hi")
    with pytest.raises(FrozenInstanceError):
        message.content = "changed"


def test_conversation_converts_to_the_chat_api_shape():
    convo = Conversation()
    convo.add("user", "hi")
    convo.add("assistant", "hello")
    assert convo.to_dicts() == [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
    ]
    assert json.dumps(convo.to_dicts())                # serialisable as-is


def test_conversations_do_not_share_their_message_list():
    first, second = Conversation(), Conversation()
    first.add("user", "hi")
    assert second.messages == []                       # default_factory gave each its own list
```

The parametrized test reads like a specification of the failure modes, and each case has an id such as `[missing-field]`.

### 11.5 Numeric and vector code

```python
# file: src/vector_utils.py
import numpy as np


def l2_normalize(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    z = x - x.max(axis=axis, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def cosine_top_k(query: np.ndarray, docs: np.ndarray, k: int = 3) -> tuple[np.ndarray, np.ndarray]:
    scores = l2_normalize(docs) @ l2_normalize(query)
    ids = np.argsort(-scores)[:k]
    return ids, scores[ids]
```

```python
# file: tests/test_s11_numpy.py
import numpy as np
import pytest
from vector_utils import cosine_top_k, l2_normalize, softmax


def test_softmax_is_stable_for_huge_logits():
    probs = softmax(np.array([[1000.0, 1001.0, 1002.0]]))
    assert np.isfinite(probs).all()
    np.testing.assert_allclose(probs.sum(axis=-1), 1.0)
    np.testing.assert_allclose(probs[0], [0.09003057, 0.24472847, 0.66524096], rtol=1e-6)


def test_normalized_rows_have_unit_length(rng):
    unit = l2_normalize(rng.normal(size=(50, 16)))
    np.testing.assert_allclose(np.linalg.norm(unit, axis=1), 1.0)


def test_search_finds_the_query_itself_first(rng):
    docs = rng.normal(size=(100, 16)).astype(np.float32)        # the seeded `rng` fixture: same data every run
    ids, scores = cosine_top_k(docs[7], docs, k=3)
    assert ids[0] == 7
    assert scores[0] == pytest.approx(1.0, abs=1e-5)
    assert list(scores) == sorted(scores, reverse=True)
    assert scores.dtype == np.float32                            # no accidental upcast to float64


def test_pytest_approx_understands_arrays():
    assert np.array([0.1 + 0.2, 1.0]) == pytest.approx(np.array([0.3, 1.0]))


def test_shapes():
    ids, scores = cosine_top_k(np.ones(4), np.eye(4), k=2)
    assert ids.shape == scores.shape == (2,)
```

Use `np.testing.assert_allclose` (and `assert_array_equal`) for arrays: the failure message shows the mismatched positions and the largest differences. `pytest.approx` also accepts NumPy arrays. Seed every random generator (`rng` fixture in `tests/conftest.py`) so a failure can be reproduced exactly.

### 11.6 Opt-in live tests, golden files, and run options

`conftest.py` at the project root holds hooks that apply to the whole run: two command-line options, automatic skipping of `llm`-marked tests unless `--run-llm` is given, and a **golden-file** fixture.

```python
# file: conftest.py
import json
from pathlib import Path

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--run-llm", action="store_true", default=False, help="run tests that call a real LLM")
    parser.addoption(
        "--update-golden", action="store_true", default=False, help="rewrite golden files instead of comparing"
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if config.getoption("--run-llm"):
        return
    skip_llm = pytest.mark.skip(reason="needs --run-llm (calls a real model)")
    for item in items:
        if "llm" in item.keywords:
            item.add_marker(skip_llm)


@pytest.fixture
def golden(request: pytest.FixtureRequest):
    """Compare a JSON-serialisable value with tests/golden/<test name>.json."""
    path = request.path.parent / "golden" / f"{request.node.name}.json"
    update = request.config.getoption("--update-golden")

    def check(actual: object) -> None:
        text = json.dumps(actual, indent=2, sort_keys=True) + "\n"
        if update:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return
        assert path.exists(), f"missing golden file {path.name}: run pytest --update-golden and review the diff"
        assert text == path.read_text(encoding="utf-8")

    return check
```

```python
# file: tests/test_s11_golden.py
from text_utils import chunk_text, word_count


def test_chunking_matches_golden(golden):
    golden(
        {
            "chunks": chunk_text("the quick brown fox jumps", size=8, overlap=2),
            "counts": word_count("a b a"),
        }
    )
```

Workflow: run `pytest --update-golden` once to record the expected output, **review the diff in version control**, commit it, and from then on a change in behaviour fails the test with a text diff. Golden files suit prompts, rendered templates, serialised structures, and any output that is large but should be stable. The `syrupy` plugin packages the same idea as snapshot assertions (**not run here**).

Live tests carry the `llm` marker and are skipped by default. The `llm` marker also tells the autouse fixture from section 5 to leave real credentials in place:

```python
# file: tests/test_s11_live.py
import os

import pytest


@pytest.mark.llm
def test_live_model_follows_the_output_format():
    # Not run here: needs `pytest --run-llm` plus real credentials in the environment.
    anthropic = pytest.importorskip("anthropic")
    client = anthropic.Anthropic()               # reads ANTHROPIC_API_KEY and ANTHROPIC_BASE_URL
    reply = client.messages.create(
        model=os.environ["ANTHROPIC_MODEL"],
        max_tokens=32,
        temperature=0,
        messages=[{"role": "user", "content": "Reply with only the digit 4: what is 2 + 2?"}],
    )
    assert "4" in reply.content[0].text
```

```text
$ pytest -rs -q tests/test_s11_live.py
s                                                                        [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/test_s11_live.py:6: needs --run-llm (calls a real model)
1 skipped in 0.01s
```

### 11.7 One contract, two implementations

A fake that drifts from the real service is a liability. Run the **same tests** against both. The live variant is marked, so it only runs on demand:

```python
# file: tests/test_s11_contract.py
import pytest


class UpperFake:
    def complete(self, prompt: str) -> str:
        return prompt.upper()


class LiveClient:
    """Thin adapter over a real SDK; only constructed by the opt-in `live` variant."""

    def complete(self, prompt: str) -> str:
        import anthropic

        reply = anthropic.Anthropic().messages.create(
            model="your-model", max_tokens=64, messages=[{"role": "user", "content": prompt}]
        )
        return reply.content[0].text


@pytest.fixture(params=["fake", pytest.param("live", marks=pytest.mark.llm)])
def chat_client(request):
    return UpperFake() if request.param == "fake" else LiveClient()


def test_contract_reply_is_a_non_empty_string(chat_client):
    reply = chat_client.complete("hello")
    assert isinstance(reply, str)
    assert reply.strip()
```

### 11.8 Quality bars for non-deterministic behaviour

Real model output varies, so assert **properties and metrics**, not exact strings:

- Structure: it parses as JSON and validates against the Pydantic model.
- Content properties: contains the required keyword, stays under a length, refuses an unsafe request, cites a provided source.
- Aggregate quality: accuracy, recall@k, or a rubric score over a fixed labelled set must stay above a threshold.
- Use `temperature=0` and a pinned model version where the API supports it, but do not rely on exact equality even then.

The aggregate pattern, shown with a rule-based classifier so it is runnable offline; replace `classify` with a call to your model in an opt-in eval:

```python
# file: src/triage_rules.py
def classify(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ("crash", "error", "exception", "broken")):
        return "bug"
    if any(word in lowered for word in ("add", "support", "feature")):
        return "feature"
    return "question"
```

```python
# file: tests/test_s11_eval.py
import pytest
from triage_rules import classify

LABELLED = [
    ("app crashes on startup", "bug"),
    ("please add dark mode", "feature"),
    ("how do I reset my password?", "question"),
    ("login page throws an exception", "bug"),
    ("support CSV export", "feature"),
    ("what does the priority field mean?", "question"),
    ("search is broken after update", "bug"),
    ("feature request: batch upload", "feature"),
    ("is there an API?", "question"),
    ("error 500 when saving", "bug"),
]


def test_classifier_meets_the_quality_bar():
    wrong = [(text, expected, classify(text)) for text, expected in LABELLED if classify(text) != expected]
    accuracy = 1 - len(wrong) / len(LABELLED)
    assert accuracy >= 0.9, f"accuracy {accuracy:.0%}; wrong: {wrong}"


@pytest.mark.parametrize("label", ["bug", "feature", "question"])
def test_every_class_is_present_in_the_eval_set(label):
    assert any(expected == label for _, expected in LABELLED)
```

Put the failing examples **in the assertion message** so a regression tells you which inputs broke. Keep eval datasets small and curated for CI, and larger ones in scheduled jobs.

### 11.9 Prompts are code: test them

```python
# file: tests/test_s11_prompts.py
from string import Template

import pytest

PROMPT = Template("You are a $role.\nQuestion: $question\nAnswer in at most $limit words.")


def test_prompt_contains_every_part():
    text = PROMPT.substitute(role="tutor", question="What is a fixture?", limit=50)
    assert "You are a tutor." in text
    assert "What is a fixture?" in text
    assert text.endswith("at most 50 words.")


def test_missing_variables_fail_loudly():
    with pytest.raises(KeyError, match="limit"):
        PROMPT.substitute(role="tutor", question="?")      # `substitute` raises; `safe_substitute` would not


def test_rendered_prompt_stays_inside_the_budget():
    text = PROMPT.substitute(role="tutor", question="word " * 50, limit=50)
    approx_tokens = len(text) / 4                          # rough rule of thumb: 4 characters per token
    assert approx_tokens < 200
```

### 11.10 Checklist for AI test suites

- No test in the default run touches the network or a real key. (`pytest-socket`'s `--disable-socket` enforces it. The autouse credential fixture is a second line of defence.)
- Every random source is seeded; every clock and `sleep` is injectable.
- Parsing, validation, retry, chunking, ranking, and metrics are unit-tested exhaustively and quickly.
- The model client is an interface with a scripted fake, plus a small opt-in contract/live tier.
- Prompts and rendered templates have regression tests; large outputs use golden files.
- Quality is measured on a fixed labelled set with a threshold, and failures list their inputs.

---

## 12. Organising tests and imports

### Layouts

Tests in a separate directory (what the example project uses):

```text
project/
├── pyproject.toml          [tool.pytest]: testpaths, pythonpath
├── conftest.py             project-wide hooks and options
├── src/                    code under test
└── tests/
    ├── conftest.py         shared fixtures
    ├── test_text_utils.py
    └── api/
        ├── conftest.py     fixtures that only apply here
        └── test_client.py
```

Or tests next to the code (this repo's `m1-foundations/` style: scripts and their tests in one folder). Both work; pick one per project.

### `conftest.py` rules

- Auto-discovered; **never imported by tests directly**. Fixtures and hooks in it apply to the directory it lives in and everything below.
- Several can exist; they layer from the rootdir down to the test (section 5).
- Put fixtures that more than one module needs in the nearest common `conftest.py`. Keep one-module fixtures in that module.
- A `conftest.py` is a local plugin. To share fixtures between projects, package them as a real plugin or list them with `pytest_plugins = ["myproject.testing.fixtures"]` in the root `conftest.py`.

### Import modes and the duplicate-name problem

By default (`--import-mode=prepend`) pytest imports each test file by inserting the **first directory without an `__init__.py`** into `sys.path`. Two consequences:

- Test files with the **same basename** in different directories collide unless those directories are packages.
- Test files can `import` sibling helper modules by bare name, which is why `from message import Message` works in `m1-foundations/`.

```python
# file: demos/dup_a/test_dup.py
def test_a():
    assert True
```

```python
# file: demos/dup_b/test_dup.py
def test_b():
    assert True
```

```text
$ pytest -q --tb=line demos/dup_a demos/dup_b

==================================== ERRORS ====================================
___________________ ERROR collecting demos/dup_b/test_dup.py ___________________
import file mismatch:
imported module 'test_dup' has this __file__ attribute:
  <project>/demos/dup_a/test_dup.py
which is not the same as the test file we want to collect:
  <project>/demos/dup_b/test_dup.py
HINT: remove __pycache__ / .pyc files and/or use a unique basename for your test file modules
=========================== short test summary info ============================
ERROR demos/dup_b/test_dup.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.01s
```

Fixes, best first:

1. Give test files **unique names** (or put an `__init__.py` in each test directory so they become packages with distinct dotted names).
2. Use `--import-mode=importlib` (set it in `addopts`): modules are imported without touching `sys.path`, so duplicate basenames are fine. The trade-off is that tests can no longer import sibling helper modules by bare name; use `pythonpath` or a package instead.

### Making the code importable

- Preferred: install your project in editable mode (`uv pip install -e .` or `uv sync` with a build backend) and import it by package name.
- Simple projects and scripts: set `pythonpath` in the pytest config (`pythonpath = src`, or for this repo `pythonpath = ["m1-foundations"]`).
- Avoid editing `sys.path` inside tests or `conftest.py`.
- A common surprise: tests pass under `python -m pytest` and fail under `pytest` because the former adds the current directory to `sys.path`. `pythonpath` removes that dependency.

### Naming and structure

- Mirror the source layout (`src/text_utils.py` is tested in `tests/test_text_utils.py`).
- Name tests for behaviour: `test_chunk_text_rejects_overlap_not_smaller_than_size`, not `test_chunk_text_3`.
- Group by feature with classes only when a class buys something (shared fixtures, shared marker). Plain functions are fine.

---

## 13. Command line and debugging

### Selecting what runs

```bash
pytest                                   # everything under testpaths
pytest tests/test_s03_basics.py          # one file
pytest tests/test_s03_basics.py::test_mean              # one test by node id
pytest tests/test_s03_basics.py::TestChunkTextValidation # one class
pytest -k "chunk and not validation"     # by name expression (substring match, and/or/not)
pytest -m "not slow"                     # by marker expression
pytest --lf                              # only tests that failed last time
pytest --ff                              # failed first, then the rest
pytest --sw                              # stepwise: stop at the first failure, resume from it next time
pytest -x                                # stop after the first failure
pytest --maxfail=3                       # stop after 3 failures
```

`-k` matches substrings of the node id, including parametrize ids, so `-k "empty-list"` selects the `empty-list` case.

```text
$ pytest --collect-only -q -k "chunk and not validation" tests/test_s03_basics.py tests/test_s06_param.py
tests/test_s03_basics.py::test_chunk_text_without_overlap
tests/test_s03_basics.py::test_chunk_text_with_overlap
tests/test_s03_basics.py::test_chunk_text_of_empty_string_is_empty
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[1-abcdef]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[1-abcdefg]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[2-abcdef]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[2-abcdefg]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[3-abcdef]
tests/test_s06_param.py::test_chunks_reassemble_to_the_text[3-abcdefg]
tests/test_s06_param.py::test_chunk_cases[exact-fit]
tests/test_s06_param.py::test_chunk_cases[with-remainder]
tests/test_s06_param.py::test_chunk_cases[single-chunk]

12/26 tests collected (14 deselected) in 0.01s
```

### Controlling output

```bash
pytest -v                    # one line per test, with node id and result
pytest -q                    # quiet: dots and a summary
pytest -rA                   # a short summary line for every test; -ra for all except passes
pytest -rfEs                 # summary of failed, errors, skipped (the letters pick the categories)
pytest -s                    # do not capture stdout (see print output live)
pytest --tb=short            # shorter tracebacks (auto, long, short, line, native, no)
pytest -l                    # show local variables in tracebacks
pytest --durations=5         # the 5 slowest tests
pytest --no-header --no-summary
pytest --collect-only -q     # list test ids without running
```

```text
$ pytest -rs --tb=no -q tests/test_s04_imperative.py tests/test_s07_markers.py
s.x.s..xx...                                                             [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/test_s04_imperative.py:5: shows how to skip imperatively
SKIPPED [1] tests/test_s07_markers.py:6: demonstrates an unconditional skip
7 passed, 2 skipped, 3 xfailed in 0.01s
```

`-rs` lists why each test was skipped; `-rx` adds xfails, `-rA` everything.

### Exit codes

- `0`: all tests passed.
- `1`: some tests failed.
- `2`: interrupted by the user.
- `3`: internal error.
- `4`: command-line usage error.
- `5`: no tests were collected.

CI systems rely on these. Note that **exit code 5 is a failure** for most CI setups: a wrong path or marker expression that selects nothing breaks the build, which is usually what you want.

```text
$ pytest -q tests/test_s03_basics.py -k does_not_match_anything

7 deselected in 0.01s
(exit code: 5)
```

### Debugging a failure

```bash
pytest --pdb                  # open the debugger at the point of each failure
pytest --pdb -x               # ... and stop at the first one
pytest --trace                # break at the start of every selected test
pytest --pdb --capture=no     # only if you want print output live while debugging; the debugger itself suspends capture
pytest --lf -x --pdb -l       # the usual loop: rerun only what failed, look at locals, stop on the first
pytest -vv                    # full, untruncated diffs
pytest --full-trace           # tracebacks for the pytest internals as well
```

Insert `breakpoint()` in code or tests to drop into `pdb` at that line (pytest suspends output capture for the prompt, so `-s` is not required). Post-mortem (`--pdb`) is faster than sprinkling prints because the failing frame and its locals are still alive.

Quick wins when something is mysterious:

1. Re-run just that test (`pytest path::name -x -vv`).
2. Add `-l` for locals and `-s` for prints.
3. Run it alone to rule out cross-test interference; run the whole file to see if order matters.
4. `--setup-show` for fixture problems; `--collect-only` for collection problems.

### Overriding configuration from the command line

```bash
pytest -o addopts="" -o log_cli=true     # override an ini value for one run
pytest -c other.ini                      # use a different config file
pytest --rootdir=/path/to/project
pytest -W error::DeprecationWarning      # make one warning category an error
pytest -p no:cacheprovider               # disable a plugin (here: the cache)
PYTEST_ADDOPTS="-x -q" pytest            # options from the environment
```

---

## 14. Plugins and the ecosystem

Plugins are installed like any package and are active automatically (disable one with `-p no:name`). List what is active with `pytest --trace-config` or the header lines of a verbose run. Of the plugins below, only anyio's was available in this repo's environment; the rest are **not run here**.

- **`pytest-cov`**: coverage. `pytest --cov=src --cov-report=term-missing --cov-fail-under=80`. Configure with `[tool.coverage.*]` in `pyproject.toml`.
- **`pytest-xdist`**: parallel runs. `pytest -n auto` spreads tests over CPU cores. Requires isolated tests: no shared files, ports, or database rows. Session-scoped fixtures run once **per worker**; use `tmp_path_factory` and the `worker_id` fixture to avoid collisions.
- **`pytest-mock`**: the `mocker` fixture, wrapping `unittest.mock` with automatic undo (section 9).
- **`pytest-asyncio`** or **anyio**: async tests (section 10).
- **`pytest-socket`**: `--disable-socket` makes any accidental network call fail loudly. Excellent for LLM apps: `--allow-unix-socket` or `@pytest.mark.enable_socket` for the few tests that need it.
- **`pytest-httpx` / `respx`**: ergonomic mocking of `httpx` requests.
- **`pytest-recording` / `vcrpy`**: record real HTTP interactions once and replay them. Scrub API keys from the recorded files (`filter_headers`), and re-record on a schedule so cassettes do not rot.
- **`pytest-timeout`**: fail tests that exceed a time limit (`--timeout=30`), vital for anything networked.
- **`pytest-randomly`**: shuffles test order and reseeds `random` and NumPy each run, exposing hidden order dependence. Reproduce a run with `pytest -p randomly --randomly-seed=1234`.
- **`hypothesis`**: property-based testing: generate hundreds of inputs and check an invariant.
- **`syrupy`**: snapshot testing.
- **`pytest-benchmark`**: micro-benchmarks with statistics.
- **`pytest-env`** / **`pytest-dotenv`**: set environment variables for tests from config or a `.env` file. Prefer explicit fixtures so the dependency is visible.
- **`freezegun`** / **`time-machine`**: freeze or travel the clock.

A property-based test, as an example of what `hypothesis` adds (**not run here**):

```python
# pseudo-code, not run here: needs hypothesis
from hypothesis import given, strategies as st
from text_utils import chunk_text


@given(text=st.text(), size=st.integers(min_value=1, max_value=50))
def test_chunks_always_reassemble(text, size):
    chunks = chunk_text(text, size=size)
    assert "".join(chunks) == text
    assert all(0 < len(chunk) <= size for chunk in chunks)
```

Hypothesis generates awkward inputs (empty strings, unicode, huge values), and when it finds a failure it **shrinks** it to a minimal example. Section 16 shows a no-dependency version of the idea.

---

## 15. Hooks and customisation

pytest is built from **hooks**: functions with well-known names (`pytest_*`) that pytest calls at specific points. You implement them in `conftest.py` or in a plugin. The common ones:

- **Setup of the run**: `pytest_addoption(parser)` (add options), `pytest_configure(config)` (register markers, set state), `pytest_sessionstart`, `pytest_sessionfinish`, `pytest_unconfigure`.
- **Collection**: `pytest_collection_modifyitems(config, items)` (reorder, skip, add markers; section 11 uses it), `pytest_generate_tests(metafunc)` (dynamic parametrization; section 6), `pytest_ignore_collect`.
- **Running**: `pytest_runtest_setup`, `pytest_runtest_call`, `pytest_runtest_teardown`, `pytest_runtest_makereport(item, call)` (build the pass/fail report), `pytest_exception_interact`.
- **Reporting**: `pytest_report_header`, `pytest_terminal_summary(terminalreporter)`, `pytest_report_teststatus`, `pytest_assertrepr_compare(op, left, right)` (customise assertion explanations for your own types).

Header and option hooks only take effect in a `conftest.py` that pytest loads at startup (the rootdir or the directory you pass as an argument), not in one buried in a subdirectory.

### Registering markers programmatically

```python
# pseudo-code: fragment, not run on its own
def pytest_configure(config):
    config.addinivalue_line("markers", "gpu: needs a GPU")
```

### Reordering and skipping at collection time

```python
# pseudo-code: fragment, not run on its own
def pytest_collection_modifyitems(config, items):
    items.sort(key=lambda item: "slow" in item.keywords)       # stable: slow tests last
    if not has_gpu():                                          # hypothetical helper
        skip_gpu = pytest.mark.skip(reason="no GPU available")
        for item in items:
            if "gpu" in item.keywords:
                item.add_marker(skip_gpu)
```

### Reacting to a test's outcome

To act on a **failed** test (save artifacts, dump a prompt, print debugging info), store the report on the item in a hook wrapper and read it in a fixture:

```python
# file: demos/hooks/conftest.py
import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield                                        # let pytest build the report
    setattr(item, f"rep_{report.when}", report)           # rep_setup, rep_call, rep_teardown
    return report


@pytest.fixture(autouse=True)
def report_on_failure(request):
    yield
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        print(f"[artifacts] would save debug files for {request.node.name}")
```

```python
# file: demos/hooks/test_hooks.py
def test_passes():
    assert 1 + 1 == 2


def test_fails():
    assert 1 + 1 == 3
```

```text
$ pytest -s -q --tb=no demos/hooks
.F[artifacts] would save debug files for test_fails

=========================== short test summary info ============================
FAILED demos/hooks/test_hooks.py::test_fails - assert (1 + 1) == 3
1 failed, 1 passed in 0.01s
```

The fixture's teardown ran after the call phase, so the report was already stored. This is the standard way to attach screenshots, logs, or dumped prompts to failing tests.

### Hook ordering

Hook implementations can be ordered with `@pytest.hookimpl(tryfirst=True)` or `(trylast=True)`, and wrapped with `@pytest.hookimpl(wrapper=True)` (code before the `yield` runs first; code after runs last, and it can inspect or replace the result).

### Writing a plugin

A plugin is just a module with hooks and fixtures. Load it with `-p module_name`, with `pytest_plugins = [...]` in the root conftest, or, for distribution, register it under the `pytest11` entry point in `pyproject.toml`:

```toml
# not run here: shows the packaging entry point
[project.entry-points.pytest11]
llm_testing = "myproject.testing.plugin"
```

To test a plugin or a conftest hook itself, the `pytester` fixture runs pytest in a temporary directory and lets you assert on the result (`pytest -p pytester`).

---

## 16. Test design

### Structure: arrange, act, assert

```python
# file: tests/test_s16_design.py
import pytest
from message import Conversation
from text_utils import chunk_text


def test_adding_a_message_appends_it_to_the_end():
    # arrange
    convo = Conversation()
    convo.add("user", "first")

    # act
    convo.add("assistant", "second")

    # assert
    assert [m.content for m in convo.messages] == ["first", "second"]


def test_chunk_text_invariants_hold_for_many_random_inputs(rng):
    """A tiny property-based test with no extra dependency: seeded, so any failure replays."""
    alphabet = list("abcdefgh ")
    for _ in range(200):
        text = "".join(rng.choice(alphabet, size=int(rng.integers(0, 40))))
        size = int(rng.integers(1, 10))
        chunks = chunk_text(text, size=size)
        assert "".join(chunks) == text, f"lost text for {text!r} size={size}"
        assert all(0 < len(chunk) <= size for chunk in chunks)


class TestBehaviourNotImplementation:
    def test_brittle_version_asserts_how_it_works(self):
        # Avoid: breaks if chunk_text stops using a list comprehension or a step variable.
        assert chunk_text.__name__ == "chunk_text"

    @pytest.mark.parametrize("size", [1, 2, 5])
    def test_robust_version_asserts_what_it_promises(self, size):
        text = "the quick brown fox"
        assert "".join(chunk_text(text, size=size)) == text
```

### Principles

- **One behaviour per test**, named for that behaviour. A failing test name should tell you what broke.
- **Tests are documentation.** Someone should learn the contract by reading them. Keep logic (loops, branches, helpers that compute the expected value) out of tests; if the expected value is computed by the same algorithm as the code, the test proves nothing.
- **Test behaviour, not implementation.** Assert on outputs and observable effects. Tests that mirror the code structure fail on every refactor and give false confidence.
- **Independent and order-free.** Any test must pass alone, in any order, and in parallel. Share nothing mutable. Run with `pytest-randomly` occasionally to prove it.
- **Fast by default.** Unit tests in milliseconds. Slow and external tests get markers and run in a separate tier.
- **Deterministic.** Seed randomness; inject clocks and sleeps; never rely on dict/set iteration order of unordered data; avoid real time and real network.
- **Fail clearly.** Prefer one precise assertion with a good message over a pile of vague ones. Use `approx`, `assert_allclose`, and diff-friendly comparisons.
- **Cover edge cases deliberately:** empty input, single element, boundary values (`size == len(text)`), duplicates, unicode, very large input, invalid types, and each error path.
- **Write the failing test first when fixing a bug.** It proves you fixed the right thing, and it stays as a regression test.
- **Coverage is a smoke detector, not a goal.** 100% line coverage with weak assertions is worse than 80% with strong ones. Look at uncovered lines for untested behaviour; consider mutation testing (`mutmut`, `cosmic-ray`) to check that tests would notice a code change.

### Flaky tests

A flaky test passes and fails with no code change. Common causes and fixes:

- **Randomness** → seed it, or pass the generator in.
- **Time** → inject the clock; never `sleep` to wait for something, poll with a timeout or use an event.
- **Shared state** (module globals, files, environment variables, caches, a shared database) → isolate with fixtures (`monkeypatch`, `tmp_path`), reset in teardown.
- **Test order dependence** → find it with `pytest-randomly` or `--ff`, then remove the hidden dependency.
- **Concurrency and race conditions** → deterministic fakes; wait on conditions.
- **Network and external services** → fake them in unit tests; move real calls to a marked tier with retries only where justified.
- **Dict/set ordering and floating-point noise** → compare sorted values or use `approx`.

Do not "fix" flakiness with reruns (`pytest-rerunfailures`) except as a temporary quarantine with a ticket. A retry hides the bug.

### Naming and organisation cheat sheet

- File: `test_<module>.py`; function: `test_<unit>_<scenario>_<expected>`; class: `Test<Feature>`.
- Fixture: noun for what it provides (`conversation`, `make_ticket`), underscore prefix for side-effect-only fixtures (`_no_real_credentials`).
- Marker: describes the **tier** (`slow`, `network`, `llm`), not the module.

---

## 17. CI and coverage

### A typical pipeline

```bash
uv sync                                           # install pinned dependencies
uv run pytest -q -m "not slow and not network and not llm" \
    --junitxml=reports/junit.xml                  # PR tier: fast, hermetic, deterministic
uv run pytest -q --run-llm                        # nightly tier: real model calls with real credentials
```

- **Tiering by marker** keeps pull-request feedback fast and cheap while still running live checks regularly.
- Machine-readable output: `--junitxml=...` for most CI systems' test reports.
- Fail the build on unexpected passes and unregistered markers: `strict = true`.
- Pin the Python and dependency versions (`uv.lock`), and run on the oldest and newest Python you support.
- Cache the dependency download and `.pytest_cache`, not test results.
- Keep real credentials **only** in the CI secret store and only for the job that needs them. They must never be written to the repository, test output, or recorded cassettes.

Generic CI job shape (not tied to a specific CI product; **not run here**):

```yaml
# not run here: a sketch of a CI job
steps:
  - checkout
  - run: uv sync
  - run: uv run pytest -q -m "not slow and not network and not llm" --junitxml=reports/junit.xml
  - store_test_results: reports/junit.xml
```

### Coverage (with `pytest-cov`, **not run here**)

```toml
# not run here: needs pytest-cov
[tool.coverage.run]
source = ["src"]
branch = true

[tool.coverage.report]
show_missing = true
fail_under = 80
exclude_lines = ["pragma: no cover", "if __name__ == .__main__.:"]
```

```bash
uv run pytest --cov --cov-report=term-missing
```

`branch = true` measures that both sides of each `if` ran, not just each line. Use coverage reports to find **untested behaviour**, and be wary of a coverage target that encourages assertion-free tests.

---

## 18. Pitfalls

- **Tests that depend on each other.** Test B passes only after test A ran. Run each test alone, and with random ordering, to find these.
- **Wide-scope fixtures returning mutable state.** A module- or session-scoped list or dict mutated by one test leaks into the next.
- **`E` versus `F` confusion.** An `ERROR` is a fixture failure. Debug the fixture, not the test.
- **Fixture typos.** A misspelled fixture name is reported as "fixture not found", not silently ignored:

```python
# file: demos/test_missing_fixture.py
def test_typo(modle_name):
    pass
```

```text
$ pytest -q --tb=no -rE demos/test_missing_fixture.py
E                                                                        [100%]
=========================== short test summary info ============================
ERROR demos/test_missing_fixture.py::test_typo
1 error in 0.01s
```

- **Too-broad `pytest.raises(Exception)`.** It passes for the wrong reason. Use the specific exception and `match=`.
- **Several statements inside `pytest.raises`.** Only the line that should raise belongs there.
- **Assertions inside `except` blocks.** If nothing raises, the assertion never runs. Use `pytest.raises`.
- **`assert (cond, "message")`.** Always true. Write `assert cond, "message"`.
- **Comparing floats with `==`.** Use `approx` or `assert_allclose`.
- **Patching the wrong place** (`os.getenv` instead of `settings_loader.getenv`, section 9), and **bare `Mock()` with no `spec`**, which accepts typos.
- **Mocking everything.** Tests that restate the implementation through mocks break on refactors and prove little. Fake at the boundary.
- **Real network, real clock, real randomness** in unit tests: the main source of flakiness and cost.
- **Import side effects at module level** (creating an API client that reads the environment, opening files) make collection fail or leak credentials. Create such objects lazily or in fixtures.
- **Autouse overuse.** A pile of autouse fixtures makes every test slow and hides what each test needs.
- **Parametrize with mutable objects shared across cases.** A list mutated by one case affects the others. Build fresh objects per case (a factory or a fixture).
- **Duplicate test file names** across directories without `__init__.py` (section 12).
- **Tests writing into the repository** (relative paths, `data/`). Use `tmp_path`.
- **Silent skips.** A suite where half the tests are skipped looks green. Use `-ra`, and `strict` xfail.
- **Python 2-style `yield` or `return` values from tests.** A test that returns a non-`None` value triggers a warning (the return value is ignored), so `return x == y` never asserts anything.
- **Sleeping to wait** (`time.sleep(2)`). Poll with a deadline, or inject a fake clock.
- **`-s` left on in CI**, and `print` debugging left in tests.
- **Ignoring warnings.** `filterwarnings = error` finds deprecations while they are cheap to fix.
- **xdist surprises.** Session fixtures run per worker, and tests sharing a file or port collide.

---

## Exercises

1. Write tests for `mean` in `src/text_utils.py` using `parametrize` with ids, covering ints, floats, a single value, negatives, and the empty-list error.
2. Write a `tmp_path`-based fixture `corpus_dir` that creates three `.txt` files, and a test that counts the words across them with `Path.glob`.
3. Add a fixture `scripted_client` (a factory taking replies) to `tests/conftest.py` and rewrite two tests from section 11.2 to use it.
4. Write a module-scoped fixture that loads a "model" and records every load in a list. Prove with `--setup-show` that it is created once, then change it to function scope and observe the difference.
5. Make a test fail on purpose with each of: a dict mismatch, a missing exception, a wrong `match`, a float comparison. Read the output and fix each.
6. Write a `retry` test that verifies exponential backoff for `attempts=5` and `base_delay=0.1` using a recording fake `sleep`, and one that verifies a non-retryable exception is raised immediately.
7. Use `httpx.MockTransport` to test an `HttpLLM` call that gets a 500, then a 429 with `retry-after: 2`, then a 200. Assert the number of requests and the final text.
8. Register a custom marker `contract`, apply it to a test, and run `pytest -m contract --collect-only -q`. Then misspell the marker and confirm `--strict-markers` fails.
9. Add a `pytest_collection_modifyitems` hook that moves every test marked `slow` to the end of the run, and verify the order with `--collect-only -q`.
10. Build a golden-file test for a rendered prompt, record it with `--update-golden`, then change the template and read the diff.
11. Test an async function with `pytest.mark.anyio`, using an `AsyncMock` as the dependency and `asyncio.timeout` as a safety net.
12. Write a seeded random-input test for `softmax` (rows sum to 1, order preserved, shift invariance: `softmax(x + c) == softmax(x)`), using `np.testing.assert_allclose`.
13. Configure this repo for pytest: add the `[tool.pytest]` table from section 2 (with `pythonpath = ["m1-foundations"]`), write `m1-foundations/test_ticket.py` using the cases in section 11.4, and run `uv run pytest`.
14. Introduce an order-dependent pair of tests on purpose, then find it by running the second test alone (`pytest path::test_b`), then by listing the node ids in the opposite order on the command line, or with `pytest-randomly` if you install it.

## Quick reference

```text
Run         pytest [path[::name]] [-k expr] [-m expr] [-x] [--lf] [-q|-v] [-s] [--pdb]
Config      [tool.pytest]: testpaths, pythonpath, addopts, markers, filterwarnings, strict
Fixture     @pytest.fixture(scope=..., autouse=..., params=..., name=...); yield for teardown
Param       @pytest.mark.parametrize("a, b", [...], ids=[...]); pytest.param(..., marks=..., id=...)
Markers     skip, skipif, xfail(strict=True, raises=...), custom (register them), usefixtures
Raises      pytest.raises(E, match=..., check=...); pytest.warns; pytest.approx; pytest.RaisesGroup
Built-ins   tmp_path, monkeypatch, capsys, caplog, recwarn, request, pytestconfig, cache, subtests
Mocks       Mock(spec=...), create_autospec, patch where used, side_effect, assert_called_once_with
Hooks       conftest.py: pytest_addoption, pytest_collection_modifyitems, pytest_runtest_makereport
Inspect     --setup-show, --fixtures, --collect-only -q, -rA, --durations=N, --trace-config
```

## Summary

| Concept | Remember |
| --- | --- |
| Tests | Plain functions with plain `assert`; pytest explains failures |
| Node ids | `file::Class::test[param-id]`: select, rerun, and report by id |
| `F` vs `E` | Failure in the test body vs failure in a fixture |
| Fixtures | Dependency injection: setup, `yield`, teardown; scope by cost and mutability |
| conftest | Shared fixtures and hooks, layered by directory; never import it |
| Parametrize | One test, many ids; stack for products; `indirect` routes through a fixture |
| Markers | Tier your suite (`slow`, `network`, `llm`); register them; `strict` |
| `raises` / `approx` | Narrow exceptions with `match`; floats with `approx` |
| `monkeypatch` | Reversible changes to env, attributes, dicts, cwd |
| Mocking | Inject dependencies first; fake at the boundary; `autospec`; patch where used |
| Async | An event-loop plugin (anyio here) plus timeouts; `AsyncMock` |
| AI code | Fake the model, mock the wire (`MockTransport`), seed randomness, golden files, thresholds |
| Imports | `pythonpath`, unique test file names, or `importlib` mode |
| CI | Hermetic fast tier on every change, live tier on a schedule, `strict = true` |
