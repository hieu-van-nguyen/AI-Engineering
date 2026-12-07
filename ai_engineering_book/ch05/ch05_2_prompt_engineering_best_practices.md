# 5.2 Prompt Engineering Best Practices

[Book index](../../ai_engineering_book.md) · Previous: [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md) · Next: [Write Clear and Explicit Instructions](ch05_2_1_write_clear_and_explicit_instructions.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Prompt engineering guidance from different providers converges on a small set of habits. Model providers publish their own prompt guides (for example, the Anthropic prompt engineering guide and the OpenAI prompting guide; check the current versions). The specific tricks change as models improve, but these habits hold up.

## The seven practices

| # | Practice | In one line |
|---|----------|-------------|
| 1 | [Write Clear and Explicit Instructions](ch05_2_1_write_clear_and_explicit_instructions.md) | Say exactly what you want, in what form, for whom |
| 2 | [Provide Sufficient Context](ch05_2_2_provide_sufficient_context.md) | Give the model what it needs, and permit "I don't know" |
| 3 | [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md) | Chain focused prompts instead of one giant one |
| 4 | [Give the Model Time to Think](ch05_2_4_give_the_model_time_to_think.md) | Let it reason before the final answer |
| 5 | [Iterate on Your Prompts](ch05_2_5_iterate_on_your_prompts.md) | Treat prompting as experiments, with measurements |
| 6 | [Evaluate Prompt Engineering Tools](ch05_2_6_evaluate_prompt_engineering_tools.md) | Use tooling carefully; know what it does for you |
| 7 | [Organize and Version Prompts](ch05_2_7_organize_and_version_prompts.md) | Manage prompts like code |

## How the practices fit together

```
Clear instructions + sufficient context   ->  a well-specified task
Decompose + time to think                  ->  a task the model can actually do
Iterate + evaluate tools + version         ->  a prompt you can improve and trust
```

## A warning about folklore

The internet is full of "magic phrase" advice. Some of it helped older models and does nothing now; some is pure superstition. Treat every tip as a **hypothesis to test** on your task with an evaluation set, not as a rule.

## Self-check questions

1. Which practices are about the content of the prompt, and which are about process?
2. Why treat prompt tips as hypotheses?

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md): clear, direct instructions, examples, and delimiters.
- [Day 12: Reasoning prompts](../../days/day8_day14/day12.md): when thinking step by step helps or hurts.

Next: [Write Clear and Explicit Instructions](ch05_2_1_write_clear_and_explicit_instructions.md)
