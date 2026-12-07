# 7.2 When to Finetune

[Book index](../../ai_engineering_book.md) · Previous: [Finetuning Overview](ch07_1_finetuning_overview.md) · Next: [Reasons to Finetune](ch07_2_1_reasons_to_finetune.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Finetuning is powerful but expensive, so the main question is not *how* but **whether**. The right answer depends on what is failing, what cheaper options you have already tried, and what you can sustain after launch.

## The decision at a glance

```
Is the problem measurable?  -> if not, build the evaluation first
        |
Have you tried clear prompts + examples + a strong model?  -> if not, do that first
        |
Is the failure about missing information?   -> improve retrieval (RAG)
Is the failure about behavior, format, style, or skill?   -> consider finetuning
        |
Can you afford data, training, evaluation, and upkeep?  -> if yes, finetune
```

This is the escalation ladder from [Domain-Specific Models](../ch02/ch02_1_2_domain_specific_models.md): prompt, add context, then change the model.

## What this section covers

| Topic | Question |
|-------|----------|
| [Reasons to Finetune](ch07_2_1_reasons_to_finetune.md) | What does finetuning do well? |
| [Reasons Not to Finetune](ch07_2_2_reasons_not_to_finetune.md) | What are the costs and risks? |
| [Finetuning and RAG](ch07_2_3_finetuning_and_rag.md) | How do you choose between them, or combine them? |

## Self-check questions

1. Why should you try prompting and retrieval before finetuning?
2. What question separates "use RAG" from "use finetuning"?

## Hands-on tie-in with this roadmap

- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): a decision framework for prompting, RAG, and fine-tuning with cost and benefit.

Next: [Reasons to Finetune](ch07_2_1_reasons_to_finetune.md)
