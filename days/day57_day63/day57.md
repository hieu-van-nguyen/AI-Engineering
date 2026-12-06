# Day 57: Local inference

[Roadmap](../../README.md) · Previous: [Day 56](../day50_day56/day56.md) · Next: [Day 58](day58.md)

**Focus:** Local inference
**Time box:** ~1.5–2 hrs
**Deliverable:** script comparing local vs API latency/quality

## Goal

Run a small open model locally and compare it with an API model on latency, cost, and quality.

## Checklist

### Setup (~25 min)

- [ ] Install a local runtime your company approves (Ollama or llama.cpp) using the vendor's official installer package or your company's software center; no `curl | sh` installs and no `brew` on the corporate network.
- [ ] Pull one small open-weight model whose license permits your use, from an approved source.
- [ ] Confirm it answers a prompt from the command line and via its local HTTP API.

### Quantization basics (~25 min)

- [ ] In `notes/quantization.md`, explain 16-bit vs 8-bit vs 4-bit weights, memory savings, and the typical quality trade-off; compute memory for your model at each precision.

### Comparison script (~50 min)

- [ ] Write `m2-ml-dl/local_vs_api.py` that sends the same 20 prompts (use your Project 1 eval tickets) to the local model and an API model using your `llm_client.py` interface.
- [ ] Record per prompt: latency, tokens per second, and output; score with your Project 1 labels.
- [ ] Produce a table: quality, p50/p95 latency, cost per 1,000 requests (API) vs hardware time (local).
- [ ] Try two quantization levels if available and compare.

## Definition of Done

- [ ] Local model runs and is reachable via a local API.
- [ ] Comparison table covers quality, latency, and cost with the date.
- [ ] Quantization notes include the memory math.

## Gotchas

- Bind local servers to `127.0.0.1` only.
- Laptop benchmarks do not predict server performance; say so in the write-up.

Next: [Day 58: When to fine-tune](day58.md)
