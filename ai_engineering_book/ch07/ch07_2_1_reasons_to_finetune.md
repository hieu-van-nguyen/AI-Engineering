# 7.2.1 Reasons to Finetune

[Book index](../../ai_engineering_book.md) · [When to finetune](ch07_2_when_to_finetune.md) · Previous: [When to Finetune](ch07_2_when_to_finetune.md) · Next: [Reasons Not to Finetune](ch07_2_2_reasons_not_to_finetune.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Recognize the situations where finetuning is the right tool, and what evidence supports the choice.

## 1. Improve quality on a specific task or domain

If a model underperforms on your task even with good prompts, examples, and context, training on task data can raise accuracy. This is most useful when the task is:

- **Narrow and repeated:** the same kind of input many times (classification, extraction, routing, a specific kind of summary).
- **Poorly covered by general training data:** specialized vocabulary, formats, or conventions.
- **Skill-based:** the model needs to perform a procedure consistently, such as writing in a niche query language.

Finetuned smaller models can match or beat much larger general models on a narrow task, which often is the main motivation.

## 2. Enforce format, style, and behavior

Finetuning is effective at **behavior**, the "how" of answering:

- **Output format:** reliably produce a particular structure or schema, beyond what prompting and constrained decoding give (see [Structured Outputs](../ch02/ch02_4_4_structured_outputs.md)).
- **Style and voice:** consistent tone, terminology, and length that matches a brand or a person.
- **Task-specific behavior:** how to refuse, escalate, or ask clarifying questions in your product.
- **Following a long rule set** that is expensive to repeat in every prompt.

Moving instructions and examples out of the prompt and into the weights **shortens prompts**, which cuts per-request cost and latency.

## 3. Reduce cost and latency

A small finetuned model that does one job well can replace a large general model:

- **Lower price per request** or lower hosting cost.
- **Lower latency**, since smaller models generate faster.
- **Shorter prompts**, because fewer instructions and examples are needed.

A common pattern is **distillation**: use a strong model to produce high-quality outputs, then finetune a small model on them (see [Day 148: Distillation & small models](../../days/day148_day154/day148.md)). Check the provider's terms before training on model outputs.

## 4. Meet privacy, control, and deployment needs

- **Data stays in your environment** when you finetune and serve an open model yourself (see [Model Build Versus Buy](../ch04/ch04_2_2_model_build_versus_buy.md)).
- **Stable behavior:** you control the version and are not exposed to provider-side model changes.
- **Edge or offline deployment** may require a small model tailored to the task.

## 5. Mitigate bias or unwanted behavior

If evaluation shows systematic problems (for example, a tone that is too casual or a bias in classifications), targeted data and preference finetuning can correct them. Validate carefully; finetuning can also introduce new biases from the data.

## 6. Teach new skills or modalities

Adapting a model to a new input type or task (for example, a specialized classification head, or domain-specific token handling) may need weight updates that prompts cannot provide.

## Signs that finetuning may be the right choice

- Prompt engineering has **plateaued** below your target on a representative evaluation set.
- Failures are about **behavior or format**, not missing facts.
- You have (or can build) **hundreds to thousands of high-quality examples** (exact amounts depend on the task; test with a small set first).
- The task is **stable**, so training today will still be valid next quarter.
- **Cost or latency** targets cannot be met by a larger model.
- You have the ability to **evaluate, deploy, and maintain** the tuned model.

## Evidence to collect before deciding

1. Baseline scores from prompting (several prompt variants) and from RAG, if relevant.
2. A **small pilot**: finetune on a modest dataset (with a parameter-efficient method) and compare against the baselines on held-out data.
3. An estimate of **total cost** (data, compute, engineering, hosting, maintenance) versus benefit.

## Takeaways

- Finetune for task quality, behavior, format and style, cost and latency, privacy and control, and bias correction.
- Behavior and narrow skills are finetuning's strengths; new facts are better served by retrieval.
- Decide with baselines and a small pilot, not intuition.

## Self-check questions

1. Name four good reasons to finetune.
2. How can finetuning reduce per-request cost?
3. What evidence would you gather before committing to a finetuning project?

## Hands-on tie-in with this roadmap

- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): framework for the decision.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): compare tuned, base, and prompted models on held-out data.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a strong model labels data for a smaller one.

Next: [Reasons Not to Finetune](ch07_2_2_reasons_not_to_finetune.md)
