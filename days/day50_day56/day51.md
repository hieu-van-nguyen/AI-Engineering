# Day 51: Review

[Roadmap](../../README.md) · Previous: [Day 50](day50.md) · Next: [Day 52](day52.md)

**Focus:** Review
**Time box:** ~1–2 hrs (review day)
**Deliverable:** `notes/transformers.md` with diagram

## Goal

Consolidate Week 7 by reading the original transformer paper and explaining it clearly.

## Checklist

### Read (~40 min)

- [ ] Read *Attention Is All You Need* (search for the paper); first pass for the architecture figure, second pass for the equations; list unclear parts.
- [ ] Compare the paper's design with what you built (post-norm vs pre-norm, positional encoding, encoder-decoder vs decoder-only).

### Explain (~30 min)

- [ ] Explain the architecture aloud to a colleague or a rubber duck for 5 minutes without notes; record yourself or write down what you stumbled on.
- [ ] Write `notes/transformers.md` with a diagram, the forward pass in numbered steps, parameter-count reasoning, and why attention cost grows with sequence length squared.

### Week 7 wrap-up (~25 min)

- [ ] Create `notes/week7.md`: what you built Days 45–50, key learnings, 10 flashcards, open questions.
- [ ] Clean up `m2-ml-dl/` and make sure `uv run pytest -q` passes.
- [ ] Tick Days 45–51 in `notes/progress.md`.

## Definition of Done

- [ ] `notes/transformers.md` has a diagram and a step-by-step forward pass.
- [ ] You explained the architecture without notes.
- [ ] `notes/week7.md` written and code tests pass.

## Gotchas

- Do not memorize the paper; be able to derive the shapes.

Next: [Day 52: Hugging Face basics](day52.md)
