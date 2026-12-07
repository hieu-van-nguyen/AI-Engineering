"""Testing warnings with ``pytest.warns``, ``recwarn`` and ``warnings`` helpers.

Topic: capturing, matching and asserting on warnings; every warning emitted
here is captured by its test, so the suite also passes under ``-W error``.

Examples 261-270.
"""

import warnings
from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# Example 261: pytest.warns basic usage
# ---------------------------------------------------------------------------
def risky_division(a: int, b: int) -> float:
    if b == 0:
        warnings.warn("division by zero, returning inf", UserWarning)
        return float("inf")
    return a / b


def test_261_warns_basic() -> None:
    with pytest.warns(UserWarning):
        result = risky_division(1, 0)
    assert result == float("inf")


# ---------------------------------------------------------------------------
# Example 262: match= is a regex searched in the warning message
# ---------------------------------------------------------------------------
def load_config(name: str) -> dict[str, str]:
    warnings.warn(f"config {name!r} not found, using defaults", UserWarning)
    return {}


def test_262_warns_match_regex() -> None:
    with pytest.warns(UserWarning, match=r"config 'app\.ini' not found"):
        assert load_config("app.ini") == {}


# ---------------------------------------------------------------------------
# Example 263: recwarn collects every warning in a list-like recorder
# ---------------------------------------------------------------------------
def noisy() -> int:
    warnings.warn("first", UserWarning)
    warnings.warn("second", RuntimeWarning)
    return 42


def test_263_recwarn_list(recwarn: pytest.WarningsRecorder) -> None:
    assert noisy() == 42
    assert len(recwarn) == 2
    assert recwarn[0].category is UserWarning
    # pop() removes and returns the first warning of a (sub)class.
    popped = recwarn.pop(RuntimeWarning)
    assert str(popped.message) == "second"
    assert len(recwarn) == 1
    recwarn.clear()
    assert len(recwarn) == 0


# ---------------------------------------------------------------------------
# Example 264: warnings.warn with DeprecationWarning
# ---------------------------------------------------------------------------
def old_add(a: int, b: int) -> int:
    warnings.warn("old_add is deprecated, use operator.add", DeprecationWarning)
    return a + b


def test_264_deprecation_warning_category() -> None:
    with pytest.warns(DeprecationWarning) as record:
        assert old_add(2, 3) == 5
    assert len(record) == 1
    assert record[0].category is DeprecationWarning
    assert "deprecated" in str(record[0].message)


# ---------------------------------------------------------------------------
# Example 265: a UserWarning subclass is caught by its parent class
# ---------------------------------------------------------------------------
class ConfigWarning(UserWarning):
    """Project-specific warning type: lets callers filter it precisely."""


def check_port(port: int) -> int:
    if port < 1024:
        warnings.warn(f"privileged port {port}", ConfigWarning)
    return port


def test_265_user_warning_subclass() -> None:
    with pytest.warns(UserWarning) as record:  # parent class matches subclass
        check_port(80)
    assert record[0].category is ConfigWarning
    assert issubclass(record[0].category, UserWarning)


# ---------------------------------------------------------------------------
# Example 266: asserting that NO warning is emitted
# ---------------------------------------------------------------------------
def quiet_add(a: int, b: int) -> int:
    return a + b


def test_266_no_warning_expected() -> None:
    # catch_warnings restores the global filters on exit (no state leaks).
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any warning becomes an exception
        assert quiet_add(1, 2) == 3
        with pytest.raises(UserWarning, match="division by zero"):
            warnings.warn("division by zero", UserWarning)


# ---------------------------------------------------------------------------
# Example 267: stacklevel points the warning at the caller's line
# ---------------------------------------------------------------------------
def legacy_api() -> str:
    # stacklevel=2 attributes the warning to whoever called legacy_api().
    warnings.warn("legacy_api is going away", DeprecationWarning, stacklevel=2)
    return "ok"


def test_267_stacklevel_points_to_caller() -> None:
    with pytest.warns(DeprecationWarning) as record:
        legacy_api()
    assert Path(record[0].filename).name == Path(__file__).name


# ---------------------------------------------------------------------------
# Example 268: FutureWarning (for end users, unlike DeprecationWarning)
# ---------------------------------------------------------------------------
def default_will_change(value: int | None = None) -> int:
    if value is None:
        warnings.warn("default of 'value' will change from 1 to 2", FutureWarning)
        return 1
    return value


def test_268_future_warning() -> None:
    with pytest.warns(FutureWarning, match="will change"):
        assert default_will_change() == 1
    # Passing the argument explicitly emits nothing.
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert default_will_change(2) == 2


# ---------------------------------------------------------------------------
# Example 269: several warnings in one block
# ---------------------------------------------------------------------------
def migrate() -> None:
    warnings.warn("step 1 is deprecated", DeprecationWarning)
    warnings.warn("step 2 skipped", UserWarning)
    warnings.warn("step 2 skipped", UserWarning)  # duplicates are recorded too


def test_269_warns_multiple_warnings() -> None:
    # Pass a tuple so every category is "expected"; in recent pytest versions
    # unmatched warnings are re-emitted when the block exits (an error under -W error).
    with pytest.warns((DeprecationWarning, UserWarning)) as record:
        migrate()
    assert [w.category for w in record] == [DeprecationWarning, UserWarning, UserWarning]
    messages = {str(w.message) for w in record}
    assert messages == {"step 1 is deprecated", "step 2 skipped"}


# ---------------------------------------------------------------------------
# Example 270: pytest.deprecated_call
# ---------------------------------------------------------------------------
def deprecated_helper() -> str:
    warnings.warn("use new_helper()", PendingDeprecationWarning)
    return "legacy"


def test_270_deprecated_call() -> None:
    # Shortcut that accepts DeprecationWarning, PendingDeprecationWarning (and FutureWarning).
    with pytest.deprecated_call(match="new_helper"):
        assert deprecated_helper() == "legacy"
    with pytest.deprecated_call():
        old_add(1, 1)
