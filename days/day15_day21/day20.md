# Day 20: Testing LLM Code

[Roadmap](../../README.md) · Previous: [Day 19](day19.md) · Next: [Day 21](day21.md)

**Focus:** Testing LLM code
**Time box:** ~1.5–2 hrs
**Deliverable:** test suite for the tool-calling assistant

## Goal

Create a fast, deterministic, offline test suite for the tool-calling assistant, so you can refactor with confidence and catch regressions without spending tokens.

## Rules for this suite

- **No test may call a real API or the network.** Use fakes.
- Tests must be deterministic and run in seconds.
- Real-model checks (evals) are separate and come in Week 4.

## Checklist

### 1. Test strategy (~15 min)

- [ ] In `notes/testing-llm-code.md`, write the test pyramid for LLM apps: unit tests for pure code (tools, parsers, loaders), contract tests with a fake model, golden/snapshot tests for recorded outputs, and (later) evals against a real model.
- [ ] List what is deterministic in your assistant (tools, dispatcher, validation, prompt rendering) versus non-deterministic (model output).

### 2. Build a fake model (~25 min)

Create `m1-foundations/tests/fakes.py`:

- [ ] `FakeLLM` that returns a scripted sequence of responses (text, tool request, multiple tool requests, malformed tool args, error).
- [ ] It records the messages it received so tests can assert on what was sent.
- [ ] Inject it into the loop via the same interface as the real client (dependency injection, no monkeypatching globals if you can avoid it).

### 3. Unit tests (~35 min)

In `m1-foundations/tests/test_tools.py` and `test_tool_loop.py`:

- [ ] Tools: `calculate` correct results, rejects unsafe input (e.g., `__import__('os')`), division by zero handled; `lookup_order` found/not found; `search_docs` ranking on a fixture corpus.
- [ ] Dispatcher: unknown tool rejected, invalid args rejected, exception converted to error result, timeout handled.
- [ ] Loop: single tool call then final answer; parallel tool calls matched to the right IDs; iteration cap enforced; tool-call cap enforced; no-tool direct answer.
- [ ] Prompt loader: reuse Day 19 tests.
- [ ] Use `pytest.mark.parametrize` for at least 2 test groups.

### 4. Golden and snapshot tests (~25 min)

- [ ] Golden test: store 3 recorded transcripts (from Days 17–18) as fixtures in `tests/golden/`; replay them through `FakeLLM` and assert the loop produces the same tool-call sequence and final result.
- [ ] Snapshot test: render each prompt template with fixed inputs and compare to stored snapshots (a simple file compare, or the `syrupy` library). Changing a prompt then requires an explicit snapshot update, which makes prompt changes visible in PRs.
- [ ] Document how to update snapshots in `tests/README.md`.

### 5. Run and measure (~15 min)

- [ ] `uv run pytest -q` passes in under ~10 seconds, with the network disabled (e.g., turn off Wi-Fi, or use a `pytest-socket` style block).
- [ ] `uv add --dev pytest-cov`, then `uv run pytest --cov=m1-foundations`; record coverage for the tools and loop modules (aim for 80%+ on those).
- [ ] Journal entry.

## Definition of Done

- [ ] Test suite covering tools, dispatcher, loop, prompts.
- [ ] Golden replay test and prompt snapshot test exist and pass.
- [ ] Suite runs offline and fast; coverage recorded.
- [ ] `tests/README.md` explains how to run tests and update snapshots.

## Gotchas

- Mocks only prove your code handles scripted responses; they don't prove the real model behaves. That's what evals are for.
- Don't snapshot model outputs that vary run to run; snapshot only deterministic things (rendered prompts, parsed results).

Next: [Day 21: Review](day21.md)
