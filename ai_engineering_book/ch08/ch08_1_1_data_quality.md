# 8.1.1 Data Quality

[Book index](../../ai_engineering_book.md) · [Data curation](ch08_1_data_curation.md) · Previous: [Data Curation](ch08_1_data_curation.md) · Next: [Data Coverage](ch08_1_2_data_coverage.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Define what makes a training example "good", and know how to check it.

## Why quality matters so much

A model imitates its examples. A modest set of accurate, consistent examples can teach a behavior well, while a large set containing errors teaches the errors. Quality problems are also hard to see in aggregate metrics, so you must look at the data itself.

## Dimensions of quality

| Dimension | Question to ask | Typical failure |
|-----------|-----------------|-----------------|
| **Relevant** | Does the example match the task and the real inputs the model will see? | Training on forum chatter for a formal support bot |
| **Aligned with the task and policy** | Does the response do what you want, including tone, format, and refusals? | Mixed styles in one dataset |
| **Consistent** | Do similar inputs get similar outputs, across annotators and over time? | Two annotators use different labeling rules |
| **Correct** | Are facts, labels, and code right? | Wrong labels, outdated answers, buggy code |
| **Well formatted** | Is the structure uniform and parseable? | Broken JSON, stray markup, inconsistent separators |
| **Unique** | Is it free of duplicates and near-duplicates? | The same example repeated many times (see [Deduplicate Data](ch08_3_2_deduplicate_data.md)) |
| **Compliant** | Is it allowed to be used, and free of private or sensitive data? | Personal data or licensed content in the set |
| **Complete** | Does the response fully answer the instruction, with reasoning where needed? | Truncated answers, answers that skip steps |

## Instruction data: what good looks like

For supervised finetuning ([Supervised Finetuning](../ch02/ch02_3_1_supervised_finetuning.md)):

- The **instruction is clear** and unambiguous, and the **response is something you would be happy to ship**.
- The response **follows every constraint** in the instruction (length, format, language).
- Responses are **written in one voice and format** unless variety is intended.
- Where the task needs reasoning, the **reasoning is present and correct**, not just a final answer.
- Cases where the right behavior is to **refuse, ask a question, or say "not found"** are included on purpose.

## Preference data: what good looks like

For preference finetuning ([Preference Finetuning](../ch02/ch02_3_2_preference_finetuning.md)):

- The **chosen** response is genuinely better than the **rejected** one on the criteria you care about, not merely different.
- Comparisons are **reliable**: different raters usually agree. Disagreement means the criteria are unclear.
- Pairs avoid **spurious cues**, such as "chosen is always longer", which the model will learn instead of quality.

## Measuring quality

| Technique | What it tells you |
|-----------|-------------------|
| **Read a random sample** (50 to 100 examples) | The most informative step; reveals problems no metric shows |
| **Annotator agreement** | Whether the labels are consistent (see the worked example below) |
| **Rule-based checks** | Format validity, length bounds, banned content, required fields |
| **Model-based scoring** | A strong model grades examples on stated criteria; check against human judgment first ([AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md), [Limitations](../ch03/ch03_4_3_limitations_of_ai_as_a_judge.md)) |
| **Train and look at errors** | A pilot run shows which examples the model gets wrong, which often points to bad labels |

### Worked example: agreement beyond chance

Two annotators label 100 items yes or no. Both say yes on 40, both say no on 40, and they disagree on 20 (10 each way).

- Observed agreement: (40 + 40) / 100 = **0.80**.
- Each annotator says yes 50% of the time, so agreement expected by chance = 0.5 × 0.5 + 0.5 × 0.5 = **0.50**.
- Cohen's kappa = (0.80 − 0.50) / (1 − 0.50) = **0.60**.

Raw agreement of 80% looks high, but half of it would happen by chance. Kappa corrects for that. Treat the number as a signal to improve the guidelines, not as a pass or fail threshold. (Illustrative figures; compute your own.)

## Quality over quantity in practice

- Fixing 5% bad labels in a small set is often worth more than doubling the set.
- Keep a **quality log**: what was removed or fixed, and why, so the process is repeatable.
- **Re-check quality after every transformation** (augmentation, synthesis, cleaning), since each step can introduce errors.

## Takeaways

- Quality means relevant, aligned, consistent, correct, well formatted, unique, compliant, and complete.
- Reading samples beats any aggregate metric; use agreement and model-based scores to scale up.
- Fix quality before adding quantity.

## Self-check questions

1. List five dimensions of data quality and one failure of each.
2. Why does raw agreement overstate reliability, and what does kappa fix?
3. What spurious cue could a preference dataset contain?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): clean and review a 500 to 2,000 example dataset.
- [Day 76: Retrieval eval set](../../days/day71_day77/day76.md): human-check generated question and document pairs.

Next: [Data Coverage](ch08_1_2_data_coverage.md)
