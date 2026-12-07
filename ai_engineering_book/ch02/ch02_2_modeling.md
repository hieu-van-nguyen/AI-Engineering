# 2.2 Modeling

[Book index](../../ai_engineering_book.md) · Previous: [Domain-Specific Models](ch02_1_2_domain_specific_models.md) · Next: [Model Architecture](ch02_2_1_model_architecture.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Before training, someone decides what the model looks like (its **architecture**) and how big it is (its **size**). These choices determine what the model can learn, how much it costs to train and run, and how it behaves at inference time. As an application builder you rarely make these choices, but you inherit their consequences in context length, speed, price, and quality.

## What this section covers

1. [Model Architecture](ch02_2_1_model_architecture.md): the Transformer, how attention works, and alternatives.
2. [Model Size](ch02_2_2_model_size.md): parameters, training data, compute, scaling laws, and why bigger is not the only lever.

## Why builders should care

| Modeling choice | What you notice |
|-----------------|-----------------|
| Attention over long inputs | Cost and latency grow with context length |
| Decoder-only generation | Output is produced one token at a time, so long outputs take longer |
| Number of parameters | Memory needs, price per request, and general capability |
| Sparse (mixture-of-experts) designs | A large total model that uses only part of itself per token |
| Context window limit | The hard cap on prompt plus output size |

## Self-check questions

1. Which two modeling choices does this section cover?
2. Name two things you notice as an application builder that come from architecture.

## Hands-on tie-in with this roadmap

- [Day 53: Model families](../../days/day50_day56/day53.md): encoder, decoder, encoder-decoder, scaling, and context length.

Next: [Model Architecture](ch02_2_1_model_architecture.md)
