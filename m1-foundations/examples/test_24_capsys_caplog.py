"""capsys, capfd and caplog: asserting on printed output and log records.

Examples 231-240.
"""

import logging
import os
import sys

import pytest


# Example 231: capsys.readouterr() separates stdout from stderr
def report(status: str) -> None:
    print(f"status: {status}")
    print(f"warning: {status} is unusual", file=sys.stderr)


def test_231_capsys_stdout_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    report("degraded")
    captured = capsys.readouterr()
    assert captured.out == "status: degraded\n"
    assert captured.err == "warning: degraded is unusual\n"


# Example 232: capfd captures at the file-descriptor level
def write_raw(text: str) -> None:
    # Bypasses sys.stdout entirely, so capsys would miss this but capfd sees it.
    os.write(1, text.encode("utf-8"))


def test_232_capfd(capfd: pytest.CaptureFixture[str]) -> None:
    write_raw("raw bytes\n")
    print("via print")  # also reaches fd 1
    out, err = capfd.readouterr()  # CaptureResult unpacks like a (out, err) tuple
    assert out == "raw bytes\nvia print\n"
    assert err == ""


# Example 233: Each readouterr() call returns only what is new since the last call
def countdown(n: int) -> None:
    for i in range(n, 0, -1):
        print(i)


def test_233_multiple_readouterr(capsys: pytest.CaptureFixture[str]) -> None:
    countdown(2)
    assert capsys.readouterr().out == "2\n1\n"
    assert capsys.readouterr().out == ""  # buffer was reset by the previous call
    countdown(1)
    assert capsys.readouterr().out == "1\n"


# Example 234: caplog.at_level temporarily lowers the logging threshold
def process(logger: logging.Logger) -> None:
    logger.debug("details")
    logger.info("started")
    logger.warning("careful")


def test_234_caplog_at_level(caplog: pytest.LogCaptureFixture) -> None:
    logger = logging.getLogger("example.234")
    process(logger)
    # The root default level is WARNING, so debug/info were dropped.
    assert caplog.messages == ["careful"]

    caplog.clear()
    with caplog.at_level(logging.DEBUG, logger="example.234"):
        process(logger)
    assert caplog.messages == ["details", "started", "careful"]  # level restored on exit


# Example 235: caplog.records, .messages and .record_tuples
def audit(logger: logging.Logger, user: str) -> None:
    logger.warning("login by %s", user)  # lazy %-style args are formatted for .messages
    logger.error("denied %s", user)


def test_235_records_messages_tuples(caplog: pytest.LogCaptureFixture) -> None:
    audit(logging.getLogger("example.235"), "ada")
    assert [r.levelname for r in caplog.records] == ["WARNING", "ERROR"]
    assert caplog.records[0].args == ("ada",)  # raw args are kept on the record
    assert caplog.messages == ["login by ada", "denied ada"]
    assert caplog.record_tuples == [
        ("example.235", logging.WARNING, "login by ada"),
        ("example.235", logging.ERROR, "denied ada"),
    ]


# Example 236: Capturing a named logger (and its children) via propagation
class Service:
    def __init__(self) -> None:
        self.log = logging.getLogger("example.236.service")

    def run(self) -> None:
        self.log.warning("service running")


def test_236_named_logger(caplog: pytest.LogCaptureFixture) -> None:
    Service().run()
    # Child loggers propagate to the root logger, where caplog's handler is attached.
    assert caplog.record_tuples == [("example.236.service", logging.WARNING, "service running")]
    # Filtering by logger name is just ordinary Python on the records.
    assert [r.message for r in caplog.records if r.name.startswith("example.236")] == ["service running"]


# Example 237: caplog.clear() empties captured records
def noisy(logger: logging.Logger) -> None:
    logger.warning("first")


def test_237_caplog_clear(caplog: pytest.LogCaptureFixture) -> None:
    logger = logging.getLogger("example.237")
    noisy(logger)
    assert caplog.messages == ["first"]
    caplog.clear()
    assert caplog.records == []
    assert caplog.text == ""
    logger.warning("second")
    assert caplog.messages == ["second"]


# Example 238: print() with sep= and end=
def csv_line(values: list[int]) -> None:
    print(*values, sep=",", end=";\n")


def test_238_print_sep_end(capsys: pytest.CaptureFixture[str]) -> None:
    csv_line([1, 2, 3])
    print("no newline", end="")
    print()  # supplies just the newline
    assert capsys.readouterr().out == "1,2,3;\nno newline\n"


# Example 239: sys.stdout.write adds nothing, and unicode survives capture
def write_plain(text: str) -> int:
    return sys.stdout.write(text)


def test_239_stdout_write_unicode(capsys: pytest.CaptureFixture[str]) -> None:
    written = write_plain("naïve ☕")
    assert written == len("naïve ☕")  # write() returns the number of characters
    assert capsys.readouterr().out == "naïve ☕"  # no trailing newline unless you add one


# Example 240: Logging exceptions with exc_info / logger.exception
def risky(logger: logging.Logger) -> None:
    try:
        int("not a number")
    except ValueError:
        logger.exception("conversion failed")  # ERROR level + traceback


def test_240_exc_info(caplog: pytest.LogCaptureFixture) -> None:
    risky(logging.getLogger("example.240"))
    record = caplog.records[0]
    assert record.levelno == logging.ERROR
    assert record.exc_info is not None
    assert record.exc_info[0] is ValueError
    assert "Traceback (most recent call last)" in caplog.text
    assert "ValueError" in caplog.text
    assert caplog.messages == ["conversion failed"]  # .messages excludes the traceback
