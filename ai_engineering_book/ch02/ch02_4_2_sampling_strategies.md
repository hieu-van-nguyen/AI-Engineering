# 2.4.2 Sampling Strategies

[Book index](../../ai_engineering_book.md) · [Sampling](ch02_4_sampling.md) · Previous: [Sampling Fundamentals](ch02_4_1_sampling_fundamentals.md) · Next: [Test Time Compute](ch02_4_3_test_time_compute.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know the common decoding controls (temperature, top-k, top-p, stopping) and how to choose settings for a task.

## Temperature

Temperature rescales the logits before softmax.

- **Low temperature** makes the distribution sharper: the top tokens dominate, so outputs are more focused and repeatable.
- **High temperature** flattens the distribution: unlikely tokens become more likely, so outputs are more varied and more error-prone.
- **Temperature near zero** behaves like greedy decoding. Many APIs treat zero specially.

Rules of thumb:

| Task | Typical setting |
|------|-----------------|
| Extraction, classification, structured output, factual Q&A | Low |
| Summarization, general assistance | Low to moderate |
| Brainstorming, creative writing | Moderate to high |

Check each provider's documentation: allowed ranges and defaults differ, and some reasoning-oriented models restrict or ignore sampling settings.

## Top-k

Keep only the **k most probable tokens**, renormalize, and sample among them. It cuts off the long tail of unlikely tokens. A fixed k can be too strict when many tokens are plausible, or too loose when one clearly dominates.

## Top-p (nucleus sampling)

Keep the **smallest set of tokens whose probabilities add up to p**, then sample among them. The set size adapts: small when the model is confident, larger when it is uncertain. Top-p is usually used instead of, or together with, temperature; changing one of them at a time is easier to reason about.

## Other controls

- **Repetition, frequency, and presence penalties** discourage repeated words or topics.
- **Logit bias** raises or lowers the chance of specific tokens, for example to ban or favor a word.
- **Stop sequences** end generation when a string appears, which is useful for delimiting formats.
- **Maximum output tokens** caps cost and length.
- **Seed** options, where offered, aim for repeatability but do not guarantee identical results.

## Choosing and testing settings

1. Start with provider defaults for your task type.
2. Change one parameter at a time.
3. Judge by your evaluation set, not by a few examples; run each setting several times because results vary.
4. Record the chosen values with the prompt version.

## Common mistakes

- Setting temperature high for tasks that need accuracy.
- Changing temperature and top-p together, then not knowing which mattered.
- Assuming temperature zero guarantees identical outputs (see [The Probabilistic Nature of AI](ch02_4_5_the_probabilistic_nature_of_ai.md)).
- Setting a max-token limit too low and getting truncated output.

## Takeaways

- Temperature controls sharpness; top-k and top-p trim the unlikely tail.
- Match randomness to the task and verify with evaluations.
- Stop sequences and token limits control where output ends.

## Self-check questions

1. What does raising the temperature do to the probability distribution?
2. How does top-p differ from top-k?
3. Why change only one sampling parameter at a time?

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): compare outputs at different temperatures.
- [Day 11: Prompting basics](../../days/day8_day14/day11.md): run variants at a fixed temperature for fair comparison.

Next: [Test Time Compute](ch02_4_3_test_time_compute.md)
