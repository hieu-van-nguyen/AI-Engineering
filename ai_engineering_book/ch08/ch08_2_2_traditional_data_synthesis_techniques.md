# 8.2.2 Traditional Data Synthesis Techniques

[Book index](../../ai_engineering_book.md) · [Augmentation and synthesis](ch08_2_data_augmentation_and_synthesis.md) · Previous: [Why Data Synthesis](ch08_2_1_why_data_synthesis.md) · Next: [AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn the non-model techniques for creating data: rules, templates, perturbation, and simulation. They are cheap, controllable, and still useful.

## Rule-based and template-based generation

Fill templates with values from lists or grammars:

```
Template:  "Where is my {item} that I ordered on {date}?"
Values:    item in [shoes, headphones, a lamp], date in [Monday, last week, the 3rd]
Result:    3 x 3 = 9 distinct inputs from one template
```

Strengths: exact control, known labels (the label comes from the template), easy to target gaps. Weaknesses: **stilted language and low diversity**; the model may learn the template instead of the task. Mitigate with many templates, varied slot values, and a mix with real data.

Good fits: structured formats (dates, addresses, IDs), forms, formal languages, code snippets, and examples where correctness can be computed.

## Augmentation by perturbation

Take real examples and change them in ways that **should not change the label**:

| Domain | Perturbations |
|--------|---------------|
| **Text** | Synonym swaps, word order changes that keep meaning, random insertion or deletion of unimportant words, typos and casing noise, punctuation changes |
| **Translation-based** | Translate to another language and back (back-translation) to create paraphrases |
| **Code** | Rename variables, reformat, reorder independent statements |
| **Tables and records** | Reorder columns, change formats, add missing values |
| **Images** | Flip, crop, rotate, color shift, add noise (for vision models) |
| **Audio** | Speed change, background noise, pitch shift |

Cautions:

- **Check that labels stay valid.** Swapping "not good" for a synonym of "good" flips sentiment; flipping an image of a "6" may make a "9".
- **Do not overdo it**: heavy perturbation produces unnatural inputs.
- **Augmented copies are not independent examples.** Keep all variants of one source example in the same split, or you leak information from train to test.

## Noise injection for robustness

Add typos, OCR-like errors, speech-recognition errors, or formatting noise so the model handles messy real inputs. Use noise that mirrors what real users produce.

## Simulation

Generate data by running a model of the world:

- **Simulated environments** for agents and robotics, producing trajectories and outcomes.
- **Programmatic simulators** for transactions, sensor readings, or logs, including injected failures.
- **Game and puzzle engines** that produce problems with exact solutions.
- **Synthetic users** that follow scripts to create conversations (a precursor to using models as simulated users).

Simulation gives **perfect labels** and rare events, but the **sim-to-real gap** is the risk: if the simulator differs from reality, the model learns the simulator's quirks. Validate on real data.

## Programmatic verification

Whenever an answer can be checked by code, use that to your advantage:

- Generate **arithmetic or logic problems** and compute answers exactly.
- Generate **code tasks with unit tests** and keep only solutions that pass.
- Generate **structured outputs** and keep those that validate against a schema.

Verifiable generation is one of the most reliable ways to get high-quality synthetic data.

## Combining with real data

A common recipe:

1. Start from a **real seed set**.
2. **Augment** with perturbations and templates to widen coverage.
3. **Filter** for validity and duplicates ([Clean and Filter Data](ch08_3_3_clean_and_filter_data.md), [Deduplicate Data](ch08_3_2_deduplicate_data.md)).
4. **Mix** with real data, and keep a real held-out set for evaluation.

## Takeaways

- Templates and rules give control and known labels but risk low diversity.
- Perturbation, back-translation, and noise add variety if labels stay valid; keep variants of one source in one split.
- Simulation and programmatic verification give reliable labels, but validate on real data to catch the sim-to-real gap.

## Self-check questions

1. A template has 3 item values and 3 date values. How many distinct inputs does it produce?
2. Give an augmentation that changes a label by accident.
3. Why should all augmented variants of one example stay in the same data split?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): cleaning, dedup, formats, and splits for an SFT dataset.
- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): a hand-labeled seed set to build on.

Next: [AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md)
