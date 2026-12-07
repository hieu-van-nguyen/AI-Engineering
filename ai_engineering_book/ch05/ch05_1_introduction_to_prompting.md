# 5.1 Introduction to Prompting

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 4 Summary](../ch04/ch04_4_summary.md) · Next: [Prompt Structure](ch05_1_1_prompt_structure.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A **prompt** is the input you give a model to get it to do a task. **Prompt engineering** is the craft of designing that input so the model produces the behavior you want. It is the cheapest and fastest way to adapt a foundation model: no training, immediate feedback, and easy to change.

Prompting looks easy (you just write text), and it is easy to get a demo working. Getting *consistent, measurable* behavior across many inputs is the real work, and it needs the evaluation habits from [Chapter 4](../ch04/ch04_3_design_your_evaluation_pipeline.md).

## Prompt engineering is not a trick collection

Good prompting is closer to writing clear specifications and communicating well than to finding magic words. It rests on:

- Knowing **what the model sees**: only the text (and other inputs) you send.
- Being **clear** about the task, constraints, and output format.
- Supplying the **context** the model lacks.
- **Testing** prompts systematically against examples.

It is also **model-dependent**: a prompt tuned for one model may behave differently on another or after a version update. Re-test when models change.

## Where prompting sits among adaptation techniques

| Technique | What changes | Typical use |
|-----------|--------------|-------------|
| **Prompt engineering** | The input text | First and cheapest lever; try it before anything else |
| **Retrieval (RAG)** | The context supplied to the prompt | Knowledge that is large, private, or changing |
| **Finetuning** | The model's weights | Consistent style, format, or specialized behavior |

Prompting and retrieval are tightly linked, because retrieval just fills part of the prompt.

## What this section covers

| Topic | Question |
|-------|----------|
| [Prompt Structure](ch05_1_1_prompt_structure.md) | What parts make up a prompt? |
| [In-Context Learning: Zero-Shot and Few-Shot](ch05_1_2_in_context_learning_zero_shot_and_few_shot.md) | How do examples in the prompt teach the model a task? |
| [System Prompt and User Prompt](ch05_1_3_system_prompt_and_user_prompt.md) | How do the developer's and the user's instructions differ? |
| [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md) | How much can you put in, and where? |

## Self-check questions

1. Why is prompt engineering usually the first adaptation technique to try?
2. Why must prompts be re-tested when the model changes?

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): roles, context window, and sampling.
- [Day 11: Prompting basics](../../days/day8_day14/day11.md): five prompt variants for one task with a results table.

Next: [Prompt Structure](ch05_1_1_prompt_structure.md)
