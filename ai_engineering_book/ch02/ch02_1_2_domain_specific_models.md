# 2.1.2 Domain-Specific Models

[Book index](../../ai_engineering_book.md) · [Training data](ch02_1_training_data.md) · Previous: [Multilingual Models](ch02_1_1_multilingual_models.md) · Next: [Modeling](ch02_2_modeling.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know when a general-purpose model is enough and when a specialized domain calls for something more.

## General models cover common ground

General foundation models handle many everyday domains because their training data includes much public text on coding, law, medicine, finance, science, and more. For many tasks they are a strong starting point.

## Where general models fall short

Some domains have data that is rare, private, or not text at all:

- **Specialized or proprietary knowledge.** Internal policies, product catalogs, clinical notes, contracts, and customer records were never in public data.
- **Highly specialized vocabulary and formats.** Domain jargon, abbreviations, codes, and report structures may be handled shallowly.
- **Non-text modalities and structured data.** Examples include molecules and proteins, genomic sequences, medical images, sensor signals, and time series. Models for these usually need data and architectures built for them.
- **Recency.** Fast-moving fields change after the training cutoff.
- **Safety and regulation.** Fields like medicine, law, and finance have stricter consequences for mistakes.

## Choices, from lightest to heaviest

| Approach | What you do | When it fits |
|----------|-------------|--------------|
| Prompting | Give the domain, rules, terms, and examples in the prompt | First attempt; cheap and fast |
| Retrieval (RAG) | Fetch relevant domain documents at query time | Knowledge is large, private, or changing |
| Finetuning | Train on domain examples to shape style, format, or terminology | Behavior or format needs to be consistent; enough quality data exists |
| Domain-specific pretrained model | Use a model trained on domain data, sometimes with other modalities | Domain data differs a lot from public text, or the modality is not plain text |
| Train your own | Pretrain from scratch on domain data | Rare; large data, budget, and expertise required |

Start at the top and move down only when evaluation shows the cheaper option is not enough.

## Evaluating domain fit

- Build an **evaluation set from real domain tasks**, ideally reviewed by experts.
- Include hard, rare cases and edge conditions, not only typical ones.
- Measure factual accuracy, terminology, format compliance, and refusal behavior for risky questions.
- Test whether adding retrieval or finetuning actually moves the numbers.

## Takeaways

- General models are strong on common domains; private, specialized, and non-text domains need extra work.
- Escalate gradually: prompting, retrieval, finetuning, domain model, custom training.
- Domain experts and a domain evaluation set are essential.

## Self-check questions

1. Give two reasons a general model may fail on a specialized domain.
2. When would retrieval be preferred over finetuning for adding knowledge?
3. Why should domain experts review the evaluation set?

## Hands-on tie-in with this roadmap

- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): decision framework for prompting vs RAG vs fine-tuning.

Next: [Modeling](ch02_2_modeling.md)
