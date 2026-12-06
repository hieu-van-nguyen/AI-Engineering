# Day 55: Fine-tune a classifier

[Roadmap](../../README.md) · Previous: [Day 54](day54.md) · Next: [Day 56](day56.md)

**Focus:** Fine-tune a classifier
**Time box:** ~2 hrs
**Deliverable:** eval report vs zero-shot LLM baseline

## Goal

Fine-tune a small encoder model for text classification and compare it with a zero-shot LLM baseline using a proper evaluation.

## Checklist

### Data and baselines (~30 min)

- [ ] Pick a public text classification dataset (for example a news-topic or sentiment set); record license in the notebook.
- [ ] Use a small subset (e.g., 2,000 train / 500 validation / 500 test) so it runs on a laptop.
- [ ] Baselines: majority class, TF-IDF + logistic regression, and a zero-shot LLM via your Day 13 client (5 prompt-only attempts on 100 test rows).

### Fine-tune (~50 min)

- [ ] In `m2-ml-dl/day55_finetune.ipynb`, load a DistilBERT-class model with `AutoModelForSequenceClassification`; tokenize with truncation and dynamic padding.
- [ ] Train with the `Trainer` or a hand-written loop for 2–3 epochs; log loss and accuracy per epoch.
- [ ] Evaluate once on the test set: accuracy, macro-F1, and per-class confusion matrix.

### Report (~25 min)

- [ ] Write `eval_report.md`: table of all four systems with accuracy, macro-F1, cost, latency, and training time; two error examples.
- [ ] Note when you would pick each system.

## Definition of Done

- [ ] Fine-tuned classifier trained and evaluated once on the test set.
- [ ] Table compares majority, TF-IDF, fine-tuned encoder, and zero-shot LLM.
- [ ] Report includes cost, latency, and a recommendation.

## Gotchas

- Fine-tuning on a few thousand examples is cheap; check whether a TF-IDF baseline is already good enough.
- Keep the test set for the final comparison only.

Next: [Day 56: PEFT/LoRA](day56.md)
