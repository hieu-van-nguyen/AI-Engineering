"""Class-based tests in pytest.

Topic: grouping tests in classes, setup_method/teardown_method, class-scoped
fixtures, fixtures defined inside classes, class-level parametrize and
markers, the no-``__init__`` rule, per-test instances, inheritance and helpers.

Examples 281-290.
"""

from collections.abc import Iterator

import pytest


# ---------------------------------------------------------------------------
class Stack:
    def __init__(self) -> None:
        self._items: list[int] = []

    def push(self, item: int) -> None:
        self._items.append(item)

    def pop(self) -> int:
        return self._items.pop()

    def __len__(self) -> int:
        return len(self._items)


class TestEx281Stack:
    """Any class named Test* (without __init__) is collected; its test* methods run."""

    # Example 281: Test classes group related tests
    def test_281_class_groups_tests(self) -> None:
        stack = Stack()
        stack.push(1)
        stack.push(2)
        assert stack.pop() == 2
        assert len(stack) == 1


# ---------------------------------------------------------------------------
class TestEx282SetupTeardown:
    log: list[str]

    def setup_method(self, method: object) -> None:
        # Runs before each test method; `method` is the test function object.
        self.log = ["setup"]

    def teardown_method(self, method: object) -> None:
        # Runs after each test; an assertion here is reported as a teardown error.
        assert self.log == ["setup", "test"]

    # Example 282: setup_method / teardown_method
    def test_282_setup_and_teardown_methods(self) -> None:
        assert self.log == ["setup"]
        self.log.append("test")


# ---------------------------------------------------------------------------
class ExpensiveResource:
    def __init__(self) -> None:
        self.uses = 0


class TestEx283ClassScope:
    @pytest.fixture(scope="class")
    @classmethod
    def resource(cls) -> Iterator[ExpensiveResource]:
        # Created once per class and shared by its test methods. It must be a
        # classmethod: each test gets a new `self`, so an instance method is deprecated.
        yield ExpensiveResource()

    # Example 283: class-scoped fixture
    def test_283_class_scoped_fixture(
        self, resource: ExpensiveResource, request: pytest.FixtureRequest
    ) -> None:
        resource.uses += 1
        assert resource.uses >= 1
        assert request.getfixturevalue("resource") is resource  # same cached object
        assert request.node.cls is TestEx283ClassScope


# ---------------------------------------------------------------------------
class TestEx284InnerFixtures:
    @pytest.fixture
    def prices(self) -> dict[str, float]:
        # Visible only to tests of this class; `self` is the test instance.
        return {"apple": 0.5, "pear": 0.75}

    @pytest.fixture
    def total(self, prices: dict[str, float]) -> float:
        return sum(prices.values())

    # Example 284: fixtures defined inside the class
    def test_284_fixtures_inside_class(self, prices: dict[str, float], total: float) -> None:
        assert total == 1.25
        assert set(prices) == {"apple", "pear"}


# ---------------------------------------------------------------------------
@pytest.mark.parametrize("n", [1, 3, 5])
class TestEx285ClassParametrize:
    # The mark applies to every method; each one must accept the argument `n`.
    # Example 285: class-level parametrize
    def test_285_class_level_parametrize(self, n: int) -> None:
        assert n % 2 == 1


# ---------------------------------------------------------------------------
@pytest.fixture
def mark_class_prepared(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    # monkeypatch undoes this class attribute after the test: no leaking state.
    monkeypatch.setattr(request.cls, "prepared", True, raising=False)


@pytest.mark.usefixtures("mark_class_prepared")
@pytest.mark.skipif(False, reason="never skipped; shows a class-level marker")
class TestEx286ClassMarkers:
    # Example 286: class-level markers (usefixtures, skipif) apply to all methods
    def test_286_class_level_markers(self, request: pytest.FixtureRequest) -> None:
        names = {m.name for m in request.node.iter_markers()}
        assert {"usefixtures", "skipif"} <= names
        assert getattr(self, "prepared", False) is True


# ---------------------------------------------------------------------------
class TestEx287NoInit:
    """Pytest refuses to collect a Test class that defines __init__ (it warns and
    skips the class), because it creates the instances itself. Use setup_method
    or fixtures for initialisation instead."""

    # Example 287: the no-__init__ rule
    def test_287_no_init_defined(self) -> None:
        assert "__init__" not in vars(type(self))
        assert type(self).__init__ is object.__init__


# ---------------------------------------------------------------------------
class TestEx288FreshInstance:
    counter = 0  # class attribute: shared, so never mutate it through self

    # Example 288: a fresh instance for every test, so state does not leak
    def test_288_fresh_instance_per_test(self, request: pytest.FixtureRequest) -> None:
        assert request.instance is self
        self.counter += 1  # creates an instance attribute that shadows the class one
        assert self.counter == 1  # always 1: every test starts from the class value
        assert type(self).counter == 0  # the class attribute was untouched
        assert "counter" in vars(self)  # state lives on this throw-away instance


# ---------------------------------------------------------------------------
class StackContract:
    """Not collected itself (name does not start with 'Test'); subclasses inherit its tests."""

    def make_stack(self) -> Stack:
        raise NotImplementedError

    # Example 289: inheriting tests from a base class
    def test_289_inherited_contract(self) -> None:
        stack = self.make_stack()
        stack.push(7)
        assert len(stack) == 1
        assert stack.pop() == 7


class TestEx289ListStack(StackContract):
    def make_stack(self) -> Stack:
        return Stack()


# ---------------------------------------------------------------------------
class TestEx290Helpers:
    # Only names matching test* are collected; build_/assert_ helpers are plain methods.
    def build_stack(self, *items: int) -> Stack:
        stack = Stack()
        for item in items:
            stack.push(item)
        return stack

    def assert_size(self, stack: Stack, expected: int) -> None:
        assert len(stack) == expected

    # Example 290: helper methods that are not tests
    def test_290_helper_methods_not_collected(self, request: pytest.FixtureRequest) -> None:
        stack = self.build_stack(1, 2, 3)
        self.assert_size(stack, 3)
        collected = {item.name for item in request.session.items}
        assert "build_stack" not in collected and "assert_size" not in collected
        assert "test_290_helper_methods_not_collected" in collected
