"""Topic: yield fixtures, teardown, finalizers and fixture scopes.

Examples 191-200. Teardown happens after the test body, so the examples record
events in an `EventLog` fixture whose own teardown (which runs last, because
the other fixtures depend on it) checks the recorded order.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from types import MappingProxyType

import pytest


# Example 191: yield teardown order recorded in a list
@dataclass
class EventLog:
    events: list[str] = field(default_factory=list)
    expected_at_teardown: list[str] | None = None


@pytest.fixture
def log() -> Iterator[EventLog]:
    event_log = EventLog()
    yield event_log
    # Runs after every fixture that depends on `log` has been torn down.
    if event_log.expected_at_teardown is not None:
        assert event_log.events == event_log.expected_at_teardown


@pytest.fixture
def first(log: EventLog) -> Iterator[str]:
    log.events.append("setup first")
    yield "first"
    log.events.append("teardown first")


@pytest.fixture
def second(log: EventLog) -> Iterator[str]:
    log.events.append("setup second")
    yield "second"
    log.events.append("teardown second")


def test_191_yield_teardown_order(log: EventLog, first: str, second: str) -> None:
    assert log.events == ["setup first", "setup second"]
    # Teardown is LIFO: the last fixture set up is the first torn down.
    log.expected_at_teardown = [
        "setup first",
        "setup second",
        "teardown second",
        "teardown first",
    ]


# Example 192: Module-scoped fixture is set up once and shared
@pytest.fixture(scope="module")
def setup_counter() -> dict[str, int]:
    # Fresh per module run, so no counter value leaks between runs or modules.
    return {"setups": 0}


@pytest.fixture(scope="module")
def expensive(setup_counter: dict[str, int]) -> dict[str, int]:
    setup_counter["setups"] += 1
    return {"id": setup_counter["setups"]}


def test_192_module_scope_set_up_once(
    request: pytest.FixtureRequest,
    expensive: dict[str, int],
    setup_counter: dict[str, int],
) -> None:
    again = request.getfixturevalue("expensive")
    assert again is expensive  # same object, not rebuilt
    assert setup_counter["setups"] == 1


# Example 193: Class-scoped fixture
@pytest.fixture(scope="class")
def class_resource(request: pytest.FixtureRequest) -> dict[str, object]:
    return {"cls": request.cls, "scope": request.scope}


class TestClassScope:
    def test_193_class_scope(
        self,
        request: pytest.FixtureRequest,
        class_resource: dict[str, object],
    ) -> None:
        assert class_resource["scope"] == "class"
        assert class_resource["cls"] is TestClassScope
        # Every method of this class would get the very same object.
        assert request.getfixturevalue("class_resource") is class_resource


# Example 194: Session-scoped fixture is safe when the data is immutable
@pytest.fixture(scope="session")
def country_codes() -> MappingProxyType[str, str]:
    # A read-only view means no test can mutate state that others rely on.
    return MappingProxyType({"US": "United States", "FR": "France"})


def test_194_session_scope_immutable(country_codes: MappingProxyType[str, str]) -> None:
    assert country_codes["FR"] == "France"
    with pytest.raises(TypeError):
        country_codes["DE"] = "Germany"  # type: ignore[index]


# Example 195: request.addfinalizer registers cleanup callbacks
@pytest.fixture
def with_finalizers(request: pytest.FixtureRequest, log: EventLog) -> str:
    request.addfinalizer(lambda: log.events.append("finalizer A"))
    request.addfinalizer(lambda: log.events.append("finalizer B"))
    log.events.append("setup")
    return "ready"


def test_195_addfinalizer(with_finalizers: str, log: EventLog) -> None:
    assert with_finalizers == "ready"
    # Finalizers run in reverse registration order (B before A).
    log.expected_at_teardown = ["setup", "finalizer B", "finalizer A"]


# Example 196: An error in fixture setup surfaces as an error, not a test failure
@pytest.fixture
def broken_connection(log: EventLog) -> Iterator[str]:
    log.events.append("connecting")
    raise ConnectionError("database unreachable")
    yield "never reached"  # makes this a generator fixture; code after is dead


def test_196_fixture_setup_error(request: pytest.FixtureRequest, log: EventLog) -> None:
    # Normally a test requesting this fixture reports ERROR (not FAILED) and
    # its body never runs. Requesting it dynamically lets us observe the error.
    with pytest.raises(ConnectionError, match="unreachable"):
        request.getfixturevalue("broken_connection")
    assert log.events == ["connecting"]


# Example 197: Teardown still runs after a failing assertion
@pytest.fixture
def opened_file(log: EventLog) -> Iterator[dict[str, bool]]:
    state = {"open": True}
    log.events.append("opened")
    yield state
    state["open"] = False  # no try/finally needed: pytest always runs this
    log.events.append("closed")


# strict xfail: this test really fails, and must keep failing.
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="demonstrates teardown")
def test_197_teardown_after_failure(opened_file: dict[str, bool], log: EventLog) -> None:
    # If "closed" were not recorded, `log`'s teardown check would raise an error.
    log.expected_at_teardown = ["opened", "closed"]
    assert opened_file["open"] is False  # fails on purpose: still open here


# Example 198: Module-scoped shared object, reset per test by a function fixture
@pytest.fixture(scope="module")
def shared_cache() -> dict[str, int]:
    return {}


@pytest.fixture
def clean_cache(shared_cache: dict[str, int]) -> Iterator[dict[str, int]]:
    shared_cache.clear()  # start every test from a known state
    yield shared_cache
    shared_cache.clear()  # and leave nothing behind


def test_198_module_scope_shared_object(
    clean_cache: dict[str, int], shared_cache: dict[str, int]
) -> None:
    assert clean_cache is shared_cache  # one object serves the whole module
    assert shared_cache == {}
    shared_cache["hits"] = 1
    assert clean_cache["hits"] == 1


# Example 199: Dynamic scope via a callable
def scope_by_name(fixture_name: str, config: pytest.Config) -> str:
    # pytest calls this at collection time with these two keyword arguments.
    # A real project might inspect `config.getoption(...)` here.
    return "module" if fixture_name.endswith("_shared") else "function"


@pytest.fixture(scope=scope_by_name)
def lookup_shared(request: pytest.FixtureRequest) -> str:
    return request.scope


@pytest.fixture(scope=scope_by_name)
def lookup_local(request: pytest.FixtureRequest) -> str:
    return request.scope


def test_199_dynamic_scope(lookup_shared: str, lookup_local: str) -> None:
    assert lookup_shared == "module"
    assert lookup_local == "function"


# Example 200: A yield fixture wrapping a context manager
@contextmanager
def managed(log: EventLog) -> Iterator[str]:
    log.events.append("enter")
    try:
        yield "resource"
    finally:
        log.events.append("exit")


@pytest.fixture
def managed_resource(log: EventLog) -> Iterator[str]:
    # `with` + `yield` ties the context manager's lifetime to the test.
    with managed(log) as resource:
        yield resource


def test_200_yield_with_context_manager(managed_resource: str, log: EventLog) -> None:
    assert managed_resource == "resource"
    assert log.events == ["enter"]  # still inside the `with` block
    log.expected_at_teardown = ["enter", "exit"]
