# Day 17: Tool Calling Basics

[Roadmap](../../README.md) · Previous: [Day 16](day16.md) · Next: [Day 18](day18.md)

**Focus:** Tool calling basics
**Time box:** ~1.5–2 hrs
**Deliverable:** LLM that calls a weather/calculator tool correctly

## Goal

Understand the tool-calling loop: the model requests a tool, your code runs it, and you send the result back for the final answer. This is the core of agents.

## Notes before you start

- Tool-calling request/response shapes differ by provider. Read the current docs for your provider rather than copying signatures from tutorials.
- The model never executes anything. Your code does, so you own validation and safety.
- Use a **fake/stubbed weather function** (hardcoded data) so no extra API or key is needed.

## Checklist

### 1. Read (~20 min)

- [ ] Read your provider's tool-use docs: how tools are described (name, description, JSON schema), how a tool request appears in the response, how results are returned.
- [ ] In `notes/tool-calling.md`, draw the message sequence: user → assistant (tool request) → tool result → assistant (final).

### 2. Define tools (~25 min)

Create `m1-foundations/tools/basic_tools.py`:

- [ ] `get_weather(city: str, unit: Literal["c","f"] = "c") -> dict` returning canned data for 3–4 cities and a clear error for unknown cities.
- [ ] `calculate(expression: str) -> float` supporting `+ - * / ( )` only. **Do not use `eval`**; parse safely (e.g., `ast` with a whitelist of node types).
- [ ] Generate each tool's JSON schema from a pydantic model of its arguments (`model_json_schema()`), and write clear descriptions, because the model relies on them.

### 3. Build the loop (~40 min)

Create `m1-foundations/tools/tool_loop.py`:

- [ ] Send the user message plus tool definitions.
- [ ] If the response contains a tool request: parse the tool name and arguments, validate arguments with pydantic, run the function, and send back the result in the format your provider expects.
- [ ] Repeat until the model returns a final text answer, with a hard cap of 5 iterations.
- [ ] Return a typed result: final text, list of tool calls made (name, args, result), and token usage.
- [ ] Print each step so you can see the conversation.

### 4. Test scenarios (~20 min)

Run and record the transcript for each:

- [ ] "What's the weather in <known city>?" → one tool call.
- [ ] "What is (17 * 23) + 4?" → calculator call.
- [ ] "Is it warmer in <city A> or <city B>?" → two weather calls.
- [ ] "What's the capital of France?" → no tool call.
- [ ] "What's the weather in Atlantis?" → tool returns an error; model should respond sensibly.
- [ ] Save transcripts in `m1-foundations/tools/transcripts/day17.md`.

### 5. Wrap-up (~10 min)

- [ ] Journal entry: what surprised you about how the model chose (or didn't choose) tools.

## Definition of Done

- [ ] Two tools with pydantic-derived schemas and clear descriptions.
- [ ] Loop works end to end, with an iteration cap.
- [ ] All 5 scenarios behave sensibly; transcripts saved.
- [ ] `calculate` does not use `eval`.

## Gotchas

- Always validate model-provided arguments before executing; treat them as untrusted input.
- Return errors from tools as results the model can read, not as crashes.

Next: [Day 18: Multi-tool calling](day18.md)
