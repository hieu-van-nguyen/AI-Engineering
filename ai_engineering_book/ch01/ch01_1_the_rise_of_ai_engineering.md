# 1.1 The Rise of AI Engineering

[Book index](../../ai_engineering_book.md) · Chapter 1: Introduction to Building AI Applications with Foundation Models · Next: [From Language Models to Large Language Models](ch01_2_from_language_models_to_large_language_models.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

AI engineering is the work of building applications on top of **foundation models** that you usually did not train yourself. The discipline is new as a job title, but it grew out of several years of steady progress in language models. This section explains why it appeared now and why it differs from classic ML engineering.

The next three sections walk the chain that led here:

1. [Language models → large language models](ch01_2_from_language_models_to_large_language_models.md): scale plus self-supervision.
2. [Large language models → foundation models](ch01_3_from_large_language_models_to_foundation_models.md): one model, many tasks, many modalities.
3. [Foundation models → AI engineering](ch01_4_from_foundation_models_to_ai_engineering.md): models become a service, and building on them becomes its own craft.

## Why now: three forces

| Force | What changed | Effect on builders |
|-------|--------------|--------------------|
| General-purpose capability | One pretrained model can summarize, classify, translate, write code, and answer questions with only a prompt. | You can prototype a feature in an afternoon instead of training a model per task. |
| More investment | Large budgets flowed into compute, data, and talent; products reached very large audiences quickly. | More models, better tooling, and strong demand for people who can ship applications. |
| Low barrier to entry | Models are offered through APIs and open weights. No GPU cluster or labeled dataset is needed to start. | Software engineers, not only ML researchers, can build AI products. |

## What is different from classic ML engineering

- **Model-first vs product-first.** Classic ML starts by collecting data and training a model. AI engineering often starts with a product idea, an API call, and a prompt, then invests in data and finetuning only when needed.
- **Open-ended outputs.** Many outputs are free-form text or images, so there is no single correct label. Evaluation is harder and becomes a central skill.
- **Bigger, slower, costlier models.** Inference latency and cost are real design constraints, so optimization matters even for application builders.
- **Adaptation instead of training from scratch.** The main levers are prompting, retrieval, and finetuning.

## Terms to know

- **Language model:** a model of the statistics of a language; it predicts the next token(s) from context.
- **Token:** the unit a model reads and writes: a word, part of a word, or a symbol.
- **Foundation model:** a large, general model trained on broad data and adapted to many tasks.
- **Model as a service:** using a hosted model through an API rather than running your own.
- **Adaptation:** changing a model's behavior for your use case (prompting, RAG, finetuning).

## Key takeaways

- AI engineering is **application building on top of pretrained models**, not model research.
- It emerged from scale, general capability, easy access, and heavy investment arriving together.
- It keeps many software-engineering habits (APIs, testing, observability) and adds new ones (prompting, evaluation of open-ended outputs, context management).

## Self-check questions

1. Name the three forces that made AI engineering a distinct role.
2. Give two reasons evaluation is harder for foundation-model applications than for a typical classifier.
3. Why does a product-first workflow make sense when a capable model is available behind an API?
4. What is the difference between training a model and adapting one?

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): tokens, context window, sampling.
- [Day 9: First API call](../../days/day8_day14/day9.md): model as a service in practice.

Next: [From Language Models to Large Language Models](ch01_2_from_language_models_to_large_language_models.md)
