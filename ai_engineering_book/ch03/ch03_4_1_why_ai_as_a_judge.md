# 3.4.1 Why AI as a Judge?

[Book index](../../ai_engineering_book.md) · [AI as a judge](ch03_4_ai_as_a_judge.md) · Previous: [AI as a Judge](ch03_4_ai_as_a_judge.md) · Next: [How to Use AI as a Judge](ch03_4_2_how_to_use_ai_as_a_judge.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why teams reach for model-based judging and what it can offer over other methods.

## The advantages

### 1. Scale and speed
A judge can review thousands of outputs in minutes. Human review does not scale to every change, every day, or to live traffic sampling.

### 2. Lower cost per evaluation
Per item, a model call is far cheaper than paying experts or annotators. (Total cost is still real, especially with long inputs and strong models.)

### 3. No reference needed
Exact and similarity-based methods need reference answers. A judge can score an output with only the input, the output, and a rubric. This suits open-ended tasks where no single correct answer exists, and production traffic where there are no labels.

### 4. Flexible criteria
You can ask about almost any quality: "Is the answer polite?", "Does it stay within the provided context?", "Does it follow the style guide?", "Is it safe for children?". Changing the criterion means editing a prompt, not building a new metric.

### 5. Explanations
A judge can give reasoning with its score, which helps debugging and spotting systematic problems. (The reasoning is helpful but not guaranteed to be an accurate account of why the score was given.)

### 6. Works on many modalities
Models that accept images or other inputs can judge those as well, within their abilities.

### 7. Correlates with human judgment when well designed
With clear rubrics and a capable judge, results often track human ratings reasonably well, which is why it became popular. Always verify this for your own task.

## Typical applications

- **Quality scoring:** helpfulness, coherence, tone, completeness.
- **Faithfulness checks:** whether an answer is supported by retrieved sources.
- **Safety and policy checks:** harmful or disallowed content.
- **Pairwise comparison:** which of two prompt versions or models is better.
- **Pre-filtering for human review:** send only low-scoring or uncertain cases to people.
- **Monitoring:** continuous scoring of sampled production outputs.

## When not to use it

- When a **deterministic check** exists (tests, exact match, schema validation): use that; it is cheaper and reliable.
- When the judge cannot do the task itself well (very specialized expert content).
- When stakes are high and no human validation of the judge exists.

## Takeaways

- AI judges offer scale, low per-item cost, reference-free scoring, flexible criteria, and explanations.
- They suit open-ended qualities that exact methods cannot measure.
- Prefer exact checks when they exist; validate judges against humans otherwise.

## Self-check questions

1. List three advantages of AI judges over human review.
2. Give an example of a task where a deterministic check is better than a judge.
3. Why can a judge score outputs when there is no reference answer?

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): faithfulness and answer relevance with judges.

Next: [How to Use AI as a Judge](ch03_4_2_how_to_use_ai_as_a_judge.md)
