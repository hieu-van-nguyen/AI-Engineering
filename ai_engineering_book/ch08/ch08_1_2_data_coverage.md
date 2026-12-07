# 8.1.2 Data Coverage

[Book index](../../ai_engineering_book.md) · [Data curation](ch08_1_data_curation.md) · Previous: [Data Quality](ch08_1_1_data_quality.md) · Next: [Data Quantity](ch08_1_3_data_quantity.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Make sure the dataset spans the range of situations the model will face, not just the common ones.

## The idea

A model does well on inputs that resemble its training data and poorly on inputs that do not. **Coverage** is how well the dataset represents the real input space: topics, formats, lengths, languages, user types, difficulty levels, and edge cases. High quality does not help if a whole region of real usage is missing.

## Dimensions of diversity

| Dimension | Examples to vary |
|-----------|------------------|
| **Task type** | Question answering, summarization, extraction, classification, rewriting, reasoning, tool use |
| **Topic and domain** | Product areas, departments, subject matter |
| **Instruction style** | Short and long, polite and terse, with and without context, typos and slang |
| **Input format** | Plain text, tables, code, lists, pasted emails, noisy text from OCR |
| **Length** | Very short through your maximum context |
| **Language and locale** | Languages, dialects, units, date formats |
| **Difficulty** | Easy, typical, hard, ambiguous, adversarial |
| **Expected behavior** | Answer, refuse, ask for clarification, say "not found", call a tool |
| **User and context** | Different roles, permission levels, conversation lengths |

## Find the gaps

1. **List the dimensions** that matter for your application.
2. **Label a sample** of your data on each dimension (by hand, with rules, or with a model you have checked).
3. **Compare with real usage**: logs, tickets, or a pilot. Where do the two distributions differ?
4. **Look for missing and thin cells**, then collect or create data for them.

### Worked example: imbalance

A support-routing dataset has 1,000 examples: 700 billing, 250 shipping, 50 refund. Shares: 70%, 25%, 5%. If real traffic is closer to one third each, the model sees refunds far too rarely, and refund accuracy will probably lag. Options:

- Collect or write **more refund examples**.
- **Reweight or resample** during training (take care that oversampling does not simply repeat a few examples).
- **Measure per class**, since overall accuracy hides the weak class. (Illustrative figures.)

## Coverage is not the same as matching production

Matching the production distribution is a good default, but sometimes you should deliberately **over-represent**:

- **Rare but costly cases** (safety, legal, high-value customers).
- **Hard cases** where the model currently fails.
- **Behaviors that must be reliable**, such as refusing out-of-scope requests.

Keep the **evaluation set closer to the true distribution**, so scores reflect real performance even when training data is skewed on purpose.

## Diversity within a category

Ten phrasings of one question teach less than ten different questions. Watch for:

- **Template artifacts**: generated data where every instruction opens the same way.
- **Narrow sources**: all examples from one author, one department, or one model, which imprints a single style.
- **Near-duplicates** that inflate counts without adding information (see [Deduplicate Data](ch08_3_2_deduplicate_data.md)).

## Coverage and the other stages

- **Continued pretraining:** coverage means breadth of domains and languages in the text corpus.
- **SFT and preference data:** coverage means tasks, instruction styles, and behaviors.
- **Evaluation data:** coverage means every slice you plan to report (see [Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)).

## Takeaways

- Coverage asks whether the dataset spans real usage across tasks, topics, formats, lengths, languages, difficulty, and behaviors.
- Find gaps by labeling a sample on each dimension and comparing with production traffic.
- Over-represent rare, costly, or hard cases deliberately, but keep evaluation data close to reality.

## Self-check questions

1. List six dimensions along which a dataset can vary.
2. Why can overall accuracy hide a coverage problem?
3. When is it right to depart from the production distribution in training data?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): check the dataset's spread before training.
- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): pick realistic examples across slices.

Next: [Data Quantity](ch08_1_3_data_quantity.md)
