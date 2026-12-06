# Day 82: Generation eval

[Roadmap](../../README.md) · Previous: [Day 81](day81.md) · Next: [Day 83](day83.md)

**Focus:** Generation eval
**Time box:** ~2 hrs
**Deliverable:** judge prompts + calibration against 20 human labels

## Goal

Evaluate answer quality: faithfulness, relevance, and citation accuracy, including how to use LLM judges safely.

## Checklist

### Concepts (~25 min)

- [ ] In `notes/generation-eval.md`, define faithfulness/groundedness, answer relevance, completeness, citation accuracy, and refusal correctness.
- [ ] Note LLM-as-judge pitfalls: position bias, verbosity bias, self-preference, and sensitivity to wording.

### Human labels (~35 min)

- [ ] Run your RAG on 30 eval questions; manually label 20 answers on the dimensions above (0/1 or 1–5) in `generation_labels.jsonl`.

### Judge prompts (~45 min)

- [ ] Write judge prompts (versioned files) that output structured scores with a short reason; use a different model than the generator if you can.
- [ ] Run on the 20 labeled answers; compute agreement with your labels (accuracy or Cohen's kappa) per dimension.
- [ ] Iterate the judge prompt twice using only the labeled set; note what improved.
- [ ] Write a rule: which dimensions you trust the judge on, and which still need human review.

## Definition of Done

- [ ] 20 human-labeled answers and versioned judge prompts.
- [ ] Agreement per dimension recorded with a trust decision.

## Gotchas

- A judge that agrees with you 60% of the time is not a metric; keep human spot checks.

Next: [Day 83: Eval tooling](day83.md)
