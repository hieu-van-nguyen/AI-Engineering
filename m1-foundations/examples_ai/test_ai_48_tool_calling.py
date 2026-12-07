"""Tool calling for LLM agents: registries, schemas, validation, dispatch, safe calculator.

AI Examples 471-480.

Run with: pytest m1-foundations/examples_ai/test_ai_48_tool_calling.py -q
"""

import ast
import inspect
import json
import operator
import types
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Union, get_args, get_origin

import pytest
from pydantic import BaseModel, ValidationError

ToolFn = Callable[..., Any]


def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


def greet(name: str, excited: bool = False) -> str:
    """Greet someone by name."""
    return f"Hello, {name}{'!' if excited else '.'}"


def divide(a: float, b: float) -> float:
    """Divide a by b."""
    return a / b


# AI Example 471: Tool registry mapping name -> callable
def build_registry(*fns: ToolFn) -> dict[str, ToolFn]:
    return {fn.__name__: fn for fn in fns}


def test_471_tool_registry_dict() -> None:
    registry = build_registry(add, greet)
    assert sorted(registry) == ["add", "greet"]
    assert registry["add"](2, 3) == 5  # the model only ever sends a name + arguments
    assert "divide" not in registry


# AI Example 472: JSON-schema generation from type hints with inspect
_JSON_TYPES: dict[Any, str] = {int: "integer", float: "number", str: "string", bool: "boolean"}


def _json_type(tp: Any) -> dict[str, Any]:
    origin = get_origin(tp)
    if origin is list:
        return {"type": "array", "items": _json_type(get_args(tp)[0])}
    if origin in (Union, types.UnionType):  # X | None -> schema for X (optionality via required)
        non_none = [a for a in get_args(tp) if a is not type(None)]
        return _json_type(non_none[0])
    return {"type": _JSON_TYPES[tp]}


def tool_schema(fn: ToolFn) -> dict[str, Any]:
    """Build an OpenAI/Anthropic-style function schema from a signature and docstring."""
    sig = inspect.signature(fn)
    props: dict[str, Any] = {}
    required: list[str] = []
    for name, param in sig.parameters.items():
        props[name] = _json_type(param.annotation)
        if param.default is inspect.Parameter.empty:
            required.append(name)
    return {
        "name": fn.__name__,
        "description": inspect.getdoc(fn) or "",
        "parameters": {"type": "object", "properties": props, "required": required},
    }


def test_472_json_schema_from_type_hints() -> None:
    assert tool_schema(greet) == {
        "name": "greet",
        "description": "Greet someone by name.",
        "parameters": {
            "type": "object",
            "properties": {"name": {"type": "string"}, "excited": {"type": "boolean"}},
            "required": ["name"],  # `excited` has a default, so it is optional
        },
    }

    def search(query: str, tags: list[str], limit: int | None = None) -> list[str]:
        """Search."""
        return []

    props = tool_schema(search)["parameters"]["properties"]
    assert props["tags"] == {"type": "array", "items": {"type": "string"}}
    assert props["limit"] == {"type": "integer"}


# AI Example 473: Validating tool-call arguments with pydantic
class AddArgs(BaseModel):
    a: int
    b: int


def test_473_pydantic_validates_arguments() -> None:
    args = AddArgs.model_validate({"a": 1, "b": 2})
    assert add(**args.model_dump()) == 3
    with pytest.raises(ValidationError) as exc:
        AddArgs.model_validate({"a": "not a number", "b": 2})
    errors = exc.value.errors()
    assert errors[0]["loc"] == ("a",)  # tells the model exactly which field was wrong
    with pytest.raises(ValidationError):
        AddArgs.model_validate({"a": 1})  # missing field


# AI Example 474: Dispatching a parsed tool call
@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


def parse_tool_call(raw: str) -> ToolCall:
    """Models emit arguments as a JSON *string*; parse into a structured call."""
    data = json.loads(raw)
    return ToolCall(id=data["id"], name=data["name"], arguments=json.loads(data["arguments"]))


def dispatch(registry: dict[str, ToolFn], call: ToolCall) -> Any:
    return registry[call.name](**call.arguments)


def test_474_dispatch_parsed_tool_call() -> None:
    raw = json.dumps({"id": "call_1", "name": "add", "arguments": json.dumps({"a": 4, "b": 5})})
    call = parse_tool_call(raw)
    assert call == ToolCall("call_1", "add", {"a": 4, "b": 5})
    assert dispatch(build_registry(add, greet), call) == 9


# AI Example 475: Unknown tool produces an error result
@dataclass(frozen=True)
class ToolResult:
    call_id: str
    ok: bool
    content: str


def safe_dispatch(registry: dict[str, ToolFn], call: ToolCall) -> ToolResult:
    if call.name not in registry:
        available = ", ".join(sorted(registry))
        return ToolResult(call.id, False, f"Unknown tool '{call.name}'. Available: {available}")
    return ToolResult(call.id, True, str(registry[call.name](**call.arguments)))


def test_475_unknown_tool_error_result() -> None:
    registry = build_registry(add, greet)
    result = safe_dispatch(registry, ToolCall("c1", "delete_database", {}))
    assert not result.ok  # no KeyError escapes: the model gets a chance to self-correct
    assert "Unknown tool 'delete_database'" in result.content
    assert "add, greet" in result.content


# AI Example 476: Tool exceptions captured into an error message
def run_tool(registry: dict[str, ToolFn], call: ToolCall) -> ToolResult:
    try:
        return ToolResult(call.id, True, str(registry[call.name](**call.arguments)))
    except KeyError:
        return ToolResult(call.id, False, f"Unknown tool '{call.name}'")
    except Exception as exc:  # tool bugs must not crash the agent loop
        return ToolResult(call.id, False, f"{type(exc).__name__}: {exc}")


def test_476_tool_exception_captured() -> None:
    registry = build_registry(divide, add)
    ok = run_tool(registry, ToolCall("c1", "divide", {"a": 6, "b": 3}))
    assert (ok.ok, ok.content) == (True, "2.0")
    bad = run_tool(registry, ToolCall("c2", "divide", {"a": 1, "b": 0}))
    assert (bad.ok, bad.content) == (False, "ZeroDivisionError: division by zero")
    wrong_args = run_tool(registry, ToolCall("c3", "add", {"a": 1}))  # TypeError: missing b
    assert not wrong_args.ok
    assert wrong_args.content.startswith("TypeError:")


# AI Example 477: Parallel tool calls processed in order
def run_all(registry: dict[str, ToolFn], calls: list[ToolCall]) -> list[ToolResult]:
    """Models can return several calls in one turn; results must map back by call id."""
    return [run_tool(registry, c) for c in calls]


def test_477_parallel_tool_calls_in_order() -> None:
    registry = build_registry(add, greet)
    calls = [
        ToolCall("a", "add", {"a": 1, "b": 1}),
        ToolCall("b", "nope", {}),
        ToolCall("c", "greet", {"name": "Ada", "excited": True}),
    ]
    results = run_all(registry, calls)
    assert [r.call_id for r in results] == ["a", "b", "c"]
    assert [r.ok for r in results] == [True, False, True]  # one failure does not stop the rest
    assert results[2].content == "Hello, Ada!"


# AI Example 478: Tool result message formatting
def to_tool_message(result: ToolResult) -> dict[str, str]:
    """Format a result as a chat message the model reads on its next turn."""
    content = result.content if result.ok else f"ERROR: {result.content}"
    return {"role": "tool", "tool_call_id": result.call_id, "content": content}


def test_478_tool_result_message_format() -> None:
    assert to_tool_message(ToolResult("c1", True, "42")) == {
        "role": "tool",
        "tool_call_id": "c1",
        "content": "42",
    }
    err = to_tool_message(ToolResult("c2", False, "boom"))
    assert err["content"] == "ERROR: boom"
    assert json.loads(json.dumps(err)) == err  # messages must be JSON-serialisable


# AI Example 479: Argument coercion
class SearchArgs(BaseModel):
    query: str
    limit: int = 10
    exact: bool = False


def test_479_argument_coercion() -> None:
    # LLMs often send numbers/booleans as strings; pydantic's lax mode coerces them
    args = SearchArgs.model_validate({"query": "cats", "limit": "5", "exact": "true"})
    assert args.limit == 5
    assert args.exact is True
    assert SearchArgs.model_validate({"query": "cats"}).limit == 10  # defaults fill gaps
    # Strict mode refuses the same coercion, useful when ambiguity is dangerous
    with pytest.raises(ValidationError):
        SearchArgs.model_validate({"query": "cats", "limit": "5"}, strict=True)
    # Lossy coercions are still rejected even in lax mode
    with pytest.raises(ValidationError):
        SearchArgs.model_validate({"query": "cats", "limit": "5.5"})


# AI Example 480: Calculator tool using ast, never eval
_BIN_OPS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
_UNARY_OPS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_calc(expression: str) -> float:
    """Evaluate +,-,*,/,** over numbers only; any other syntax is rejected."""

    def walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            left, right = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("exponent too large")  # block 9**9**9 style CPU bombs
            return _BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
            return _UNARY_OPS[type(node.op)](walk(node.operand))
        raise ValueError(f"unsupported syntax: {type(node).__name__}")

    return walk(ast.parse(expression, mode="eval"))


def test_480_calculator_tool_with_ast() -> None:
    assert safe_calc("2 + 3 * 4") == 14  # precedence handled by the parser
    assert safe_calc("(1 + 2) ** 2 / 3") == pytest.approx(3.0)
    assert safe_calc("-4 + 10") == 6
    # Untrusted model output must never reach eval(); these are all refused
    for evil in ["__import__('os').system('echo hi')", "open('x')", "[1, 2]", "1 if True else 2", "'a' * 3"]:
        with pytest.raises(ValueError, match="unsupported syntax"):
            safe_calc(evil)
    with pytest.raises(ValueError, match="exponent too large"):
        safe_calc("2 ** 1000")
    with pytest.raises(SyntaxError):
        safe_calc("2 +")
