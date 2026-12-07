# 4.2.1 Model Selection Workflow

[Book index](../../ai_engineering_book.md) · [Model selection](ch04_2_model_selection.md) · Previous: [Model Selection](ch04_2_model_selection.md) · Next: [Model Build Versus Buy](ch04_2_2_model_build_versus_buy.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Follow a repeatable process that narrows many candidate models to the one you deploy, and keeps the choice current.

## Hard attributes versus soft attributes

| Type | Meaning | Examples | How to treat |
|------|---------|----------|--------------|
| **Hard attributes** | Cannot be changed by your effort; they either fit or they don't | License terms, data residency and privacy rules, whether you can send data to a third party, supported modalities, maximum context length, availability in your region | Use as **filters** first |
| **Soft attributes** | Can be improved with work | Accuracy (via prompts, retrieval, finetuning), format compliance, tone, even latency through engineering | Use as **scoring criteria** and improve later |

A model with slightly lower initial accuracy but a better fit on hard attributes may still be the best choice, because you can raise accuracy with effort but cannot change its license.

## The workflow

```
1. Define criteria and hard constraints
        |
2. Filter by hard attributes -> shortlist using public information
        |
3. Run experiments on your own evaluation pipeline
        |
4. Decide (quality x cost x latency x risk), deploy with monitoring
        |
5. Re-evaluate on a schedule and when new models appear
```

### 1. Define criteria and constraints
Use the evaluation criteria from [Evaluation Criteria](ch04_1_evaluation_criteria.md): domain capability, generation quality, instruction following, cost, and latency. Add hard constraints from legal, security, and infrastructure teams.

### 2. Shortlist
Remove models that fail any hard constraint. Use model documentation, model cards, provider feature lists, and public benchmarks (read them skeptically; see [Navigating Public Benchmarks](ch04_2_3_navigating_public_benchmarks.md)) to pick a handful of candidates, including at least one strong option and one cheaper option.

### 3. Experiment on your data
Run each candidate through your evaluation set with the same prompts and settings. Measure all criteria, with several runs per input. Record results per slice (task type, language, difficulty).

Two ways to search:

- **Top-down:** start with the strongest model to find what is achievable, then test cheaper models to see how much quality you can trade for cost.
- **Bottom-up:** start with a cheap model and move up until the quality target is met.

Either way, give each model a fair chance: tune prompts for each rather than reusing a prompt written for another model.

### 4. Decide
Compare candidates on a table of criteria. A weighted score can help, but keep hard constraints as pass/fail rather than weights. Include **risk and operations**: vendor reliability, rate limits, deprecation policy, support, and how easy switching will be.

### 5. Re-evaluate
Models, prices, and your needs change. Schedule re-evaluation, keep the evaluation set and harness ready, and re-run when a promising model appears or the provider changes a version.

## Example decision table (illustrative)

| Criterion | Weight | Candidate A | Candidate B | Candidate C |
|-----------|--------|-------------|-------------|-------------|
| Task accuracy on your set | High | measured | measured | measured |
| Format compliance | High | measured | measured | measured |
| p95 latency | Medium | measured | measured | measured |
| Cost per successful task | Medium | measured | measured | measured |
| License and privacy fit | Hard filter | pass / fail | pass / fail | pass / fail |

Fill the cells with your own measurements, not with figures from elsewhere.

## Practical tips

- **Keep prompts and evaluation code model-agnostic** so candidates can be swapped in quickly.
- **Do not overfit to your test set** while tuning prompts; keep a held-out part.
- **Document the decision** and the evidence so the next review starts from facts.

## Takeaways

- Filter on hard attributes, score on soft ones, and test finalists on your own evaluation set.
- Look both top-down and bottom-up, tuning prompts fairly for each model.
- Re-run the process regularly.

## Self-check questions

1. Give two hard attributes and two soft attributes for a model.
2. Why filter on hard attributes before comparing quality?
3. What is the difference between top-down and bottom-up search?

## Hands-on tie-in with this roadmap

- [Day 9: First API call](../../days/day8_day14/day9.md): a script comparing providers on one prompt.
- [Day 131: Regression testing](../../days/day127_day133/day131.md): a prompt and model change process with CI gating.

Next: [Model Build Versus Buy](ch04_2_2_model_build_versus_buy.md)
