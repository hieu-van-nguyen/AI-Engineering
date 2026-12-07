# 2.1.1 Multilingual Models

[Book index](../../ai_engineering_book.md) · [Training data](ch02_1_training_data.md) · Previous: [Training Data](ch02_1_training_data.md) · Next: [Domain-Specific Models](ch02_1_2_domain_specific_models.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why model quality differs across languages and how to plan for it.

## Why languages are uneven

Training text on the internet is dominated by a small number of languages, with English the largest. Many languages have far less written material online, so models see far fewer examples of them. Fewer examples generally means weaker fluency, weaker reasoning, and more factual errors in those languages.

This is a data-distribution issue, not a limit of the technology.

## Effects you may observe

- **Lower quality.** Answers in less-represented languages are often less accurate, less natural, or less complete than in English.
- **Higher token cost.** Tokenizers built mostly on English text split other languages, especially those with non-Latin scripts, into more tokens. The same message can cost more, run slower, and use more of the context window. You can measure this yourself.
- **Weaker safety behavior.** Guardrails and refusals trained mostly in English may be easier to bypass in other languages.
- **Cultural gaps.** Idioms, local knowledge, names, and norms may be wrong or biased toward the dominant culture.
- **Uneven benchmarks.** Many evaluations are English-centric or machine-translated, so published scores may not reflect your language.

## Options for builders

| Option | Idea | Trade-off |
|--------|------|-----------|
| Choose a model strong in your languages | Test candidates on your own inputs | Best path when available |
| Translate to English and back | Run the core task in English | Adds latency and cost; translation errors and lost nuance |
| Add retrieval in the target language | Ground answers in local documents | Helps facts, not fluency |
| Finetune on target-language data | Improve fluency and domain terms | Needs quality data and evaluation |
| Mix strategies | For example, retrieve locally and answer with a strong multilingual model | More moving parts |

## How to evaluate

- Build a **test set in each target language**, written or reviewed by fluent speakers.
- Compare against English on the same tasks and slice results by language.
- Check cost and latency per language, since token counts differ.
- Test safety and refusal behavior in each language, not only English.
- Include code-switching (mixed languages in one message) if your users do it.

## Takeaways

- Language quality tracks how much of each language was in the training data.
- Non-English text often costs more tokens; measure it.
- Evaluate every language you support separately, including safety.

## Self-check questions

1. Why might the same prompt cost more tokens in one language than another?
2. Give two options if your best model is weak in a target language.
3. Why can't you rely on English benchmark scores for a multilingual product?

## Hands-on tie-in with this roadmap

- [Day 10: Tokenization](../../days/day8_day14/day10.md): compare token counts for English and a non-English text.

Next: [Domain-Specific Models](ch02_1_2_domain_specific_models.md)
