# Day 49: nanoGPT

[Roadmap](../../README.md) · Previous: [Day 48](day48.md) · Next: [Day 50](../day50_day56/day50.md)

**Focus:** nanoGPT
**Time box:** ~2–3 hrs
**Deliverable:** small GPT training on Tiny Shakespeare

## Goal

Follow Karpathy's GPT walkthrough to train a small character-level GPT on Tiny Shakespeare, reusing the pieces you built.

## Checklist

### Follow along (~90 min)

- [ ] Watch *Let's build GPT: from scratch, in code, spelled out* in segments; type the code yourself in `m2-ml-dl/nanogpt/`, do not copy-paste.
- [ ] Download Tiny Shakespeare (a public-domain text) into `data/`; build the character vocabulary and train/validation split.
- [ ] Implement batching (`get_batch`), a `GPT` module using your blocks from Day 48, and the training loop with periodic validation loss.

### First training run (~40 min)

- [ ] Train a small configuration (a few million parameters at most, adjust to your hardware) for a fixed number of steps; log train and validation loss.
- [ ] Generate 500 characters from the model before and after training.
- [ ] Save a checkpoint and the config.

### Reflect (~15 min)

- [ ] Write 5 lines in `notes/nanogpt.md` on what surprised you, the parameter count, and the loss you reached.

## Definition of Done

- [ ] GPT code in `nanogpt/` is typed by you and runs end to end.
- [ ] Loss curves and before/after samples saved; checkpoint reloads.

## Gotchas

- Check the device (CPU-only is fine with a tiny config); if a run is slow, shrink the model rather than waiting hours.

Next: [Day 50: Training the GPT](../day50_day56/day50.md)
