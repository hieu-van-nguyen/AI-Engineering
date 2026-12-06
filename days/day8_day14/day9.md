# Day 9: First API Call

[Roadmap](../../README.md) · Previous: [Day 8](day8.md) · Next: [Day 10](day10.md)

**Focus:** First API call
**Time box:** ~1.5–2 hrs
**Deliverable:** script comparing two providers on the same prompt

## Goal

Make real calls to two providers, read the response structure, and compare output, latency, and token usage.

## Notes before you start

- Check the current provider docs for SDK install commands, model names, and response fields. Don't copy model IDs from old tutorials.
- If your company requires an approved gateway or key process, use it. Keys come from `.env` (see Day 1); never hardcode them.

## Checklist

### 1. Setup (~15 min)

- [ ] Install the official SDKs: `uv add anthropic openai python-dotenv`.
- [ ] Confirm keys load (Day 1 check) and spend limits are set.
- [ ] Create `m1-foundations/compare_providers.py`.
- [ ] Put model names in constants or env vars (`ANTHROPIC_MODEL`, `OPENAI_MODEL`) so they are easy to change.

### 2. One call per provider (~35 min)

- [ ] Anthropic: send a single user message with a system prompt; print the text, `stop_reason`, and input/output token counts.
- [ ] OpenAI: send the same message and system prompt; print the text, `finish_reason`, and prompt/completion token counts.
- [ ] Note differences in how each API shapes the request (system prompt location, `max_tokens` requirement, response structure) in `notes/api-differences.md`.
- [ ] Set `max_tokens` explicitly and `temperature=0` for both.

### 3. Comparison script (~40 min)

- [ ] Take the prompt from the command line (`argparse`) or a `prompts.txt` file.
- [ ] Run the prompt against both providers and measure wall-clock latency with `time.perf_counter()`.
- [ ] Print a compact table: provider, model, latency (s), input tokens, output tokens, first 100 chars of output.
- [ ] Add rough cost estimates from the current published per-token prices (put prices in constants with a "verified on <date>" comment).
- [ ] Handle a missing key gracefully (skip that provider with a clear message).

### 4. Try 3 prompts (~15 min)

- [ ] Run 3 different prompts: factual question, summarization of a paragraph, and a small code task.
- [ ] Save outputs in `m1-foundations/outputs/day9.md` and write 3 bullets comparing the providers.

### 5. Wrap-up (~10 min)

- [ ] Confirm `.env` is not staged: `git status`.
- [ ] Journal entry (including any API errors you hit).

## Definition of Done

- [ ] Script runs both providers on the same prompt and prints the comparison table.
- [ ] Token usage and latency shown for each.
- [ ] `notes/api-differences.md` lists at least 4 differences.
- [ ] No keys in code, output files, or Git.

## Gotchas

- Don't print raw request headers or keys in logs.
- Keep prompts non-sensitive; don't send company-confidential data to external APIs unless explicitly approved.

Next: [Day 10: Tokenization](day10.md)
