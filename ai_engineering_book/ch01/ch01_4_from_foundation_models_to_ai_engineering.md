# 1.1.3 From Foundation Models to AI Engineering

[Book index](../../ai_engineering_book.md) · Previous: [From Large Language Models to Foundation Models](ch01_3_from_large_language_models_to_foundation_models.md) · Next: [Foundation Model Use Cases](ch01_5_foundation_model_use_cases.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Define AI engineering, explain why it became its own discipline, and see how it relates to machine-learning engineering.

## Definition

**AI engineering** is the process of building applications on top of readily available foundation models. The models do the heavy lifting; the engineer's job is to turn them into reliable products.

The underlying ideas (language models, retrieval, finetuning, evaluation) are not new. What is new is the **scale** of the models and the fact that they are available as a **service**, which opened the work to a much larger group of engineers.

## Model as a service

Most organizations cannot afford to train a state-of-the-art model: it needs very large amounts of data, compute, and specialist talent. Model providers train them and expose them through APIs or release weights. This created a new layer in the ecosystem:

- **Providers** train and host the models.
- **Application builders** adapt and integrate them.
- **Users** interact with the resulting products.

Because builders do not need to train the model, they can start with a prompt and an API key. The barrier moved from "can you train a model" to "can you build a good product with one".

## What the work looks like

The three main adaptation techniques are introduced here and covered in later chapters:

| Technique | Idea | Cost and effort |
|-----------|------|-----------------|
| **Prompt engineering** | Shape model behavior through instructions, examples, and context. | Lowest: no training, immediate feedback. |
| **Retrieval-augmented generation (RAG)** | Fetch relevant external information and put it in the prompt. | Moderate: needs a data pipeline and a retrieval system. |
| **Finetuning** | Update the model's weights on your own data. | Highest: needs data, compute, and evaluation. |

Around these sit evaluation, inference optimization, guardrails, monitoring, and user feedback loops.

## Why it needs its own discipline

- **Evaluation is harder.** Outputs are open-ended, models are strong enough that mistakes are subtle, and there is often no ground truth to compare with.
- **Compute and cost matter.** Large models are slow and expensive to run, so latency and cost shape product design.
- **The ecosystem moves quickly.** Models, tools, and techniques change fast, so principles outlast specific tools.
- **Product and engineering blend.** Because iteration is cheap, building a prototype first and refining with real user feedback is practical.

## AI engineering vs ML engineering

| Aspect | Classic ML engineering | AI engineering |
|--------|------------------------|----------------|
| Starting point | Data and a model to train | A product idea and a pretrained model |
| Main skill | Modeling, features, training | Adaptation, evaluation, system design |
| Model ownership | You train and own the model | You often consume a model you don't control |
| Outputs | Often closed-ended (labels, numbers) | Often open-ended (text, images, code) |
| Order of work | Data → model → product | Product → data → model (when needed) |

These overlap: both rely on data quality, experiments, and monitoring. A strong ML background helps, but strong software-engineering habits (APIs, testing, observability, iteration) matter just as much.

## Takeaways

- AI engineering is application building on foundation models, made possible by scale and by models offered as a service.
- Prompting, RAG, and finetuning are the core adaptation techniques, ordered roughly by cost.
- Evaluation, cost and latency, and fast-changing tools make it a distinct craft rather than "ML engineering with a new name".

## Self-check questions

1. Define AI engineering in one sentence.
2. Why did models offered as a service widen the pool of AI builders?
3. Order prompt engineering, RAG, and finetuning by typical cost and give a reason to move from one to the next.
4. Give two differences between AI engineering and classic ML engineering.

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md): the cheapest adaptation lever.
- [Day 12: Reasoning prompts](../../days/day8_day14/day12.md): measure what a technique buys you instead of guessing.

Next: [Foundation Model Use Cases](ch01_5_foundation_model_use_cases.md)
