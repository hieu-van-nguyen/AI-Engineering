# Day 44: Review

[Roadmap](../../README.md) · Previous: [Day 43](day43.md) · Next: [Day 45](day45.md)

**Focus:** Review
**Time box:** ~1–2 hrs (review day)
**Deliverable:** `notes/week6.md` + clean code in `m2-ml-dl/`

## Goal

Prove you can write a two-layer MLP and its training loop from memory, then consolidate Week 6.

## Checklist

### Rebuild without notes (~40 min)

- [ ] In a new file `m2-ml-dl/mlp_from_memory.py`, close your notes and implement a 2-layer MLP in PyTorch plus the training and evaluation loop on MNIST.
- [ ] Time yourself; record where you got stuck.
- [ ] Compare with your earlier code and list the differences and mistakes.

### Clean up (~25 min)

- [ ] Move good code into `m2-ml-dl/` with a short README per subfolder (micrograd, mnist, experiments).
- [ ] Run `uv run ruff check .` and `uv run pytest -q`; fix problems.

### Week 6 notes (~25 min)

- [ ] Create `notes/week6.md`: what you built Days 38–43, 5 key learnings, the three experiments that taught you the most, flashcards (10), open questions.
- [ ] Self-check: explain backprop on a tiny graph, name five training knobs, and name the first three debugging checks.
- [ ] Tick Days 38–44 in `notes/progress.md`.

## Definition of Done

- [ ] 2-layer MLP and loop written from memory and run.
- [ ] `m2-ml-dl/` is tidy with READMEs, lint, and tests passing.
- [ ] `notes/week6.md` written.

## Gotchas

- If you could not write it from memory, repeat it tomorrow rather than moving on.

Next: [Day 45: Embeddings](day45.md)
