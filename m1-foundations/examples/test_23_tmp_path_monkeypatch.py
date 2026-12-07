"""tmp_path, tmp_path_factory and monkeypatch: isolated files and reversible patches.

Examples 221-230.
"""

import os
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest


# Example 221: tmp_path gives each test its own empty directory
def save_notes(directory: Path, notes: list[str]) -> Path:
    target = directory / "reports" / "notes.txt"
    target.parent.mkdir(parents=True)
    target.write_text("\n".join(notes), encoding="utf-8")
    return target


def test_221_tmp_path_files(tmp_path: Path) -> None:
    assert list(tmp_path.iterdir()) == []  # starts empty, unique per test
    saved = save_notes(tmp_path, ["café", "naïve"])
    assert saved.read_text(encoding="utf-8").splitlines() == ["café", "naïve"]
    assert [p.name for p in tmp_path.glob("**/*.txt")] == ["notes.txt"]


# Example 222: tmp_path_factory creates extra directories (or session-wide ones)
def write_config(directory: Path, name: str) -> Path:
    path = directory / f"{name}.cfg"
    path.write_text(f"name={name}\n", encoding="utf-8")
    return path


def test_222_tmp_path_factory(tmp_path_factory: pytest.TempPathFactory) -> None:
    first = tmp_path_factory.mktemp("cfg")
    second = tmp_path_factory.mktemp("cfg")  # numbered automatically: cfg0, cfg1, ...
    assert first != second
    assert first.parent == second.parent == tmp_path_factory.getbasetemp()
    assert write_config(first, "a").read_text(encoding="utf-8") == "name=a\n"
    assert list(second.iterdir()) == []


# Example 223: monkeypatch.setenv is undone after the test
def current_mode() -> str:
    return os.environ.get("EXAMPLE_223_MODE", "dev")


def test_223_setenv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EXAMPLE_223_MODE", raising=False)  # start from a known state
    assert current_mode() == "dev"
    monkeypatch.setenv("EXAMPLE_223_MODE", "prod")
    assert current_mode() == "prod"


# Example 224: monkeypatch.delenv and its raising= flag
def test_224_delenv(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXAMPLE_224_TOKEN", "secret")
    monkeypatch.delenv("EXAMPLE_224_TOKEN")
    assert "EXAMPLE_224_TOKEN" not in os.environ

    # Deleting something that is missing raises KeyError unless raising=False.
    with pytest.raises(KeyError):
        monkeypatch.delenv("EXAMPLE_224_TOKEN")
    monkeypatch.delenv("EXAMPLE_224_TOKEN", raising=False)  # silently fine


# Example 225: monkeypatch.setattr on a module-level attribute
TAX_RATE: float = 0.25


def with_tax(amount: float) -> float:
    return amount * (1 + TAX_RATE)  # looks up the module global at call time


def test_225_setattr_module_attribute(monkeypatch: pytest.MonkeyPatch) -> None:
    assert with_tax(100) == 125.0
    monkeypatch.setattr(sys.modules[__name__], "TAX_RATE", 0.5)
    assert with_tax(100) == 150.0


# Example 226: monkeypatch.setattr on a class method
class Greeter:
    def greet(self, name: str) -> str:
        return f"Hello, {name}"


def test_226_setattr_class_method(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_greet(self: Greeter, name: str) -> str:
        return f"Yo, {name}"

    monkeypatch.setattr(Greeter, "greet", fake_greet)  # affects every instance
    assert Greeter().greet("Ada") == "Yo, Ada"


# Example 227: monkeypatch.setitem / delitem on a dict
SETTINGS: dict[str, object] = {"debug": False, "retries": 3}


def retry_budget() -> int:
    retries = SETTINGS.get("retries", 0)
    assert isinstance(retries, int)
    return retries


def test_227_setitem_delitem(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(SETTINGS, "retries", 10)
    monkeypatch.setitem(SETTINGS, "new_key", "temp")  # added keys are removed again afterwards
    assert retry_budget() == 10
    monkeypatch.delitem(SETTINGS, "retries")
    assert retry_budget() == 0
    assert SETTINGS["new_key"] == "temp"


# Example 228: monkeypatch.chdir changes the working directory temporarily
def write_relative(filename: str, text: str) -> Path:
    path = Path(filename)  # relative to the current working directory
    path.write_text(text, encoding="utf-8")
    return path


def test_228_chdir(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    write_relative("out.txt", "written relatively")
    assert (tmp_path / "out.txt").read_text(encoding="utf-8") == "written relatively"
    # resolve() because tmp dirs can be symlinks (e.g. /var -> /private/var on macOS)
    assert Path.cwd().resolve() == tmp_path.resolve()


# Example 229: A fake clock object makes time-based code deterministic (no sleeping)
class Clock:
    def now(self) -> float:
        return time.monotonic()


class Stopwatch:
    def __init__(self, clock: Clock) -> None:
        self.clock = clock
        self.started = clock.now()

    def elapsed(self) -> float:
        return self.clock.now() - self.started


def test_229_fake_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    ticks: Iterator[float] = iter([100.0, 107.5, 130.0])
    clock = Clock()
    monkeypatch.setattr(clock, "now", lambda: next(ticks))  # patch the instance only
    watch = Stopwatch(clock)  # consumes 100.0
    assert watch.elapsed() == 7.5
    assert watch.elapsed() == 30.0


# Example 230: monkeypatch.context() limits patches to a with-block
def region() -> str:
    return os.environ.get("EXAMPLE_230_REGION", "unset")


def test_230_monkeypatch_context(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EXAMPLE_230_REGION", raising=False)
    monkeypatch.setenv("EXAMPLE_230_OUTER", "outer")  # lives until the test ends
    with monkeypatch.context() as scoped:
        scoped.setenv("EXAMPLE_230_REGION", "eu-west")
        assert region() == "eu-west"
    # Undone immediately when the block exits, while the outer patch stays.
    assert region() == "unset"
    assert os.environ["EXAMPLE_230_OUTER"] == "outer"
