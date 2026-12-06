# Day 48: Transformer block

[Roadmap](../../README.md) · Previous: [Day 47](day47.md) · Next: [Day 49](day49.md)

**Focus:** Transformer block
**Time box:** ~1.5–2 hrs
**Deliverable:** one transformer block with unit tests

## Goal

Assemble a full transformer block from attention, MLP, residual connections, and normalization, with tests.

## Checklist

### Components (~50 min)

- [ ] In `m2-ml-dl/transformer.py`, extend your Day 47 attention to multi-head (project, split into heads, attend in parallel, concatenate, output projection).
- [ ] Add a position-wise MLP (`d_model → 4·d_model → d_model` with GELU).
- [ ] Add LayerNorm and residual connections using the pre-norm layout; write why pre-norm trains more stably.
- [ ] Add positional information: learned positional embeddings (and optionally sinusoidal) added to token embeddings.

### Tests (~35 min)

- [ ] Shape test: `(B, T, d_model)` in, same shape out.
- [ ] Causality test: modifying token `t+k` does not change outputs at positions up to `t`.
- [ ] Gradient test: all parameters receive nonzero gradients after one backward pass.
- [ ] Parameter count: compute and compare with a hand formula.
- [ ] Overfit test: the block plus a head can overfit a tiny batch (loss near zero).

### Notes (~15 min)

- [ ] Draw the block diagram in `notes/transformers.md` and label tensor shapes at each step.

## Definition of Done

- [ ] One transformer block with multi-head attention, MLP, residuals, LayerNorm, and positions passes five tests.
- [ ] Block diagram with shapes saved.

## Gotchas

- Residual connections require matching shapes; most shape bugs are in head split/merge.

Next: [Day 49: nanoGPT](day49.md)
