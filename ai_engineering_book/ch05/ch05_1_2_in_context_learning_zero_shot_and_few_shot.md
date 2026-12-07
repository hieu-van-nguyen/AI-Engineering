# 5.1.2 In-Context Learning: Zero-Shot and Few-Shot

[Book index](../../ai_engineering_book.md) · [Introduction to prompting](ch05_1_introduction_to_prompting.md) · Previous: [Prompt Structure](ch05_1_1_prompt_structure.md) · Next: [System Prompt and User Prompt](ch05_1_3_system_prompt_and_user_prompt.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how a model learns a task from the prompt alone, and when to use zero-shot or few-shot prompting.

## In-context learning

**In-context learning** means teaching the model a task through the content of the prompt, without changing its weights. The model infers the pattern from the instructions and examples you provide and applies it to the new input. It was a key discovery with large language models: one general model can be steered to many tasks just by what you put in front of it.

The learning is **temporary**: it exists only for that request. If you want the behavior to persist without repeating examples, you would need finetuning.

## Zero-shot prompting

The prompt contains **instructions only**, with no examples.

```text
Translate the following sentence to French: "Where is the station?"
```

- **Pros:** short, cheap, simple.
- **Cons:** the model must guess the exact format and conventions you want.
- **Works well when** the task is common and clearly described, and the model is strong.

## Few-shot prompting

The prompt includes **a handful of examples** (the "shots") of inputs with desired outputs, followed by the new input.

```text
Review: "The battery died in a day."      Sentiment: negative
Review: "Fast delivery and great fit."    Sentiment: positive
Review: "It works, nothing special."      Sentiment: neutral
Review: "{new_review}"                    Sentiment:
```

- **Pros:** shows the format, tone, and edge cases concretely; often improves consistency, especially for unusual formats or domain conventions.
- **Cons:** more tokens (higher cost and latency); results depend on which examples you pick and in what order.

Terms: **one-shot** means a single example; **few-shot** means several; **many-shot** means a large number, which long context windows make possible.

## How to choose examples

- **Representative:** match the inputs you expect.
- **Diverse:** cover different categories, lengths, and edge cases, not several near-duplicates.
- **Correct:** wrong examples teach wrong behavior.
- **Consistent format:** the same layout and labels throughout.
- **Balanced labels:** avoid a skew that biases the model toward one answer.
- **Include hard or borderline cases** where the right behavior is subtle.
- **Keep them out of your test set** to avoid leakage.

Test whether **order** matters; ordering can change results, so evaluate more than one ordering for important prompts.

## How many examples?

There is no fixed number. Start with zero, then add examples one at a time and measure. Gains often flatten after a few. Stop when improvement is within noise on your evaluation set (see [Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)). Remember that each example costs tokens on every call.

## Dynamic examples

Instead of fixed examples, **select examples per request**: retrieve the most similar labeled examples for the current input. This can improve accuracy while keeping the prompt short, at the cost of extra infrastructure.

## When prompting alone is not enough

If many examples are needed on every call, or accuracy still falls short, consider finetuning on those examples, which moves the cost from every request to a one-time training step.

## Takeaways

- In-context learning steers the model through the prompt, temporarily.
- Zero-shot is cheapest; few-shot adds clarity and consistency at a token cost.
- Pick diverse, correct, consistent examples, and measure the effect.

## Self-check questions

1. What is the difference between zero-shot and few-shot prompting?
2. Why should few-shot examples not come from your test set?
3. When would you consider finetuning instead of more examples?

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md): variant V5 adds three few-shot examples; measure its effect.

Next: [System Prompt and User Prompt](ch05_1_3_system_prompt_and_user_prompt.md)
