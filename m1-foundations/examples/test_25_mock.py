"""unittest.mock: Mock, MagicMock, patch, autospec, spec, mock_open, PropertyMock, AsyncMock.

Examples 241-250.
"""

import asyncio
from typing import Any
from unittest.mock import AsyncMock, MagicMock, Mock, PropertyMock, call, create_autospec, mock_open, patch

import pytest


# Example 241: Mock return_value and side_effect (list and exception)
def fetch_with_retry(fetch: Any, attempts: int) -> str:
    last_error: Exception | None = None
    for _ in range(attempts):
        try:
            return fetch()
        except ConnectionError as exc:
            last_error = exc
    assert last_error is not None
    raise last_error


def test_241_return_value_and_side_effect() -> None:
    fixed = Mock(return_value="ok")
    assert fixed() == "ok"
    assert fixed() == "ok"  # return_value repeats forever

    # A list in side_effect is consumed one item per call; exception instances are raised.
    flaky = Mock(side_effect=[ConnectionError("down"), ConnectionError("still down"), "recovered"])
    assert fetch_with_retry(flaky, attempts=3) == "recovered"

    always_down = Mock(side_effect=ConnectionError("down"))  # an exception is raised on every call
    with pytest.raises(ConnectionError, match="down"):
        fetch_with_retry(always_down, attempts=2)
    assert always_down.call_count == 2


# Example 242: assert_called_once_with checks the call count and the arguments
def notify(sender: Any, user: str) -> None:
    sender.send(user, subject="Welcome", urgent=False)


def test_242_assert_called_once_with() -> None:
    sender = Mock()
    notify(sender, "ada")
    sender.send.assert_called_once_with("ada", subject="Welcome", urgent=False)
    with pytest.raises(AssertionError):
        sender.send.assert_called_once_with("grace", subject="Welcome", urgent=False)  # wrong args
    notify(sender, "grace")
    with pytest.raises(AssertionError):
        sender.send.assert_called_once()  # now it was called twice


# Example 243: call_args and call_args_list record every call
def publish_all(bus: Any, topics: list[str]) -> None:
    for topic in topics:
        bus.publish(topic, retries=len(topic))


def test_243_call_args() -> None:
    bus = Mock()
    publish_all(bus, ["a", "bcd"])
    assert bus.publish.call_args == call("bcd", retries=3)  # the most recent call
    assert bus.publish.call_args_list == [call("a", retries=1), call("bcd", retries=3)]
    args, kwargs = bus.publish.call_args  # a call object unpacks to (args, kwargs)
    assert args == ("bcd",)
    assert kwargs == {"retries": 3}
    assert bus.publish.call_args_list[0].args == ("a",)


# Example 244: MagicMock supports dunder (magic) methods; plain Mock does not
def summarize(container: Any) -> str:
    return f"{len(container)} items, first={container[0]}"


def test_244_magicmock_dunder() -> None:
    magic = MagicMock()
    magic.__len__.return_value = 3
    magic.__getitem__.side_effect = lambda index: ["x", "y", "z"][index]
    assert summarize(magic) == "3 items, first=x"

    magic.__enter__.return_value = "resource"  # context-manager protocol is configurable too
    with magic as resource:
        assert resource == "resource"
    magic.__exit__.assert_called_once()

    with pytest.raises(TypeError):
        len(Mock())  # Mock has no __len__


# Example 245: patch as a decorator and as a context manager (patch where it is used)
def fetch_price(sku: str) -> float:
    raise RuntimeError("would hit the network")


def shipping_cost(weight_kg: float) -> float:
    raise RuntimeError("would hit the network")


def order_total(sku: str, weight_kg: float) -> float:
    # Both helpers are looked up in this module's globals, which is where we patch them.
    return fetch_price(sku) + shipping_cost(weight_kg)


@patch(f"{__name__}.fetch_price", return_value=10.0)  # decorator: the mock is passed as an argument
def test_245_patch_decorator_and_context_manager(mock_price: MagicMock) -> None:
    with patch(f"{__name__}.shipping_cost") as mock_shipping:  # context manager: undone at block end
        mock_shipping.return_value = 2.5
        assert order_total("sku-1", 3.0) == 12.5
        mock_shipping.assert_called_once_with(3.0)
    mock_price.assert_called_once_with("sku-1")
    with pytest.raises(RuntimeError):
        shipping_cost(1.0)  # the real function is back


# Example 246: create_autospec enforces the real signature
def send_email(to: str, subject: str) -> bool:
    raise RuntimeError("would send a real email")


def test_246_create_autospec() -> None:
    fake_send = create_autospec(send_email, return_value=True)
    assert fake_send("ada@example.com", subject="Hi") is True
    fake_send.assert_called_once_with("ada@example.com", subject="Hi")
    with pytest.raises(TypeError):
        fake_send("only-one-argument")  # a plain Mock would silently accept this


# Example 247: Mock(spec=...) restricts attributes to those of a real class
class Mailer:
    def send(self, to: str) -> bool:
        raise RuntimeError("would send a real email")


def test_247_mock_spec() -> None:
    mailer = Mock(spec=Mailer)
    mailer.send.return_value = True
    assert mailer.send("ada@example.com") is True
    assert isinstance(mailer, Mailer)  # spec makes isinstance checks pass
    with pytest.raises(AttributeError):
        mailer.sned("typo")  # attributes missing on Mailer are not auto-created


# Example 248: mock_open fakes file reading without touching the disk
def first_line(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.readline().strip()


def test_248_mock_open() -> None:
    fake_open = mock_open(read_data="alpha\nbeta\n")
    with patch("builtins.open", fake_open):
        assert first_line("/no/such/file.txt") == "alpha"
    fake_open.assert_called_once_with("/no/such/file.txt", encoding="utf-8")
    fake_open().readline.assert_called_once()  # the handle returned by open(...)


# Example 249: PropertyMock replaces a property on a class
class Sensor:
    @property
    def reading(self) -> float:
        raise RuntimeError("needs hardware")

    def describe(self) -> str:
        return f"reading={self.reading:.1f}"


def test_249_property_mock() -> None:
    with patch.object(Sensor, "reading", new_callable=PropertyMock, return_value=21.55) as reading:
        assert Sensor().describe() == "reading=21.6"
        reading.assert_called_once_with()  # property access is recorded as a call with no arguments
    with pytest.raises(RuntimeError):
        Sensor().reading  # noqa: B018  # restored to the real property


# Example 250: AsyncMock for awaitables, driven by asyncio.run
async def load_user(client: Any, user_id: int) -> str:
    record = await client.get(user_id)
    return record["name"].title()


def test_250_async_mock() -> None:
    client = Mock()
    client.get = AsyncMock(return_value={"name": "ada lovelace"})
    assert asyncio.run(load_user(client, 7)) == "Ada Lovelace"
    client.get.assert_awaited_once_with(7)  # assert_awaited_* checks the coroutine was awaited
    assert client.get.await_count == 1
