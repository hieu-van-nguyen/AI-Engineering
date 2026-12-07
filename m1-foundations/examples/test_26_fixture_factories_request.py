"""Fixture factories and the ``request`` object.

Topic: factory fixtures, ``request.param``, ``request.node``,
``request.getfixturevalue``, ``pytestconfig``, fixture composition,
yield-style builders, fixture ids, fake repositories and tmp_path trees.

Examples 251-260.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# Example 251: factory fixture that records what it made and cleans up
# ---------------------------------------------------------------------------
@dataclass
class Resource:
    name: str
    closed: bool = False

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def created_resources() -> Iterator[list[Resource]]:
    """Shared list; its teardown runs AFTER make_resource's teardown (reverse order)."""
    created: list[Resource] = []
    yield created
    # Audit step: proves the factory's cleanup really closed everything.
    assert all(r.closed for r in created)


@pytest.fixture
def make_resource(created_resources: list[Resource]) -> Iterator[Callable[[str], Resource]]:
    """A factory fixture: the test decides how many resources it needs."""

    def factory(name: str) -> Resource:
        resource = Resource(name)
        created_resources.append(resource)
        return resource

    yield factory
    for resource in created_resources:  # cleanup list drained at teardown
        resource.close()


def test_251_factory_fixture_with_cleanup(
    make_resource: Callable[[str], Resource], created_resources: list[Resource]
) -> None:
    first = make_resource("a")
    second = make_resource("b")
    assert [r.name for r in created_resources] == ["a", "b"]
    assert not first.closed and not second.closed  # still open during the test


# ---------------------------------------------------------------------------
# Example 252: request.param in a parametrized fixture
# ---------------------------------------------------------------------------
def parse_bool(text: str) -> bool:
    return text.strip().lower() in {"1", "true", "yes", "on"}


@pytest.fixture(params=[("yes", True), ("OFF", False), (" 1 ", True)])
def bool_case(request: pytest.FixtureRequest) -> tuple[str, bool]:
    # Each param makes pytest run every dependent test once.
    return request.param


def test_252_request_param_in_params_fixture(bool_case: tuple[str, bool]) -> None:
    text, expected = bool_case
    assert parse_bool(text) is expected


# ---------------------------------------------------------------------------
# Example 253: request.node.name gives the running test's name
# ---------------------------------------------------------------------------
@pytest.fixture
def node_label(request: pytest.FixtureRequest) -> str:
    return f"label-for-{request.node.name}"


def test_253_request_node_name(node_label: str, request: pytest.FixtureRequest) -> None:
    assert request.node.name == "test_253_request_node_name"
    assert node_label == "label-for-test_253_request_node_name"


# ---------------------------------------------------------------------------
# Example 254: request.getfixturevalue picks a fixture by name at run time
# ---------------------------------------------------------------------------
@pytest.fixture
def small_numbers() -> list[int]:
    return [1, 2, 3]


@pytest.fixture
def large_numbers() -> list[int]:
    return list(range(1, 101))


@pytest.mark.parametrize(
    ("fixture_name", "expected_sum"),
    [("small_numbers", 6), ("large_numbers", 5050)],
)
def test_254_getfixturevalue_dynamic(
    request: pytest.FixtureRequest, fixture_name: str, expected_sum: int
) -> None:
    # Fixture names cannot be parametrized directly; look them up lazily instead.
    numbers: list[int] = request.getfixturevalue(fixture_name)
    assert sum(numbers) == expected_sum


# ---------------------------------------------------------------------------
# Example 255: pytestconfig.rootpath (no custom command-line option needed)
# ---------------------------------------------------------------------------
def test_255_pytestconfig_rootpath(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    assert isinstance(root, Path)
    assert root.is_dir()
    # The rootdir is always an ancestor of the test file being run.
    assert Path(__file__).resolve().is_relative_to(root.resolve())


# ---------------------------------------------------------------------------
# Example 256: a fixture composed from several other fixtures
# ---------------------------------------------------------------------------
@dataclass
class Settings:
    base_url: str
    timeout: float


@pytest.fixture
def base_url() -> str:
    return "http://example.invalid"


@pytest.fixture
def timeout() -> float:
    return 2.5


@pytest.fixture
def settings(base_url: str, timeout: float) -> Settings:
    return Settings(base_url=base_url, timeout=timeout)


@pytest.fixture
def endpoint(settings: Settings) -> str:
    # Fixtures can depend on fixtures that depend on fixtures.
    return f"{settings.base_url}/v1?timeout={settings.timeout}"


def test_256_composed_fixtures(endpoint: str) -> None:
    assert endpoint == "http://example.invalid/v1?timeout=2.5"


# ---------------------------------------------------------------------------
# Example 257: yield fixture returning a builder, teardown checks the result
# ---------------------------------------------------------------------------
class QueryBuilder:
    def __init__(self) -> None:
        self._parts: list[str] = []

    def where(self, clause: str) -> "QueryBuilder":
        self._parts.append(clause)
        return self

    def build(self) -> str:
        return "SELECT * FROM t WHERE " + " AND ".join(self._parts)


@pytest.fixture
def events() -> Iterator[list[str]]:
    log: list[str] = []
    yield log
    assert log == ["builder-created", "builder-closed"]  # runs after builder teardown


@pytest.fixture
def query_builder(events: list[str]) -> Iterator[QueryBuilder]:
    events.append("builder-created")
    yield QueryBuilder()  # code after yield is the teardown
    events.append("builder-closed")


def test_257_yield_fixture_returns_builder(query_builder: QueryBuilder) -> None:
    sql = query_builder.where("a = 1").where("b = 2").build()
    assert sql == "SELECT * FROM t WHERE a = 1 AND b = 2"


# ---------------------------------------------------------------------------
# Example 258: parametrized fixture with explicit ids
# ---------------------------------------------------------------------------
@pytest.fixture(params=[1, 1000], ids=["small", "large"])
def magnitude(request: pytest.FixtureRequest) -> int:
    return request.param


def test_258_parametrized_fixture_ids(magnitude: int, request: pytest.FixtureRequest) -> None:
    # callspec.id is the id shown in the test report: test_258_...[small]
    expected_id = {1: "small", 1000: "large"}[magnitude]
    assert request.node.callspec.id == expected_id
    assert magnitude * 2 > magnitude


# ---------------------------------------------------------------------------
# Example 259: fixture returning a fake repository class instance
# ---------------------------------------------------------------------------
@dataclass
class InMemoryUserRepo:
    _rows: dict[int, str] = field(default_factory=dict)

    def add(self, user_id: int, name: str) -> None:
        self._rows[user_id] = name

    def get(self, user_id: int) -> str | None:
        return self._rows.get(user_id)


def greet(repo: InMemoryUserRepo, user_id: int) -> str:
    name = repo.get(user_id)
    return f"Hello, {name}!" if name else "Hello, stranger!"


@pytest.fixture
def user_repo() -> InMemoryUserRepo:
    repo = InMemoryUserRepo()
    repo.add(1, "Ada")
    return repo


def test_259_fake_repository_fixture(user_repo: InMemoryUserRepo) -> None:
    assert greet(user_repo, 1) == "Hello, Ada!"
    assert greet(user_repo, 2) == "Hello, stranger!"


# ---------------------------------------------------------------------------
# Example 260: tmp_path-based fixture that builds a directory tree
# ---------------------------------------------------------------------------
def count_files(root: Path, suffix: str) -> int:
    return sum(1 for p in root.rglob(f"*{suffix}") if p.is_file())


@pytest.fixture
def project_tree(tmp_path: Path) -> Path:
    (tmp_path / "src" / "pkg").mkdir(parents=True)
    (tmp_path / "docs").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')\n")
    (tmp_path / "src" / "pkg" / "util.py").write_text("X = 1\n")
    (tmp_path / "docs" / "index.md").write_text("# Docs\n")
    return tmp_path  # tmp_path is unique per test and cleaned up by pytest


def test_260_tmp_path_directory_tree(project_tree: Path) -> None:
    assert count_files(project_tree, ".py") == 2
    assert count_files(project_tree, ".md") == 1
    assert (project_tree / "src" / "pkg").is_dir()
