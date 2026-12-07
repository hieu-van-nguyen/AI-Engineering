# 5.2.1 Write Clear and Explicit Instructions

[Book index](../../ai_engineering_book.md) · [Best practices](ch05_2_prompt_engineering_best_practices.md) · Previous: [Prompt Engineering Best Practices](ch05_2_prompt_engineering_best_practices.md) · Next: [Provide Sufficient Context](ch05_2_2_provide_sufficient_context.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Remove ambiguity from your instructions so the model does what you mean, not what it guesses.

## The principle

A model cannot read your mind. If the prompt leaves choices open, the model fills them with its own defaults, and results vary. A good test: could a capable new colleague, given only this text, produce the output you want? If not, add detail.

## Techniques

### State the task and the goal
Say what to do and why the result is used. "Summarize this ticket" is weaker than "Summarize this ticket in two sentences for an on-call engineer who needs to decide severity."

### Specify the audience and role
Name who the output is for and, if helpful, the perspective the model should take (for example, a reviewer, a tutor, a technical writer).

### Define the output format exactly
- Length: "at most 3 bullets", "under 80 words".
- Structure: JSON with named fields, a table with given columns, headings in a given order.
- Style: tone, reading level, language.
- Include an **example of the desired output** for formats that are hard to describe.
- For machine-readable output, combine the prompt with enforcement and validation (see [Structured Outputs](../ch02/ch02_4_4_structured_outputs.md)).

### Say what to do, not only what to avoid
Positive instructions ("answer in plain text") tend to work better than long lists of prohibitions. When you need a prohibition, be specific about the behavior and what to do instead.

### Define terms and criteria
If a word is ambiguous ("urgent", "relevant", "good"), give a definition, thresholds, or examples.

### Handle the unexpected
Tell the model what to do when input is missing, off-topic, ambiguous, or unsafe: ask a clarifying question, answer "unknown", or follow a fallback format.

### Use structure
Numbered steps for ordered tasks, labeled sections, and delimiters for inputs make long prompts readable for both the model and humans.

### Put critical constraints where they will be seen
Repeat key constraints at the end of a long prompt, and keep each instruction to one idea.

### Match the language of the instruction to the task
Be direct and concrete; avoid hedges like "maybe try to" when you mean "do".

## Before and after

| Vague | Explicit |
|-------|----------|
| "Make this better." | "Rewrite this paragraph for a general audience at about an 8th-grade reading level. Keep it under 100 words. Preserve all numbers." |
| "Extract the info." | "Extract `name`, `date` (ISO 8601), and `amount` (number) from the text. If a field is missing, use null. Return only JSON." |
| "Be concise." | "Answer in one sentence of at most 25 words." |

## Common pitfalls

- **Contradictory instructions** ("be brief" and "explain every step in detail").
- **Overloaded prompts** with many unrelated tasks (see [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md)).
- **Implicit assumptions** the model cannot know.
- **Relying on emphasis alone** (capital letters, repeated warnings) instead of clear logic.

## Takeaways

- Specify task, audience, format, definitions, and fallbacks explicitly.
- Prefer positive, concrete instructions and show target outputs for tricky formats.
- Test clarity by asking whether a newcomer could do the task from the text alone.

## Self-check questions

1. Rewrite "Summarize this" into an explicit instruction.
2. Why define ambiguous terms inside the prompt?
3. What should a prompt say about missing or off-topic input?

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md): move from a bare instruction (V1) to an explicit format (V4) and compare accuracy.
- [Day 15: Structured output](../../days/day15_day21/day15.md): explicit schemas and validation.

Next: [Provide Sufficient Context](ch05_2_2_provide_sufficient_context.md)
