# 2.4.1 Sampling Fundamentals

[Book index](../../ai_engineering_book.md) · [Sampling](ch02_4_sampling.md) · Previous: [Sampling](ch02_4_sampling.md) · Next: [Sampling Strategies](ch02_4_2_sampling_strategies.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how a model's raw scores become a chosen token, and the difference between always taking the top choice and sampling.

## From scores to probabilities

At each step the model's final layer produces one number per vocabulary token, called a **logit**. A **softmax** function converts logits into probabilities that sum to one.

```
logits  ->  softmax  ->  probabilities over the vocabulary  ->  choose one token
```

Example (illustrative): after "The sky is", the model might assign most probability to "blue", some to "clear" or "falling", and tiny amounts to everything else.

## Two basic ways to choose

| Method | How it chooses | Result |
|--------|----------------|--------|
| **Greedy** | Always the single most probable token | Deterministic in principle, repetitive, can miss better overall sequences |
| **Sampling** | Draw a token at random according to the probabilities | Varied, more natural, less predictable |

Because each choice depends on previous choices, small differences early can lead to very different responses.

## Why not always pick the top token?

- Natural language has many valid continuations; always taking the top one can produce dull or looping text.
- The locally most likely token does not always lead to the best complete answer.
- Variety is useful for brainstorming, writing, and generating multiple candidates.

But more randomness also increases the chance of errors, so the amount of randomness is tuned to the task.

## Useful outputs besides text

- **Logprobs:** some APIs return the probabilities (log-probabilities) of chosen or top alternative tokens. They help gauge model confidence, rank options in classification, and debug.
- **Stop conditions:** generation ends on an end-of-sequence token, a maximum token limit, or a stop sequence you define.
- **Token limits:** if the maximum output length is too small, the response is cut off mid-thought; set it deliberately.

## Where the probabilities come from, and what they mean

Token probabilities reflect patterns learned in training and shaped by post-training. They are not guarantees of truth: a fluent, high-probability answer can still be false. After post-training, probabilities are often poorly calibrated, so treat logprobs as a signal, not as a measure of correctness.

## Takeaways

- Models produce a probability distribution over tokens; sampling picks from it, one token at a time.
- Greedy decoding is predictable but dull; sampling adds variety and risk.
- Logprobs, stop conditions, and token limits are practical controls.

## Self-check questions

1. What is a logit, and what does softmax do with it?
2. Why can greedy decoding give worse overall answers than sampling?
3. Give one practical use of logprobs.

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): what an LLM predicts at each step; temperature experiment.
- [Day 9: First API call](../../days/day8_day14/day9.md): set `max_tokens` and inspect stop reasons.

Next: [Sampling Strategies](ch02_4_2_sampling_strategies.md)
