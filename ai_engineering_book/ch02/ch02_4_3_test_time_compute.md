# 2.4.3 Test Time Compute

[Book index](../../ai_engineering_book.md) · [Sampling](ch02_4_sampling.md) · Previous: [Sampling Strategies](ch02_4_2_sampling_strategies.md) · Next: [Structured Outputs](ch02_4_4_structured_outputs.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how spending more computation at inference time can improve answer quality, and the trade-offs.

## The idea

Instead of making a model bigger or training it longer, give it **more work per question** when answering. This is called **test-time compute** (or inference-time compute). Hard problems often benefit from trying several approaches, checking results, or thinking in more steps.

## Main techniques

### 1. Generate several answers and pick the best

- **Best-of-N:** sample N responses, score them, return the highest scoring one.
- **Majority vote (self-consistency):** sample several reasoning paths and choose the most common final answer. Works for tasks with a single checkable answer.
- **Selection methods:** a reward model, a separate judge model, a heuristic, or a test suite scores the candidates.

### 2. Let the model reason longer

- **Chain-of-thought prompting:** ask for step-by-step reasoning before the final answer.
- **Reasoning ("thinking") models:** trained, often with reinforcement learning against checkable rewards, to produce long internal reasoning before answering. Providers usually expose a setting for how much thinking to allow; check current documentation.

### 3. Search and revise

- **Self-critique and revision:** the model drafts, critiques, and improves.
- **Tree or beam-style search:** explore several partial solutions and keep the promising ones, guided by a scoring function.
- **Tool use inside the loop:** run code, call a calculator, or query a database to verify steps.

## Parallel vs sequential

| Style | Example | Trade-off |
|-------|---------|-----------|
| Parallel | Sample N answers at once | Latency stays similar; cost grows with N |
| Sequential | Longer reasoning, then revise | Latency and cost grow; later steps can build on earlier ones |

## The role of verification

These methods work best when you can **tell good answers from bad ones**: unit tests for code, exact answers for math, rules for formats, or a reliable judge. Without a good verifier, extra samples add cost without clear gain, and a flawed judge can select confident wrong answers.

## Trade-offs and limits

- **Cost and latency rise.** More tokens, more calls, slower responses.
- **Diminishing returns.** Gains flatten after some amount of extra compute, and depend on the task.
- **Not always helpful.** Simple lookups and tasks where the model lacks knowledge do not improve much.
- **Overthinking.** Long reasoning can sometimes talk the model out of a correct answer.
- **Budgeting.** Decide the maximum spend per request and set limits.

## When to use it

- High-stakes or hard tasks where accuracy matters more than speed.
- Tasks with a cheap, reliable check.
- Offline or batch jobs where latency is not critical.

Avoid it for interactive features that must feel instant, unless you can run the extra work in parallel or in the background.

## Takeaways

- More compute at inference time (more samples, longer reasoning, search) can raise accuracy.
- The payoff depends on having a good way to score or verify candidate answers.
- It trades cost and latency for quality; measure before adopting.

## Self-check questions

1. Describe best-of-N and what it needs to work.
2. Why does majority voting suit math but not open-ended writing?
3. Give two risks of using long reasoning on every request.

## Hands-on tie-in with this roadmap

- [Day 12: Reasoning prompts](../../days/day8_day14/day12.md): A/B step-by-step reasoning on 10 questions and record tokens and latency.

Next: [Structured Outputs](ch02_4_4_structured_outputs.md)
