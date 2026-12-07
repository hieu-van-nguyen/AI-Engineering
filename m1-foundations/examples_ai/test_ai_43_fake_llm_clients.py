"""Fake LLM clients for fast, deterministic, offline tests.

AI Examples 421-430.

Real model calls are slow, flaky, costly and non-deterministic. Code that talks to an LLM
should depend on a tiny interface so tests can inject a fake and assert on what was sent.

Run with: pytest m1-foundations/examples_ai/test_ai_43_fake_llm_clients.py -q
"""

import json
from collections.abc import Callable
from typing import Protocol, runtime_checkable
from unittest.mock import Mock

import pytest


# AI Example 421: A Protocol describes the client interface structurally
@runtime_checkable
class ChatClient(Protocol):
    def complete(self, prompt: str) -> str: ...


class ConstantClient:
    """Does not inherit from ChatClient: matching the method shape is enough."""

    def complete(self, prompt: str) -> str:
        return "constant"


def test_421_protocol_chat_client() -> None:
    client: ChatClient = ConstantClient()
    assert isinstance(client, ChatClient)  # runtime_checkable checks method presence only
    assert client.complete("anything") == "constant"
    assert not isinstance(object(), ChatClient)


# AI Example 422: A scripted fake replays canned replies and records prompts
class ScriptedClient:
    def __init__(self, replies: list[str]) -> None:
        self._replies = list(replies)
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if len(self.prompts) > len(self._replies):
            raise RuntimeError("script exhausted: more calls than scripted replies")
        return self._replies[len(self.prompts) - 1]


def test_422_scripted_fake_records_prompts() -> None:
    fake = ScriptedClient(["first", "second"])
    assert fake.complete("p1") == "first"
    assert fake.complete("p2") == "second"
    assert fake.prompts == ["p1", "p2"]
    with pytest.raises(RuntimeError, match="script exhausted"):
        fake.complete("p3")  # a test that makes an unexpected extra call fails loudly


# AI Example 423: An echo fake reflects the prompt
class EchoClient:
    def complete(self, prompt: str) -> str:
        return f"echo: {prompt}"


def test_423_echo_fake() -> None:
    client = EchoClient()
    assert client.complete("hello") == "echo: hello"
    # Echo is the simplest way to prove a prompt flowed through your code unchanged
    assert client.complete("") == "echo: "


# AI Example 424: A fake that raises on the Nth call simulates a flaky provider
class FailOnNthClient:
    def __init__(self, fail_on: int) -> None:
        self.fail_on = fail_on
        self.calls = 0

    def complete(self, prompt: str) -> str:
        self.calls += 1
        if self.calls == self.fail_on:
            raise TimeoutError(f"simulated timeout on call {self.calls}")
        return "ok"


def test_424_fake_raises_on_nth_call() -> None:
    client = FailOnNthClient(fail_on=3)
    assert client.complete("a") == "ok"
    assert client.complete("b") == "ok"
    with pytest.raises(TimeoutError, match="call 3"):
        client.complete("c")
    assert client.complete("d") == "ok"  # only the Nth call fails; later calls recover
    assert client.calls == 4


# AI Example 425: Dependency injection into a summarizer function
def summarize(client: ChatClient, text: str, max_words: int = 20) -> str:
    prompt = f"Summarize in at most {max_words} words:\n{text}"
    return client.complete(prompt).strip()


def test_425_dependency_injection_summarizer() -> None:
    fake = ScriptedClient(["  A short summary.  \n"])
    result = summarize(fake, "Long article body")
    assert result == "A short summary."  # whitespace from the model is stripped
    # The same function works with any ChatClient: real, fake or mock
    assert summarize(EchoClient(), "x", max_words=5).startswith("echo: Summarize in at most 5")


# AI Example 426: Assert on the recorded prompts, not just the outputs
def summarize_chunks(client: ChatClient, chunks: list[str]) -> str:
    """Map-reduce summarisation: one call per chunk, then one call to combine."""
    partials = [client.complete(f"Summarize: {chunk}") for chunk in chunks]
    return client.complete("Combine:\n" + "\n".join(partials))


def test_426_assert_on_recorded_prompts() -> None:
    fake = ScriptedClient(["s-one", "s-two", "final"])
    assert summarize_chunks(fake, ["alpha", "beta"]) == "final"
    assert len(fake.prompts) == 3  # N chunks + 1 combine call
    assert fake.prompts[0] == "Summarize: alpha"
    assert fake.prompts[1] == "Summarize: beta"
    assert fake.prompts[2] == "Combine:\ns-one\ns-two"  # the partials fed the final prompt


# AI Example 427: Latency is recorded, never slept
class LatencyClient:
    def __init__(self, latency_s: float, reply: str = "ok") -> None:
        self.latency_s = latency_s
        self.reply = reply
        self.simulated_seconds: list[float] = []

    def complete(self, prompt: str) -> str:
        self.simulated_seconds.append(self.latency_s)  # record, do not time.sleep()
        return self.reply


def test_427_latency_recorded_not_slept() -> None:
    client = LatencyClient(latency_s=2.5)
    for prompt in ("a", "b", "c"):
        client.complete(prompt)
    # Tests can assert on "how long this would have taken" with zero wall-clock cost
    assert client.simulated_seconds == [2.5, 2.5, 2.5]
    assert sum(client.simulated_seconds) == pytest.approx(7.5)


# AI Example 428: A fake that returns structured JSON text
class JsonClient:
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = payload

    def complete(self, prompt: str) -> str:
        return json.dumps(self.payload)


def extract_label(client: ChatClient, text: str) -> str:
    raw = client.complete(f'Classify as JSON {{"label": ...}}: {text}')
    return str(json.loads(raw)["label"])


def test_428_fake_returns_structured_json() -> None:
    client = JsonClient({"label": "spam", "score": 0.97})
    assert extract_label(client, "WIN A PRIZE") == "spam"
    # The parsing code is exercised on realistic model output without any model
    with pytest.raises(json.JSONDecodeError):
        extract_label(ScriptedClient(["not json"]), "x")


# AI Example 429: Mock(spec=...) versus a hand-written fake
def test_429_mock_spec_vs_hand_written_fake() -> None:
    mock = Mock(spec=ChatClient)
    mock.complete.return_value = "mocked"
    assert summarize(mock, "text") == "mocked"
    mock.complete.assert_called_once()
    with pytest.raises(AttributeError):
        mock.generate("x")  # spec rejects attributes the interface does not have

    # A spec'd Mock does not check call signatures of its methods...
    mock.complete("too", "many", "args")
    # ...whereas a hand-written fake behaves like real code and fails with TypeError
    with pytest.raises(TypeError):
        EchoClient().complete("too", "many", "args")  # type: ignore[call-arg]
    # Rule of thumb: Mock for "was it called with X"; fakes for behaviour across many calls


# AI Example 430: One contract test run against two implementations
def test_430_contract_against_two_implementations() -> None:
    factories: dict[str, Callable[[], ChatClient]] = {
        "echo": EchoClient,
        "scripted": lambda: ScriptedClient(["r1", "r2", "r3"]),
    }
    for name, make in factories.items():
        client = make()
        assert isinstance(client, ChatClient), name
        for prompt in ("hello", "", "multi\nline"):
            reply = client.complete(prompt)
            # Contract: every ChatClient returns a str for any str prompt
            assert isinstance(reply, str), f"{name} returned {type(reply)}"
    # A real provider adapter would be added to `factories` and held to the same contract
