# Day 42: Training mechanics

[Roadmap](../../README.md) · Previous: [Day 41](day41.md) · Next: [Day 43](../day43_day49/day43.md)

**Focus:** Training mechanics
**Time box:** ~1.5–2 hrs
**Deliverable:** experiment table with 6 runs

## Goal

Learn what the main training knobs do by changing one at a time and recording results.

## Checklist

### Setup (~15 min)

- [ ] Reuse the Day 41 MNIST (or Fashion-MNIST, which is harder) code; wrap training in a function `run(config) -> metrics` that logs train/validation loss and accuracy per epoch.
- [ ] Fix the seed, the epochs (e.g., 10), and the baseline config; record the baseline run first.

### Six experiments (~65 min)

Change one thing each time and record the effect in `m2-ml-dl/experiments.md` (columns: run, change, train acc, val acc, val loss, time):

- [ ] Learning rate: 0.0001, 0.001, 0.01, 0.1 (plot loss curves; note divergence or slow learning).
- [ ] Batch size: 16, 128, 1024 (note the effect on speed and noise).
- [ ] Optimizer: SGD vs SGD with momentum vs Adam/AdamW.
- [ ] Weight decay: 0 vs 1e-4 vs 1e-2.
- [ ] Dropout: 0, 0.2, 0.5 in the hidden layers.
- [ ] Normalization or init: add `BatchNorm`/`LayerNorm`, or compare default vs Kaiming init.

### Interpret (~25 min)

- [ ] Plot train vs validation curves for the best and worst runs and label overfitting, underfitting, or instability.
- [ ] Write 5 rules of thumb you now believe, each backed by a row in the table.
- [ ] Journal entry.

## Definition of Done

- [ ] Experiment table has at least 6 runs, each changing one thing, with plots for two of them.
- [ ] Five evidence-backed rules of thumb written.
- [ ] You can explain the effect of learning rate on a loss curve.

## Gotchas

- Changing two things at once makes results uninterpretable.
- One seed per run is noisy; repeat the most interesting comparison with 3 seeds.

Next: [Day 43: Debugging training](../day43_day49/day43.md)
