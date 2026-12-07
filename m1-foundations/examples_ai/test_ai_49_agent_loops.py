"""Agent loop patterns: ReAct, step budgets, state machines, memory, planning, reflection, replay.

AI Examples 481-490.

Run with: pytest m1-foundations/examples_ai/test_ai_49_agent_loops.py -q
"""

import json
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass, field
from enum import Enum, auto
from typing import Any

import pytest

Message = dict[str, str]


class ScriptedModel:
    """Fake model that replays a fixed list of replies; raises if asked for more."""

    def __init__(self, replies: list[str]) -> None:
        self._replies: Iterator[str] = iter(replies)
        self.calls = 0

    def __call__(self, messages: list[Message]) -> str:
        self.calls += 1
        try:
            return next(self._replies)
        except StopIteration:
            raise AssertionError("script exhausted") from None


def parse_action(reply: str) -> tuple[str, str]:
    """Parse 'Action: tool[arg]' or 'Final: text' into (kind, payload)."""
    if reply.startswith("Final:"):
        return "final", reply.removeprefix("Final:").strip()
    name, _, rest = reply.removeprefix("Action:").strip().partition("[")
    return name, rest.removesuffix("]")


TOOLS: dict[str, Callable[[str], str]] = {
    "square": lambda s: str(int(s) ** 2),
    "upper": lambda s: s.upper(),
}


# AI Example 481: ReAct-style loop with a scripted fake model
def react_loop(model: Callable[[list[Message]], str], question: str, max_steps: int = 5) -> str:
    messages: list[Message] = [{"role": "user", "content": question}]
    for _ in range(max_steps):
        reply = model(messages)
        messages.append({"role": "assistant", "content": reply})
        kind, payload = parse_action(reply)
        if kind == "final":
            return payload
        observation = TOOLS[kind](payload)  # act, then feed the result back (the "observe" step)
        messages.append({"role": "user", "content": f"Observation: {observation}"})
    raise RuntimeError("no final answer")


def test_481_react_loop_scripted_model() -> None:
    model = ScriptedModel(["Action: square[7]", "Action: upper[done]", "Final: 49 and DONE"])
    assert react_loop(model, "What is 7 squared?") == "49 and DONE"
    assert model.calls == 3


# AI Example 482: Step budget stops runaway loops
def test_482_max_steps_budget() -> None:
    # A model that never decides to finish: without a budget this would loop forever
    class Forever:
        calls = 0

        def __call__(self, messages: list[Message]) -> str:
            self.calls += 1
            return "Action: upper[again]"

    model = Forever()
    with pytest.raises(RuntimeError, match="no final answer"):
        react_loop(model, "loop", max_steps=4)
    assert model.calls == 4  # exactly the budget: bounded cost, bounded latency


# AI Example 483: Finite state machine with Enum states and transitions
class State(Enum):
    PLAN = auto()
    ACT = auto()
    OBSERVE = auto()
    DONE = auto()


TRANSITIONS: dict[State, set[State]] = {
    State.PLAN: {State.ACT},
    State.ACT: {State.OBSERVE},
    State.OBSERVE: {State.ACT, State.DONE},  # loop back for another tool call, or finish
    State.DONE: set(),
}


class AgentFSM:
    def __init__(self) -> None:
        self.state = State.PLAN
        self.history: list[State] = [State.PLAN]

    def go(self, new: State) -> None:
        if new not in TRANSITIONS[self.state]:
            raise ValueError(f"illegal transition {self.state.name} -> {new.name}")
        self.state = new
        self.history.append(new)


def test_483_enum_state_machine() -> None:
    fsm = AgentFSM()
    for s in [State.ACT, State.OBSERVE, State.ACT, State.OBSERVE, State.DONE]:
        fsm.go(s)
    assert fsm.state is State.DONE
    assert len(fsm.history) == 6
    with pytest.raises(ValueError, match="DONE -> ACT"):
        fsm.go(State.ACT)  # terminal state accepts nothing
    with pytest.raises(ValueError, match="PLAN -> DONE"):
        AgentFSM().go(State.DONE)  # cannot skip the work


# AI Example 484: Memory as a message list with trimming
def trim_messages(messages: list[Message], max_messages: int) -> list[Message]:
    """Keep the system prompt (if any) plus the most recent messages."""
    if len(messages) <= max_messages:
        return list(messages)
    system = [m for m in messages[:1] if m["role"] == "system"]
    keep = max_messages - len(system)
    return system + messages[-keep:]


def test_484_memory_trimming() -> None:
    history: list[Message] = [{"role": "system", "content": "be brief"}]
    for i in range(6):
        history.append({"role": "user" if i % 2 == 0 else "assistant", "content": f"m{i}"})
    trimmed = trim_messages(history, max_messages=4)
    assert [m["content"] for m in trimmed] == ["be brief", "m3", "m4", "m5"]
    assert len(history) == 7  # original untouched; trimming returns a new list
    assert trim_messages(history[:3], 4) == history[:3]  # under budget -> unchanged


# AI Example 485: Stop conditions
@dataclass
class StopConfig:
    max_steps: int = 10
    stop_phrase: str = "DONE"
    max_chars: int = 200


def stop_reason(cfg: StopConfig, step: int, last_reply: str, total_chars: int) -> str | None:
    """Return why the loop should stop, or None to continue. Order = priority."""
    if cfg.stop_phrase in last_reply:
        return "stop_phrase"
    if total_chars > cfg.max_chars:
        return "char_budget"
    if step >= cfg.max_steps:
        return "max_steps"
    return None


@pytest.mark.parametrize(
    ("step", "reply", "chars", "expected"),
    [
        (1, "thinking", 10, None),
        (1, "all DONE", 10, "stop_phrase"),
        (1, "thinking", 500, "char_budget"),
        (10, "thinking", 10, "max_steps"),
        (10, "DONE", 500, "stop_phrase"),  # the phrase wins over the budgets
    ],
)
def test_485_stop_conditions(step: int, reply: str, chars: int, expected: str | None) -> None:
    assert stop_reason(StopConfig(), step, reply, chars) == expected


# AI Example 486: Observation appended to history
def apply_tool(history: list[Message], tool: str, arg: str) -> list[Message]:
    """Run a tool and append the observation, so the model sees it on the next turn."""
    observation = TOOLS[tool](arg)
    return [*history, {"role": "user", "content": f"Observation: {observation}"}]


def test_486_observation_appended_to_history() -> None:
    history: list[Message] = [{"role": "user", "content": "square 12"}]
    new_history = apply_tool(history, "square", "12")
    assert len(history) == 1  # input not mutated
    assert new_history[-1] == {"role": "user", "content": "Observation: 144"}
    # Seen by the model on the next call:
    seen: list[list[Message]] = []

    def model(messages: list[Message]) -> str:
        seen.append(list(messages))
        return "Final: ok"

    model(new_history)
    assert seen[0][-1]["content"].endswith("144")


# AI Example 487: Planner produces a task list consumed in order
def fake_planner(goal: str) -> list[str]:
    return [f"search {goal}", f"summarise {goal}", "write answer"]


def execute_plan(plan: list[str], run_task: Callable[[str], str]) -> list[str]:
    queue = list(plan)
    results: list[str] = []
    while queue:
        task = queue.pop(0)  # strictly in order; a real agent might re-plan between pops
        results.append(run_task(task))
    return results


def test_487_planner_task_list_in_order() -> None:
    plan = fake_planner("rag")
    executed: list[str] = []
    results = execute_plan(plan, lambda t: executed.append(t) or f"done:{t}")
    assert executed == plan
    assert results == ["done:search rag", "done:summarise rag", "done:write answer"]
    assert execute_plan([], lambda t: t) == []


# AI Example 488: Reflection retry on a failed validator
def generate_with_reflection(
    model: Callable[[list[Message]], str],
    validator: Callable[[str], str | None],
    max_attempts: int = 3,
) -> tuple[str, int]:
    """Ask, validate, and on failure feed the critique back. Returns (answer, attempts)."""
    messages: list[Message] = [{"role": "user", "content": "Return JSON with key 'answer'."}]
    for attempt in range(1, max_attempts + 1):
        reply = model(messages)
        error = validator(reply)
        if error is None:
            return reply, attempt
        messages += [
            {"role": "assistant", "content": reply},
            {"role": "user", "content": f"Invalid: {error}. Try again."},
        ]
    raise ValueError("validation failed after retries")


def json_answer_validator(reply: str) -> str | None:
    try:
        data = json.loads(reply)
    except json.JSONDecodeError:
        return "not valid JSON"
    return None if isinstance(data, dict) and "answer" in data else "missing key 'answer'"


def test_488_reflection_retry() -> None:
    model = ScriptedModel(["Sure! The answer is 4", '{"result": 4}', '{"answer": 4}'])
    reply, attempts = generate_with_reflection(model, json_answer_validator)
    assert (reply, attempts) == ('{"answer": 4}', 3)
    with pytest.raises(ValueError, match="after retries"):
        generate_with_reflection(ScriptedModel(["x", "y"]), json_answer_validator, max_attempts=2)


# AI Example 489: Trace recording of steps in dataclasses
@dataclass(frozen=True)
class Step:
    index: int
    model_reply: str
    tool: str | None
    observation: str | None


@dataclass
class Trace:
    question: str
    steps: list[Step] = field(default_factory=list)
    answer: str | None = None


def traced_react(model: Callable[[list[Message]], str], question: str, max_steps: int = 5) -> Trace:
    trace = Trace(question)
    messages: list[Message] = [{"role": "user", "content": question}]
    for i in range(max_steps):
        reply = model(messages)
        kind, payload = parse_action(reply)
        if kind == "final":
            trace.steps.append(Step(i, reply, None, None))
            trace.answer = payload
            break
        obs = TOOLS[kind](payload)
        trace.steps.append(Step(i, reply, kind, obs))
        messages += [{"role": "assistant", "content": reply}, {"role": "user", "content": obs}]
    return trace


def test_489_trace_recording_dataclasses() -> None:
    trace = traced_react(ScriptedModel(["Action: square[5]", "Final: 25"]), "5^2?")
    assert trace.answer == "25"
    assert [s.tool for s in trace.steps] == ["square", None]
    assert trace.steps[0].observation == "25"
    as_dict: dict[str, Any] = asdict(trace)  # dataclasses -> plain dicts -> JSON for logging
    assert json.loads(json.dumps(as_dict))["steps"][1]["model_reply"] == "Final: 25"
    with pytest.raises(AttributeError):
        trace.steps[0].index = 9  # type: ignore[misc]  # frozen: recorded steps are immutable


# AI Example 490: Deterministic replay of a recorded trace
def replay_model(trace: Trace) -> ScriptedModel:
    """Build a model that returns the recorded replies, removing LLM nondeterminism."""
    return ScriptedModel([s.model_reply for s in trace.steps])


def test_490_deterministic_replay() -> None:
    original = traced_react(
        ScriptedModel(["Action: upper[abc]", "Action: square[3]", "Final: ABC 9"]), "go"
    )
    replayed = traced_react(replay_model(original), "go")
    assert replayed == original  # dataclass equality: every step and the answer match
    # Replaying through a different tool set would reveal a regression in tool code
    assert [s.observation for s in replayed.steps] == ["ABC", "9", None]
