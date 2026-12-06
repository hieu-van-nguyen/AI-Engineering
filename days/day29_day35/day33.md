# Day 33: Probability & Stats

[Roadmap](../../README.md) · Previous: [Day 32](day32.md) · Next: [Day 34](day34.md)

**Focus:** Probability & stats
**Time box:** ~1.5–2 hrs
**Deliverable:** notes + a simulation notebook

## Goal

Understand the probability ideas behind classification and language models: distributions, expectation, Bayes' rule, entropy, cross-entropy, and KL divergence.

## Checklist

### 1. Read/watch (~35 min)

- [ ] Review a probability primer (e.g., StatQuest videos on probability distributions, Bayes' theorem, and entropy; search for the current versions).
- [ ] Notes in `notes/probability.md`.

### 2. Concepts to explain (~25 min)

In your own words, with a small numeric example each:

- [ ] Random variable, probability distribution, expectation, variance.
- [ ] Normal, Bernoulli, categorical distributions: where each shows up (noise, binary labels, next-token prediction).
- [ ] Conditional probability and Bayes' rule; the base-rate fallacy with a medical-test or spam example.
- [ ] Softmax: turning scores into a probability distribution.
- [ ] Entropy: "average surprise" of a distribution.
- [ ] Cross-entropy: the loss used to train classifiers and LLMs. Why lower is better.
- [ ] KL divergence: distance-like measure between two distributions; why it is not symmetric.
- [ ] Perplexity as `exp(cross-entropy)`: what it means for a language model.

### 3. Simulation notebook (~40 min)

Create `m2-ml-dl/day33_probability.ipynb` with a seeded RNG (`np.random.default_rng(42)`):

- [ ] Sample from a normal distribution; check that the sample mean and variance approach the true values as N grows (plot).
- [ ] Law of large numbers: simulate coin flips and plot the running mean.
- [ ] Bayes: simulate a rare condition (1% prevalence) with a 95%-accurate test; compute the positive predictive value by simulation and by formula; compare.
- [ ] Implement `softmax` with numerical stability (subtract the max) and test that outputs sum to 1.
- [ ] Implement `entropy(p)`, `cross_entropy(p, q)`, and `kl(p, q)` for discrete distributions; check `cross_entropy = entropy + kl`.
- [ ] Show cross-entropy for a classifier: confident-and-right vs confident-and-wrong predictions (the loss explodes for the latter).
- [ ] Compute perplexity for a tiny toy language model's predictions.

### 4. Wrap-up (~15 min)

- [ ] 5 flashcards; journal entry with what clicked and what didn't.

## Definition of Done

- [ ] `notes/probability.md` covers the 8 concepts.
- [ ] Notebook runs with assertions (probabilities sum to 1, `cross_entropy == entropy + kl`).
- [ ] You can explain why cross-entropy is the loss for next-token prediction.

## Gotchas

- Avoid `log(0)`: clip probabilities with a tiny epsilon.
- Seed random simulations so results are reproducible.

Next: [Day 34: ML workflow](day34.md)
