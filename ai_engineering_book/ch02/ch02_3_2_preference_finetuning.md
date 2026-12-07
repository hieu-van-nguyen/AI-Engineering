# 2.3.2 Preference Finetuning

[Book index](../../ai_engineering_book.md) · [Post-training](ch02_3_post_training.md) · Previous: [Supervised Finetuning](ch02_3_1_supervised_finetuning.md) · Next: [Sampling](ch02_4_sampling.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how models are trained to prefer better responses, and the benefits and pitfalls of doing so.

## Why SFT is not enough

SFT shows the model a good answer, but it cannot say how good compared with alternatives, and it gives no direct signal about what to avoid. Writing perfect demonstrations is also hard. It is often easier for a person to **compare two answers and pick the better one** than to write an ideal answer from scratch.

Preference finetuning uses these comparisons to push the model toward responses people favor and away from ones they dislike.

## The data: preference pairs

Each example is a prompt with at least two responses and a label for which is preferred. Preferences can reflect helpfulness, accuracy, harmlessness, tone, or style, depending on the instructions given to annotators.

Sources:

- **Human annotators** comparing model outputs.
- **AI feedback**, where a model compares outputs according to written principles (often called RLAIF).
- **User signals** such as thumbs up/down or choosing a regenerated response, with care for noise and privacy.

Disagreement between annotators is normal; clear guidelines and quality checks matter.

## Main methods

### RLHF (reinforcement learning from human feedback)

1. Train a **reward model** from preference pairs so it scores how good a response is.
2. Use reinforcement learning to update the main model to produce responses that score highly, while a penalty keeps it close to the starting model.

This is powerful but complex: it needs a reward model, an RL loop, and careful tuning.

### DPO and related direct methods

**Direct preference optimization (DPO)** and similar methods train directly on preference pairs, without a separate reward model or RL loop. They are simpler and cheaper, and widely used, especially in open-source finetuning.

### Using a reward model without RL

A reward model can also **rerank** multiple sampled outputs at inference time (best-of-N selection), or filter data for further training.

### Rewards from verifiers

For tasks with checkable answers, such as math or code with tests, a program can score responses automatically. This provides a reward signal that does not need human labels and is used to train reasoning behavior.

## Benefits

- Better helpfulness, tone, and refusal behavior.
- Reduced harmful or low-quality outputs.
- Ability to encode subtle preferences that are hard to demonstrate.

## Pitfalls

- **Reward hacking.** The model learns to exploit quirks of the reward model rather than truly improving.
- **Sycophancy.** Models may agree with users or flatter them because raters liked it.
- **Verbosity and style bias.** Longer, confident, well-formatted answers can win comparisons regardless of correctness.
- **Narrow or biased preferences.** The model reflects the views and guidelines of whoever labeled the data.
- **Cost and instability** of RL-based training.

## What builders should take from this

- Differences in how models refuse, hedge, or format answers mostly originate here.
- If a model is too agreeable or too wordy, system prompts and evaluations can counter it.
- If you collect user feedback, you are collecting preference data that could later improve your model.

## Takeaways

- Preference finetuning optimizes for better-versus-worse using comparison data.
- RLHF uses a reward model and RL; DPO-style methods train directly on pairs; verifiers provide rewards for checkable tasks.
- Watch for reward hacking, sycophancy, and verbosity bias.

## Self-check questions

1. Why is comparing two answers often easier than writing a perfect one?
2. How do RLHF and DPO differ in what they require?
3. Give two side effects preference training can introduce.

## Hands-on tie-in with this roadmap

- [Day 54: Pretraining & alignment](../../days/day50_day56/day54.md): RLHF and DPO at a conceptual level.
- [Day 12: Reasoning prompts](../../days/day8_day14/day12.md): observe reasoning-oriented behavior and its cost.

Next: [Sampling](ch02_4_sampling.md)
