# 3.4 AI as a Judge

[Book index](../../ai_engineering_book.md) · Previous: [Introduction to Embedding](ch03_3_3_introduction_to_embedding.md) · Next: [Why AI as a Judge?](ch03_4_1_why_ai_as_a_judge.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Many qualities of a generated answer (clarity, helpfulness, tone, faithfulness to sources, safety) cannot be checked by a test or a reference match. People can judge them, but human review is slow and costly. **AI as a judge** (also called LLM-as-a-judge) uses a model to evaluate outputs, often according to a written rubric.

It is now one of the most widely used evaluation methods, and also one of the most misused, so it needs careful design and validation.

## What this section covers

| Topic | Question |
|-------|----------|
| [Why AI as a Judge?](ch03_4_1_why_ai_as_a_judge.md) | What makes it attractive? |
| [How to Use AI as a Judge](ch03_4_2_how_to_use_ai_as_a_judge.md) | How do you set it up in practice? |
| [Limitations of AI as a Judge](ch03_4_3_limitations_of_ai_as_a_judge.md) | Where does it go wrong? |
| [What Models Can Act as Judges?](ch03_4_4_what_models_can_act_as_judges.md) | Which models should you use? |

## A mental model

```
Input + model output (+ optional reference) + rubric  ->  Judge model  ->  score or preference (+ reasoning)
```

The judge is itself a model with its own errors and biases. Treat it as a measurement instrument that must be **calibrated against human judgment** before you trust it.

## Self-check questions

1. What kinds of quality can a judge assess that an exact test cannot?
2. Why must a judge be validated before use?

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): judge prompts, pitfalls, and calibration against human labels.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): judge scoring on sampled production traffic.

Next: [Why AI as a Judge?](ch03_4_1_why_ai_as_a_judge.md)
