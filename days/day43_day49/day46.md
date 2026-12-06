# Day 46: Language modeling

[Roadmap](../../README.md) · Previous: [Day 45](day45.md) · Next: [Day 47](day47.md)

**Focus:** Language modeling
**Time box:** ~1.5–2 hrs
**Deliverable:** character-level bigram generator

## Goal

Understand language modeling as next-token prediction by building a character-level bigram model.

## Checklist

### Watch and plan (~35 min)

- [ ] Watch Karpathy's *The spelled-out intro to language modeling: building makemore* (search for it); notes in `notes/language-modeling.md`.
- [ ] Write: what a language model outputs (a distribution over the next token), what the training loss is, and what perplexity measures (Day 33).

### Count-based bigram (~30 min)

- [ ] In `m2-ml-dl/day46_bigram.ipynb`, load a list of names or any short text file (public domain only).
- [ ] Build character vocabulary and a bigram count matrix; normalize to probabilities.
- [ ] Sample 20 outputs; compute average negative log-likelihood on a held-out split.

### Neural bigram (~30 min)

- [ ] Re-implement the same model as a single linear layer with softmax trained by gradient descent in PyTorch.
- [ ] Show the loss converges to approximately the count-based value; explain why.
- [ ] Add smoothing to the count model and compare held-out loss.

### Wrap-up (~10 min)

- [ ] Write a short comparison table (count-based vs neural: loss, samples) and 3 sentences on what a bigram cannot capture.

## Definition of Done

- [ ] Count-based and neural bigram models both produce samples and report held-out loss.
- [ ] You can explain why more context makes the problem harder and motivates deeper models.

## Gotchas

- Always evaluate on text the model has not seen; training loss alone tells you little.

Next: [Day 47: Attention](day47.md)
