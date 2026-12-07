# 3.4.3 Limitations of AI as a Judge

[Book index](../../ai_engineering_book.md) · [AI as a judge](ch03_4_ai_as_a_judge.md) · Previous: [How to Use AI as a Judge](ch03_4_2_how_to_use_ai_as_a_judge.md) · Next: [What Models Can Act as Judges?](ch03_4_4_what_models_can_act_as_judges.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know where model judges fail so you can detect, reduce, and communicate those failures.

## 1. Inconsistency

Judges are probabilistic models, so the same input can receive different scores on different runs. Small changes to the prompt can also shift results.

Mitigations: low temperature, clear scales, examples, several runs with aggregation, and measuring self-consistency.

## 2. Ambiguous and non-standard criteria

The same metric name can mean different things in different tools or prompts. "Faithfulness" or "helpfulness" scored by two setups are not comparable unless the prompts and models match. Scores are therefore meaningful only **together with** the judge model, prompt, and rubric.

Mitigations: write criteria explicitly, version them, and never compare scores across different judge setups.

## 3. Cost and latency

Judging adds model calls, often with long inputs and strong models, which can rival the cost of the application itself. It also adds delay, so it is awkward for real-time guardrails.

Mitigations: sample, cache, use cheaper validated judges, run offline or asynchronously.

## 4. Biases

| Bias | What happens |
|------|--------------|
| **Self-preference** | A model tends to favor outputs that resemble its own style or that it produced |
| **Position bias** | In pairwise comparison, a judge may prefer the answer shown first (or last) |
| **Verbosity bias** | Longer, more detailed answers are favored even when not better |
| **Formatting and tone bias** | Confident, well-formatted answers score higher, regardless of correctness |
| **Sycophancy** | Agreement with claims in the prompt or with a stated opinion |
| **Knowledge limits** | A judge cannot reliably catch errors it cannot itself detect |

Mitigations: swap order and average, control length where relevant, use a different model family from the one being judged, and add reference answers or source material.

## 5. Judge drift

If the provider updates the judge model, scores can shift without any change in your system. A better judge may also change historical comparisons.

Mitigations: pin judge versions where possible, re-run a fixed calibration set after changes, and keep old and new scores separate.

## 6. Overtrust and weak validation

Teams sometimes adopt a judge because it produces plausible reasons, without checking agreement with humans. Plausible explanations are not evidence of accuracy.

Mitigations: measure agreement on labeled data, report it, and keep human spot checks.

## 7. Not a replacement for ground truth

Where exact checks exist (tests, answers, schema validation), a judge adds noise. For high-stakes decisions, such as safety, legal, or medical content, judges support but do not replace expert review.

## How to use judges responsibly

1. Prefer exact evaluation when possible; use judges for what remains.
2. Validate against human labels and report agreement.
3. Control bias (randomize order, vary model family, cap length effects).
4. Version prompt, rubric, and judge model with every score.
5. Keep regular human spot checks, especially on disagreements and edge cases.
6. Use judge scores as **relative** signals (A versus B, before versus after) rather than as absolute truth.

## Takeaways

- Judges are inconsistent, bias-prone, sensitive to wording, costly, and subject to drift.
- Their scores mean little without the judge model, prompt, and validation context.
- Treat them as calibrated instruments and keep humans in the loop.

## Self-check questions

1. Name three biases of AI judges and one mitigation for each.
2. Why can't you compare "faithfulness" scores from two different tools?
3. What can happen to your metrics if the judge model is silently updated?

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): LLM-as-judge pitfalls and calibration.

Next: [What Models Can Act as Judges?](ch03_4_4_what_models_can_act_as_judges.md)
