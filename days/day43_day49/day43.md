# Day 43: Debugging training

[Roadmap](../../README.md) · Previous: [Day 42](../day36_day42/day42.md) · Next: [Day 44](day44.md)

**Focus:** Debugging training
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/debug-training.md` checklist

## Goal

Build a repeatable checklist for finding out why a model is not learning, and practice it on deliberately broken code.

## Checklist

### Learn the checks (~25 min)

- [ ] Read Karpathy's *A Recipe for Training Neural Networks* (search for it) and note 8 of its steps in `notes/debug-training.md`.

### Break things on purpose (~50 min)

In `m2-ml-dl/day43_debugging.ipynb`, take your working MNIST loop and inject one bug at a time, then diagnose each using only the checks:

- [ ] Overfit a single batch: the loss should reach about zero; confirm it does on the working code.
- [ ] Bug 1: labels shuffled relative to inputs. Bug 2: missing `zero_grad`. Bug 3: softmax applied before `CrossEntropyLoss`. Bug 4: learning rate far too high. Bug 5: wrong input normalization.
- [ ] For each bug, record the symptom (loss curve shape, accuracy) and which check found it.

### Instrument (~25 min)

- [ ] Add helpers: print shapes at each layer, per-layer gradient norms, fraction of dead ReLUs, parameter update-to-weight ratio, and initial loss versus the expected `ln(num_classes)`.

### Write the checklist (~15 min)

- [ ] Finalize `notes/debug-training.md` as an ordered checklist (data → shapes → loss at init → overfit one batch → gradients → learning rate → regularization) with the symptom each step catches.

## Definition of Done

- [ ] Five injected bugs each diagnosed and documented.
- [ ] Helpers for shapes, gradient norms, and initial loss exist.
- [ ] `notes/debug-training.md` is a usable ordered checklist.

## Gotchas

- Debug the data before the model; most "model bugs" are data bugs.

Next: [Day 44: Review](day44.md)
