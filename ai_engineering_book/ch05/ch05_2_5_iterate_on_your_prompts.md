# 5.2.5 Iterate on Your Prompts

[Book index](../../ai_engineering_book.md) · [Best practices](ch05_2_prompt_engineering_best_practices.md) · Previous: [Give the Model Time to Think](ch05_2_4_give_the_model_time_to_think.md) · Next: [Evaluate Prompt Engineering Tools](ch05_2_6_evaluate_prompt_engineering_tools.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Improve prompts through controlled experiments instead of guesses, and know when to stop.

## The principle

Prompts rarely work best on the first try. Prompt engineering is an **experimental loop**: change something, measure, keep what helps. The measuring part relies on the evaluation pipeline from [Chapter 4](../ch04/ch04_3_design_your_evaluation_pipeline.md); this note covers the prompting-specific loop.

## The loop

```
1. Baseline: run the current prompt on the evaluation set; record scores.
2. Inspect failures: read the worst outputs; find the pattern.
3. Hypothesize: what would fix this pattern?
4. Change ONE thing; re-run on the same data and settings.
5. Compare against the baseline (with noise in mind); keep or revert.
6. Log the experiment; repeat.
```

## Rules for good experiments

- **Change one variable at a time** (an instruction, an example, the order, the delimiter, the model), or you will not know what mattered.
- **Fix everything else:** same data, same sampling settings, same model version.
- **Use a representative evaluation set**, not three cherry-picked examples.
- **Repeat runs** when outputs vary, and treat small differences as noise unless confirmed (see the bootstrap idea in [Step 3](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)).
- **Keep a held-out set** you do not tune on, to detect overfitting of the prompt to your development examples.
- **Record what you tried** and the result, including failures; it prevents repeating dead ends.

## Reading failures

Categorize failed outputs. Typical causes and fixes:

| Failure pattern | Likely fix |
|-----------------|------------|
| Wrong format | Clearer format spec, example output, structured output enforcement |
| Ignores a rule | Move the rule, simplify, state it positively, add a check step |
| Hallucinated facts | Add context, require citations, allow "unknown" |
| Misses edge cases | Add targeted few-shot examples, clarify definitions |
| Inconsistent results | Lower temperature, tighten instructions, add examples |
| Too long or too short | Explicit length limits and examples |
| Wrong reasoning on hard cases | Add reasoning step or decompose |

## Things to try (as hypotheses)

- Reword for clarity or move instructions.
- Add, remove, reorder, or swap few-shot examples.
- Add a role or an explicit audience.
- Change delimiters and structure.
- Split into steps.
- Add a verification or self-check step.
- Test different models; prompts tuned for one may not transfer.

## Know when to stop

- You meet the **thresholds** in your evaluation guideline.
- Further changes produce gains **within noise**.
- Remaining errors need a different lever: **retrieval**, **tools**, **finetuning**, or a better model.

## Beware overfitting the prompt

If you keep adding special cases for the exact examples you test on, scores rise while real-world performance does not. Guard against this with a held-out set and fresh production samples.

## Takeaways

- Treat prompting as controlled experiments: baseline, hypothesis, one change, measure.
- Read failures to find patterns; log every experiment.
- Stop when thresholds are met or gains vanish into noise.

## Self-check questions

1. Why change only one thing per experiment?
2. How can you tell whether a prompt change is a real improvement or noise?
3. What are two signs that prompting alone is no longer enough?

## Hands-on tie-in with this roadmap

- [Day 26: Iterate](../../days/day22_day28/day26.md): change one thing at a time and record each experiment.
- [Day 11: Prompting basics](../../days/day8_day14/day11.md): a results table across prompt variants.

Next: [Evaluate Prompt Engineering Tools](ch05_2_6_evaluate_prompt_engineering_tools.md)
