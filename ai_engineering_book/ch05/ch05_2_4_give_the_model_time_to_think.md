# 5.2.4 Give the Model Time to Think

[Book index](../../ai_engineering_book.md) · [Best practices](ch05_2_prompt_engineering_best_practices.md) · Previous: [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md) · Next: [Iterate on Your Prompts](ch05_2_5_iterate_on_your_prompts.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn how prompting the model to reason before answering can improve results, and the prompt-level techniques involved. The inference-time compute view (sampling many answers, search, reasoning models) is covered in [Test Time Compute](../ch02/ch02_4_3_test_time_compute.md); this note focuses on prompting.

## The principle

A model produces one token at a time, and each token is computed from the text so far. If the answer must come first, the model has little "room" to work out hard problems. **Letting it write out intermediate steps first** gives later tokens something to build on, which often improves accuracy on multi-step problems.

## Chain-of-thought (CoT) prompting

Ask the model to reason step by step before giving the final answer.

- **Zero-shot CoT:** add an instruction such as "Think through the problem step by step, then give the final answer on a last line starting with `ANSWER:`."
- **Few-shot CoT:** show examples that include worked reasoning, not just final answers.
- **Structured reasoning:** ask for specific steps (identify facts, list options, evaluate, decide).

Make the final answer **easy to parse** (a labeled last line, or a separate field) so the reasoning text does not break your pipeline.

## Related techniques

| Technique | Idea |
|-----------|------|
| **Self-critique** | Ask the model to review and correct its draft |
| **Self-consistency** | Sample several reasoning paths and take the most common answer |
| **Plan then execute** | Ask for a plan first, then carry it out step by step |
| **Verification step** | Ask the model (or another call) to check the answer against the question and sources |
| **Reasoning-mode settings** | Some models offer an extended thinking setting with a budget; check current provider documentation |

For models trained to reason internally, explicit "think step by step" prompts may add little or even interfere. Test on your task rather than assuming.

## When it helps and when it hurts

| Helps | Hurts or wastes effort |
|-------|------------------------|
| Math, logic, multi-step planning, code reasoning | Simple lookups and short factual answers |
| Tasks with several constraints to juggle | Latency-sensitive features |
| Hard classification needing justification | Cases where longer text adds distraction or errors |
| Debugging why an answer is wrong (visible reasoning) | Tight token budgets |

Costs: **more output tokens** (money and time). Evaluate accuracy gain against cost on your evaluation set (see [Cost and Latency](../ch04/ch04_1_4_cost_and_latency.md)).

## Cautions

- Visible reasoning is **not a guaranteed explanation** of how the model reached its answer; it can be inconsistent with the final answer. Judge the answer, not just the story.
- Reasoning text can contain **sensitive information** or errors; decide whether to show it to users.
- Longer reasoning can sometimes talk the model into a wrong answer. Measure.

## Practical recipe

1. Start with a direct-answer prompt and measure accuracy.
2. Add "think step by step, then give the final answer on a last line".
3. Compare accuracy, tokens, and latency on the same test set.
4. Keep the reasoning version only where the gain justifies the cost.

## Takeaways

- Giving the model room to reason can raise accuracy on multi-step tasks.
- Keep the final answer parseable, and measure cost against benefit.
- Reasoning-trained models may not need explicit prompts; test.

## Self-check questions

1. Why can writing intermediate steps improve answers for a one-token-at-a-time model?
2. Give two situations where chain-of-thought is a poor choice.
3. How would you make a step-by-step response easy to parse?

## Hands-on tie-in with this roadmap

- [Day 12: Reasoning prompts](../../days/day8_day14/day12.md): A/B on 10 reasoning questions comparing accuracy, tokens, and latency.

Next: [Iterate on Your Prompts](ch05_2_5_iterate_on_your_prompts.md)
