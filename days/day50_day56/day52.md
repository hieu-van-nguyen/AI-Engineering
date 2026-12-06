# Day 52: Hugging Face basics

[Roadmap](../../README.md) · Previous: [Day 51](day51.md) · Next: [Day 53](day53.md)

**Focus:** Hugging Face basics
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook running 3 different task pipelines

## Goal

Learn the Hugging Face ecosystem by running three different tasks through pipelines and then peeking under the hood.

## Checklist

### Setup (~15 min)

- [ ] `uv add transformers datasets` (plus `torch` already installed); use your company's approved package mirror and model-download process.
- [ ] Only download models that your company's policy allows; check licenses on each model card.

### Pipelines (~40 min)

- [ ] In `m2-ml-dl/day52_hf.ipynb`, run three pipelines of different types (for example sentiment classification, summarization, zero-shot classification or token classification) on 5 inputs each.
- [ ] Record per-model parameter count, download size, license, and latency in a table.

### Under the hood (~30 min)

- [ ] For one task, replace the pipeline with explicit steps: tokenizer → model → logits → softmax/argmax; inspect token ids, attention mask, and output shapes.
- [ ] Load a dataset with `datasets` and run the model over 50 rows in a batch.

### Notes (~15 min)

- [ ] Write `notes/huggingface.md`: what the Hub is, what a model card tells you, what the tokenizer and config files do, and caching location.

## Definition of Done

- [ ] Notebook runs three different pipelines with a results table.
- [ ] One task is reproduced manually with tokenizer and model.
- [ ] Model licenses and sizes recorded.

## Gotchas

- Do not load models with `trust_remote_code=True` unless you have reviewed the code.
- Large downloads can fill disk; check sizes first.

Next: [Day 53: Model families](day53.md)
