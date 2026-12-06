# 1.1.1 From Language Models to Large Language Models

[Book index](../../ai_engineering_book.md) · Previous: [The Rise of AI Engineering](ch01_1_the_rise_of_ai_engineering.md) · Next: [From Large Language Models to Foundation Models](ch01_3_from_large_language_models_to_foundation_models.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand what a language model is, why self-supervision made it possible to scale, and what "large" changed.

## Language models

A **language model** encodes statistical information about a language: how likely a token is to appear in a given context. For example, after "My favorite color is", "blue" is more likely than "car".

- A **token** is the basic unit. It can be a character, a word, or a piece of a word. The set of all tokens a model knows is its **vocabulary**.
- **Tokenization** splits text into tokens. Subword tokens keep the vocabulary manageable while still handling rare and new words. A model's vocabulary is usually far smaller than the number of distinct words in a language.
- The idea is old. Early work (Claude Shannon, mid-20th century) studied the statistics of English text. Early practical models were **n-gram** models that counted how often short token sequences occurred.

### Two kinds of language models

| Type | Predicts | Typical use |
|------|----------|-------------|
| **Autoregressive** (generative) | The next token, using only the tokens before it | Text generation, chat, code completion |
| **Masked** (bidirectional) | A hidden token in the middle, using tokens on both sides | Understanding tasks: classification, sentiment, code debugging |

Autoregressive models dominate today's generative applications because generating text is next-token prediction repeated many times. The book focuses on this type.

### Generative models

A model that can produce open-ended output is **generative**. A language model that completes text is one of the simplest generative models, which is why "language model" and "generative model" overlap in practice.

## Why self-supervision unlocked scale

Supervised learning needs labeled examples, and labeling is slow and expensive. This limited how much data older models could learn from.

**Self-supervision** removes the labeling step: the text itself provides the labels.

- In a sentence, every token can serve as the label for the tokens before it.
- "I love street food." gives several training examples: "I" → "love", "I love" → "street", "I love street" → "food", and so on.
- Any large body of text (books, web pages, code, forum posts) becomes training data without human annotation.

This is the key reason language models could grow: data became far cheaper to obtain, and the amount of training data could rise with model size.

## What "large" means

"Large" is a moving target. It refers to:

- **Parameters:** the learned numbers inside the model. A parameter count is a rough indicator of capacity. Models moved from millions to billions of parameters and beyond.
- **Training data and compute:** bigger models need more data and more computation to train well.
- **Capabilities that appear at scale:** larger models handle many tasks (summarization, translation, question answering, code) with little or no task-specific training.

Two important milestones to remember:

- The **Transformer** architecture (2017) made training on huge datasets practical through parallel computation and attention. Most modern language models build on it.
- Scaling studies (around 2020 and 2022) showed that performance improves predictably when model size, data, and compute grow together, which guided how much to invest.

## Takeaways

- A language model predicts tokens from context; autoregressive models predict the next token and power most generative apps.
- Self-supervision uses raw text as its own labels, which removed the labeling bottleneck.
- Scale (parameters, data, compute) plus the Transformer turned language models into general-purpose tools.

## Self-check questions

1. What is a token, and why do models use subword tokens instead of whole words?
2. How do autoregressive and masked language models differ in what they see and predict?
3. Why does self-supervision make training data cheap compared with supervised learning?
4. List three things "large" can refer to.

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): what a model predicts at each step.
- [Day 10: Tokenization](../../days/day8_day14/day10.md): token counts across text, code, JSON, and non-English text.

Next: [From Large Language Models to Foundation Models](ch01_3_from_large_language_models_to_foundation_models.md)
