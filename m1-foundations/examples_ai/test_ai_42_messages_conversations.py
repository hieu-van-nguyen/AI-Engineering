"""Chat messages and conversation history as plain Python data structures.

AI Examples 411-420.

Every chat API (OpenAI, Anthropic, local servers) takes a list of {"role", "content"} dicts.
These examples build a small, typed model of that list: validation, trimming, serialisation.

Run with: pytest m1-foundations/examples_ai/test_ai_42_messages_conversations.py -q
"""

import json
import math
from dataclasses import FrozenInstanceError, dataclass, field, replace
from typing import Literal, get_args

import pytest

type Role = Literal["system", "user", "assistant"]
VALID_ROLES: tuple[str, ...] = get_args(Role.__value__)


# AI Example 411: A frozen dataclass Message(role, content)
@dataclass(frozen=True)
class Message:
    role: str
    content: str

    def __post_init__(self) -> None:
        if self.role not in VALID_ROLES:
            raise ValueError(f"invalid role {self.role!r}; expected one of {VALID_ROLES}")


def test_411_frozen_message_dataclass() -> None:
    msg = Message("user", "Hello")
    assert (msg.role, msg.content) == ("user", "Hello")
    # frozen + eq => hashable and comparable by value: usable in sets and as dict keys
    assert msg == Message(role="user", content="Hello")
    assert len({msg, Message("user", "Hello")}) == 1


# AI Example 412: Conversation uses field(default_factory=list) to avoid shared state
@dataclass
class Conversation:
    system: str | None = None
    messages: list[Message] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.messages.append(Message(role, content))

    def to_dicts(self) -> list[dict[str, str]]:
        """OpenAI-style payload: the system prompt (if any) is the first message."""
        head = [{"role": "system", "content": self.system}] if self.system else []
        return head + [{"role": m.role, "content": m.content} for m in self.messages]


def test_412_conversation_default_factory() -> None:
    a = Conversation()
    b = Conversation()
    a.add("user", "hi")
    assert b.messages == []  # a bare `= []` default would be rejected by dataclasses
    assert a.messages is not b.messages


# AI Example 413: add and to_dicts produce the chat-API shape
def test_413_add_and_to_dicts() -> None:
    conv = Conversation(system="Be brief.")
    conv.add("user", "What is 2+2?")
    conv.add("assistant", "4")
    assert conv.to_dicts() == [
        {"role": "system", "content": "Be brief."},
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "4"},
    ]
    # The result is plain JSON-able data, ready for an HTTP request body
    assert json.loads(json.dumps(conv.to_dicts())) == conv.to_dicts()


# AI Example 414: Role validation rejects typos before they reach the API
@pytest.mark.parametrize("bad_role", ["User", "bot", "", "tool "])
def test_414_role_validation(bad_role: str) -> None:
    with pytest.raises(ValueError, match="invalid role"):
        Message(bad_role, "x")
    conv = Conversation()
    with pytest.raises(ValueError, match="invalid role"):
        conv.add(bad_role, "x")
    assert conv.messages == []  # failed add leaves history untouched


# AI Example 415: Keep the system prompt separate from the messages list
def to_anthropic_payload(conv: Conversation) -> dict[str, object]:
    """Anthropic-style: `system` is a top-level field, `messages` holds only user/assistant."""
    payload: dict[str, object] = {
        "messages": [{"role": m.role, "content": m.content} for m in conv.messages]
    }
    if conv.system:
        payload["system"] = conv.system
    return payload


def test_415_system_prompt_kept_separate() -> None:
    conv = Conversation(system="You are a tutor.")
    conv.add("user", "Explain softmax")
    payload = to_anthropic_payload(conv)
    assert payload["system"] == "You are a tutor."
    assert payload["messages"] == [{"role": "user", "content": "Explain softmax"}]
    # Storing the system prompt outside `messages` means trimming can never drop it by accident
    assert all(m.role != "system" for m in conv.messages)
    assert "system" not in to_anthropic_payload(Conversation())


# AI Example 416: Trim history to a token budget while keeping the system prompt
def estimate_tokens(text: str) -> int:
    """Rough heuristic: ~4 characters per token for English text."""
    return math.ceil(len(text) / 4)


def trim_to_budget(conv: Conversation, budget: int) -> Conversation:
    """Return a new Conversation keeping the system prompt and the newest messages that fit."""
    used = estimate_tokens(conv.system) if conv.system else 0
    kept: list[Message] = []
    for msg in reversed(conv.messages):  # newest first
        cost = estimate_tokens(msg.content)
        if used + cost > budget:
            break
        kept.append(msg)
        used += cost
    return Conversation(system=conv.system, messages=kept[::-1])


def test_416_trim_history_keeps_system_prompt() -> None:
    conv = Conversation(system="x" * 8)  # 2 tokens
    for i in range(5):
        conv.add("user" if i % 2 == 0 else "assistant", f"{i}" * 8)  # 2 tokens each
    trimmed = trim_to_budget(conv, budget=6)  # 2 for system + room for 2 messages
    assert trimmed.system == conv.system
    assert [m.content for m in trimmed.messages] == ["33333333", "44444444"]  # newest survive
    assert len(conv.messages) == 5  # original is not mutated
    # A budget smaller than the system prompt leaves just the system prompt
    assert trim_to_budget(conv, budget=1).messages == []


# AI Example 417: Check that roles alternate user/assistant
def is_alternating(messages: list[Message]) -> bool:
    """Some APIs require strictly alternating roles starting with `user`."""
    expected = "user"
    for msg in messages:
        if msg.role != expected:
            return False
        expected = "assistant" if expected == "user" else "user"
    return True


def test_417_alternating_role_check() -> None:
    good = [Message("user", "a"), Message("assistant", "b"), Message("user", "c")]
    assert is_alternating(good)
    assert is_alternating([])  # vacuously true
    assert not is_alternating([Message("assistant", "b")])  # must start with user
    assert not is_alternating([Message("user", "a"), Message("user", "b")])  # two in a row
    # Trimming from the front can break alternation; a good pipeline re-checks afterwards
    assert not is_alternating(good[1:])


# AI Example 418: Serialise a conversation to JSON and back
def conversation_to_json(conv: Conversation) -> str:
    return json.dumps({"system": conv.system, "messages": conv.to_dicts()[1 if conv.system else 0 :]})


def conversation_from_json(text: str) -> Conversation:
    data = json.loads(text)
    conv = Conversation(system=data["system"])
    for item in data["messages"]:
        conv.add(item["role"], item["content"])
    return conv


def test_418_json_round_trip() -> None:
    conv = Conversation(system="Be terse.")
    conv.add("user", "Héllo, “quotes” and \n newlines")
    conv.add("assistant", "ok")
    restored = conversation_from_json(conversation_to_json(conv))
    assert restored == conv  # dataclass eq compares system and messages
    assert restored is not conv
    # No system prompt survives as None
    assert conversation_from_json(conversation_to_json(Conversation())).system is None


# AI Example 419: A token-estimate heuristic (chars / 4, rounded up)
def test_419_token_estimate_heuristic() -> None:
    assert estimate_tokens("") == 0
    assert estimate_tokens("a") == 1  # rounds up: any text costs at least one token
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("abcde") == 2
    # Monotonic in length, so longer history never looks cheaper
    lengths = [estimate_tokens("x" * n) for n in range(0, 40)]
    assert lengths == sorted(lengths)
    # It is only a heuristic: real tokenizers differ, so leave headroom in your budget


# AI Example 420: Immutability errors via FrozenInstanceError
def test_420_frozen_instance_error() -> None:
    msg = Message("user", "original")
    with pytest.raises(FrozenInstanceError):
        msg.content = "tampered"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        del msg.role
    assert msg.content == "original"
    # FrozenInstanceError subclasses AttributeError, so generic handlers still catch it
    assert issubclass(FrozenInstanceError, AttributeError)
    # To "edit", build a new message; history entries stay trustworthy
    edited = replace(msg, content="edited")
    assert (msg.content, edited.content) == ("original", "edited")
