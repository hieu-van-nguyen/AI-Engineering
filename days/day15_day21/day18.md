# Day 18: Multi-Tool Calling

[Roadmap](../../README.md) · Previous: [Day 17](day17.md) · Next: [Day 19](day19.md)

**Focus:** Multi-tool calling
**Time box:** ~1.5–2 hrs
**Deliverable:** assistant with 3 tools (search, calc, DB lookup)

## Goal

Extend the Day 17 loop to an assistant with several tools, handle parallel tool requests and tool failures, and learn what makes tools easy or hard for a model to use.

## Notes before you start

- Keep everything local and synthetic: search over a small local document set, and a local SQLite file for the DB lookup. No real company data or external services.
- Check your provider's docs on parallel tool calls; behavior and result formatting differ.

## Checklist

### 1. Design the tools (~25 min)

- [ ] `search_docs(query: str, top_k: int = 3)`: keyword search over ~10 small markdown/text files in `m1-foundations/tools/corpus/` (simple scoring is fine, no embeddings yet).
- [ ] `calculate(expression: str)`: reuse from Day 17.
- [ ] `lookup_order(order_id: str)`: query a local SQLite file `m1-foundations/tools/orders.db` (create it with a script `make_db.py`, 10–15 synthetic orders, parameterized SQL only, read-only access).
- [ ] Write each tool's description to say when to use it AND when not to. Note the names and descriptions in `notes/tool-calling.md`.

### 2. Registry and dispatcher (~30 min)

Create `m1-foundations/tools/registry.py`:

- [ ] A registry mapping tool name → (pydantic arg model, function, description).
- [ ] A `dispatch(name, raw_args)` function that: rejects unknown tools, validates args, runs the function with a timeout, and converts exceptions into error results (`{"error": "..."}`) the model can read.
- [ ] Generate the tool definitions list for the API from the registry (no duplicated schemas).

### 3. Update the loop for parallel calls (~30 min)

- [ ] Handle responses with multiple tool requests in one turn: run them (concurrently with `asyncio.gather` if you like, or sequentially) and return all results correctly matched to their request IDs.
- [ ] Keep the iteration cap and add a per-run tool-call cap (e.g., 8).
- [ ] Log each call: tool, args, duration, success/error.

### 4. Test scenarios (~25 min)

- [ ] "What's order <id>'s status?" → DB lookup.
- [ ] "Find the doc about <topic> and summarize it." → search.
- [ ] "Look up orders <id1> and <id2> and compute the total" → parallel DB lookups, then calculator.
- [ ] Unknown order ID → tool error; the model should say it couldn't find it, not invent data.
- [ ] Tool timeout or exception (inject a failure) → graceful answer.
- [ ] Ambiguous request that needs no tool → no tool call.
- [ ] Save transcripts to `m1-foundations/tools/transcripts/day18.md`.

### 5. Wrap-up (~10 min)

- [ ] Write 3 observations on tool-description quality: which wording made the model choose wrongly, and what fixed it.
- [ ] Journal entry.

## Definition of Done

- [ ] Assistant with 3 tools via a shared registry.
- [ ] Parallel tool requests handled; errors surfaced to the model.
- [ ] SQL uses parameters, read-only access, and synthetic data.
- [ ] Transcripts for the 6 scenarios saved.

## Gotchas

- Never build SQL by string concatenation from model output.
- Cap tool output size (truncate long results) so the context doesn't balloon.

Next: [Day 19: Prompt management](day19.md)
