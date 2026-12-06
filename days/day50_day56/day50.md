# Day 50: Training the GPT

[Roadmap](../../README.md) · Previous: [Day 49](../day43_day49/day49.md) · Next: [Day 51](day51.md)

**Focus:** Training the GPT
**Time box:** ~1.5–2 hrs
**Deliverable:** generated samples + loss curve in `notes/`

## Goal

Improve the model with deliberate hyperparameter changes and learn to read loss curves and samples.

## Checklist

### Plan experiments (~15 min)

- [ ] List what you can vary: context length, embedding size, layers, heads, dropout, learning rate and schedule, batch size, steps.
- [ ] Create `notes/gpt-experiments.md` with columns: run, change, params, train loss, val loss, time, sample quality.

### Run experiments (~60 min)

- [ ] Run at least 5 configurations, changing one thing at a time (include a learning-rate warmup + cosine decay run, and a bigger model run if hardware allows).
- [ ] Track runs with a simple CSV or a tool such as Weights & Biases or MLflow if your company approves it.
- [ ] Record validation loss and the gap to training loss to spot overfitting.

### Generate and inspect (~25 min)

- [ ] Generate with different temperatures (0.5, 1.0, 1.5) and top-k; save samples to `notes/`.
- [ ] Plot the best run's loss curve (`notes/loss_curve.png`) and compare it with the worst.
- [ ] Write 5 takeaways connecting what you saw to Day 42's training rules.

## Definition of Done

- [ ] At least 5 recorded runs with loss values and one saved loss curve.
- [ ] Generated samples at three temperatures in `notes/`.
- [ ] Written takeaways.

## Gotchas

- Lower training loss with higher validation loss is memorization, not progress.

Next: [Day 51: Review](day51.md)
