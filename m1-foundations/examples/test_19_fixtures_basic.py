"""Topic: basic pytest fixtures (return-style, composition, factories, params).

Examples 181-190.
"""

from collections.abc import Callable
from dataclasses import dataclass

import pytest


# Example 181: A fixture that returns a value
def default_settings() -> dict[str, int]:
    return {"retries": 3, "timeout": 30}


@pytest.fixture
def settings() -> dict[str, int]:
    return default_settings()


def test_181_fixture_returns_value(settings: dict[str, int]) -> None:
    # The test asks for the fixture by naming it as a parameter.
    assert settings["retries"] == 3


# Example 182: A fixture that uses another fixture
@dataclass
class Client:
    base_url: str
    timeout: int


@pytest.fixture
def client(settings: dict[str, int]) -> Client:
    # Fixtures can request other fixtures the same way tests do.
    return Client(base_url="http://example.test", timeout=settings["timeout"])


def test_182_fixture_uses_fixture(client: Client) -> None:
    assert client.timeout == 30
    assert client.base_url.startswith("http://")


# Example 183: A fixture that returns a factory function
@dataclass
class User:
    name: str
    admin: bool = False


@pytest.fixture
def make_user() -> Callable[..., User]:
    counter = 0  # per-test state, recreated for each test

    def _make(name: str | None = None, *, admin: bool = False) -> User:
        nonlocal counter
        counter += 1
        return User(name=name or f"user{counter}", admin=admin)

    return _make


def test_183_fixture_factory(make_user: Callable[..., User]) -> None:
    first = make_user()
    second = make_user(admin=True)
    assert (first.name, second.name) == ("user1", "user2")
    assert second.admin and not first.admin
    assert make_user("zed").name == "zed"


# Example 184: A mutable fixture is created fresh for every test
@pytest.fixture
def shopping_cart() -> list[str]:
    return []


def test_184_mutable_fixture_is_fresh(shopping_cart: list[str]) -> None:
    # Default scope is "function": no other test's appends can leak in here.
    assert shopping_cart == []
    shopping_cart.append("milk")
    assert shopping_cart == ["milk"]


# Example 185: autouse fixture applies to every test in the module
REGISTRY: dict[str, str] = {}


@pytest.fixture(autouse=True)
def clean_registry() -> None:
    # Runs before every test below without being requested. Resetting the
    # module-level state here keeps tests independent of each other.
    REGISTRY.clear()


def test_185_autouse_in_module() -> None:
    # `clean_registry` is not in the signature, but it already ran.
    assert REGISTRY == {}
    REGISTRY["mode"] = "test"
    assert REGISTRY["mode"] == "test"


# Example 186: Fixture name= alias
@pytest.fixture(name="database")
def _make_database() -> dict[str, str]:
    # Tests request "database"; the function name is free to differ. This also
    # avoids linters complaining about a parameter shadowing the function name.
    return {"engine": "sqlite"}


def test_186_fixture_name_alias(database: dict[str, str]) -> None:
    assert database["engine"] == "sqlite"


# Example 187: Redefining a fixture at module level (last definition wins)
@pytest.fixture
def greeting() -> str:
    return "hello"


@pytest.fixture
def greeting() -> str:  # noqa: F811
    # Same name rebinds the module attribute, so this replaces the one above.
    # The same idea works across levels: a fixture in a class or module
    # overrides a same-named fixture from conftest.py or a wider scope.
    return "bonjour"


def test_187_fixture_redefinition(greeting: str) -> None:
    assert greeting == "bonjour"


# Example 188: Parametrized fixture (test runs once per param)
@pytest.fixture(params=["sqlite", "postgres", "mysql"])
def engine(request: pytest.FixtureRequest) -> str:
    # request.param holds the current value; pytest generates one test per item.
    assert isinstance(request.param, str)
    return request.param


def test_188_fixture_params(engine: str) -> None:
    assert engine in {"sqlite", "postgres", "mysql"}
    assert engine.islower()


# Example 189: A fixture that provides a fake object
class FakeClock:
    def __init__(self, now: float) -> None:
        self._now = now

    def time(self) -> float:
        return self._now

    def advance(self, seconds: float) -> None:
        self._now += seconds


def seconds_until(deadline: float, clock: FakeClock) -> float:
    return max(0.0, deadline - clock.time())


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock(now=1_000.0)


def test_189_fixture_fake_object(clock: FakeClock) -> None:
    assert seconds_until(1_060.0, clock) == 60.0
    clock.advance(45)  # time moves instantly, with no real sleeping
    assert seconds_until(1_060.0, clock) == 15.0
    clock.advance(100)
    assert seconds_until(1_060.0, clock) == 0.0


# Example 190: request.fixturename and request.node in a fixture
@pytest.fixture
def introspection(request: pytest.FixtureRequest) -> dict[str, str]:
    return {
        "fixture": request.fixturename or "",
        "test": request.node.name,
        "nodeid": request.node.nodeid,
        "function": request.function.__name__,
    }


def test_190_request_fixturename_and_node(introspection: dict[str, str]) -> None:
    assert introspection["fixture"] == "introspection"
    assert introspection["test"] == "test_190_request_fixturename_and_node"
    assert introspection["function"] == introspection["test"]
    assert introspection["nodeid"].endswith(f"::{introspection['test']}")
