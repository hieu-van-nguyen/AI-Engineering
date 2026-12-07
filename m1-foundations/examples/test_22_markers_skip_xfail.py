"""Built-in markers: skip, skipif, xfail, importorskip, usefixtures, get_closest_marker.

Examples 211-220. Skips and xfails are expected in this file (see `pytest -rsx`).
"""

import os
import sys

import pytest


# Example 211: Unconditional skip
def unfinished_feature() -> str:
    raise NotImplementedError


@pytest.mark.skip(reason="feature not implemented yet")
def test_211_unconditional_skip() -> None:
    # Never executed: the body would fail, but the test is reported as skipped.
    assert unfinished_feature() == "done"


# Example 212: skipif with version / platform conditions
def path_separator() -> str:
    return os.sep


# Conditions are evaluated at collection time. Both are written so that the test
# either passes or skips cleanly on any OS / interpreter.
@pytest.mark.skipif(sys.version_info < (3, 13), reason="needs Python 3.13+")
@pytest.mark.skipif(sys.platform == "win32", reason="POSIX path separator expected")
def test_212_skipif_version_and_platform() -> None:
    assert sys.version_info >= (3, 13)
    assert path_separator() == "/"


# Example 213: xfail(strict=True) on a test that really fails
def buggy_square(n: int) -> int:
    return n + n  # bug: this is doubling, not squaring


@pytest.mark.xfail(strict=True, reason="known bug: buggy_square doubles instead of squaring")
def test_213_xfail_strict() -> None:
    # Fails for n=3 (6 != 9) -> reported as xfailed. If it ever started passing,
    # strict=True would turn that XPASS into a failure so we notice the fix.
    assert buggy_square(3) == 9


# Example 214: xfail(raises=...) only tolerates the named exception
def invert(n: int) -> float:
    return 1 / n


@pytest.mark.xfail(raises=ZeroDivisionError, strict=True, reason="invert(0) is undefined")
def test_214_xfail_raises() -> None:
    # Any other exception type (or an AssertionError) would count as a real failure.
    invert(0)


# Example 215: Imperative pytest.skip / pytest.xfail inside the test body
@pytest.mark.parametrize("action", ["skip", "xfail"])
def test_215_imperative_skip_and_xfail(action: str) -> None:
    # Both calls raise a special exception immediately, so nothing after them runs.
    if action == "skip":
        pytest.skip("decided at runtime to skip")
    else:
        pytest.xfail("decided at runtime that this is an expected failure")
    raise AssertionError("unreachable")  # pragma: no cover


# Example 216: pytest.importorskip for present and missing modules
@pytest.mark.parametrize("module_name", ["json", "surely_not_installed_module_xyz"])
def test_216_importorskip(module_name: str) -> None:
    # Returns the module if importable; otherwise skips the test cleanly.
    module = pytest.importorskip(module_name)
    assert module.__name__ == "json"  # only reached for the stdlib module
    assert module.loads("[1, 2]") == [1, 2]


# Example 217: request.node.get_closest_marker with built-in marks
@pytest.mark.skipif(False, reason="condition is False, so this test still runs")
def test_217_get_closest_marker(request: pytest.FixtureRequest) -> None:
    marker = request.node.get_closest_marker("skipif")
    assert marker is not None
    assert marker.args == (False,)  # positional arguments given to the mark
    assert marker.kwargs == {"reason": "condition is False, so this test still runs"}
    # Looking up a mark that was never applied returns None.
    assert request.node.get_closest_marker("xfail") is None


# Example 218: usefixtures applies a fixture without taking it as an argument
@pytest.fixture
def greeting_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EXAMPLE_218_GREETING", "hello")


@pytest.mark.usefixtures("greeting_env")
def test_218_usefixtures() -> None:
    # The fixture ran (and will be undone) even though the test never names it.
    assert os.environ["EXAMPLE_218_GREETING"] == "hello"


# Example 219: Skip individual parametrized cases with marks
def is_posix_only_path(path: str) -> bool:
    return path.startswith("/")


@pytest.mark.parametrize(
    "path, expected",
    [
        ("/tmp", True),
        pytest.param("C:\\temp", False, marks=pytest.mark.skip(reason="windows-style path not supported")),
        pytest.param(
            "/etc",
            True,
            marks=pytest.mark.skipif(sys.platform == "win32", reason="no /etc on Windows"),
        ),
        ("relative/dir", False),
    ],
)
def test_219_parametrize_with_skip(path: str, expected: bool) -> None:
    assert is_posix_only_path(path) is expected


# Example 220: The reason text is data you can inspect
@pytest.mark.skip(reason="needs a GPU")
def gpu_only_helper() -> None: ...  # not a test (no test_ prefix); just carries a mark


def test_220_skip_reason_text() -> None:
    # Marks stored on a function live in its `pytestmark` attribute.
    marks: list[pytest.Mark] = gpu_only_helper.pytestmark  # type: ignore[attr-defined]
    assert marks[0].name == "skip"
    assert marks[0].kwargs["reason"] == "needs a GPU"

    # pytest.skip raises Skipped, whose .msg carries the reason shown by `-rs`.
    with pytest.raises(pytest.skip.Exception) as excinfo:
        pytest.skip("needs a GPU")
    assert excinfo.value.msg == "needs a GPU"

    # Same for the imperative xfail.
    with pytest.raises(pytest.xfail.Exception) as xinfo:
        pytest.xfail("flaky upstream")
    assert xinfo.value.msg == "flaky upstream"
