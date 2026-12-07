# 3.6 Summary

[Book index](../../ai_engineering_book.md) · Previous: [The Future of Comparative Evaluation](ch03_5_2_the_future_of_comparative_evaluation.md) · Next: [Chapter 4: Evaluation Criteria](../ch04/ch04_1_evaluation_criteria.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 3 in one paragraph

Evaluating foundation models is hard because outputs are open-ended, strong models make errors subtle, models are black boxes, and benchmarks saturate or leak. No single method suffices. Language modeling metrics (entropy, cross entropy, bits-per-byte, perplexity) measure how well a model predicts text and are useful for training and data work. Exact evaluation (functional correctness and similarity to references) is reliable where answers can be checked. AI judges extend evaluation to subjective qualities at scale but carry bias and inconsistency. Comparative evaluation captures human preference and produces rankings, but says little about absolute quality for your task.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Challenges of Evaluating Foundation Models](ch03_1_challenges_of_evaluating_foundation_models.md) | Open-ended outputs, harder-to-judge strong models, black boxes, contamination, under-investment |
| [Understanding Language Modeling Metrics](ch03_2_understanding_language_modeling_metrics.md) | Chain from entropy to perplexity; proxies for prediction quality |
| [Entropy](ch03_2_1_entropy.md) | Average surprise of the data; the floor for any model |
| [Cross Entropy](ch03_2_2_cross_entropy.md) | Entropy plus KL divergence; the training loss |
| [Bits-per-Character and Bits-per-Byte](ch03_2_3_bits_per_character_and_bits_per_byte.md) | Normalize across tokenizers |
| [Perplexity](ch03_2_4_perplexity.md) | Exponentiated cross entropy; effective number of choices |
| [Perplexity Interpretation and Use Cases](ch03_2_5_perplexity_interpretation_and_use_cases.md) | Useful for training, contamination, filtering; weak after post-training |
| [Exact Evaluation](ch03_3_exact_evaluation.md) | Unambiguous scoring where correctness is mechanical |
| [Functional Correctness](ch03_3_1_functional_correctness.md) | Run the output; tests, pass@k, sandboxes |
| [Similarity Against Reference Data](ch03_3_2_similarity_measurements_against_reference_data.md) | Exact, lexical, and semantic similarity; reference quality |
| [Introduction to Embedding](ch03_3_3_introduction_to_embedding.md) | Vectors that place similar meaning close; cosine similarity |
| [AI as a Judge](ch03_4_ai_as_a_judge.md) | Model-based scoring, to be calibrated like an instrument |
| [Why AI as a Judge?](ch03_4_1_why_ai_as_a_judge.md) | Scale, flexibility, no reference needed |
| [How to Use AI as a Judge](ch03_4_2_how_to_use_ai_as_a_judge.md) | Rubrics, structured output, validation against humans |
| [Limitations of AI as a Judge](ch03_4_3_limitations_of_ai_as_a_judge.md) | Inconsistency, bias, drift, non-standard criteria |
| [What Models Can Act as Judges?](ch03_4_4_what_models_can_act_as_judges.md) | General models, reward and preference models, panels |
| [Ranking Models with Comparative Evaluation](ch03_5_ranking_models_with_comparative_evaluation.md) | Pairwise comparison, Elo-style and Bradley-Terry ratings |
| [Challenges of Comparative Evaluation](ch03_5_1_challenges_of_comparative_evaluation.md) | Preference is not correctness; prompts differ from yours |
| [The Future of Comparative Evaluation](ch03_5_2_the_future_of_comparative_evaluation.md) | Complement exact and judge methods; run private A/B tests |

## Ideas to remember

1. Evaluation is core engineering, not a final step; use several methods together.
2. Entropy is the data's unpredictability; cross entropy is the model's cost; perplexity is its exponent (match log bases).
3. Compare language models with bits-per-byte when tokenizers differ.
4. Perplexity is useful for base-model work and weak for judging assistants.
5. Prefer exact evaluation when correctness can be checked: tests, matches, schemas.
6. Reference-based similarity needs good references and a threshold chosen with human checks.
7. Embeddings plus cosine similarity capture meaning, not correctness.
8. AI judges need precise rubrics, small scales, structured output, and validation against human labels.
9. Control judge bias (position, verbosity, self-preference) and version the judge setup.
10. Rankings from comparisons are for shortlisting; decide with your own prompts and thresholds.

## What comes next

Chapter 4 turns these methods into practice: evaluation criteria for applications, model selection (including build versus buy and public benchmarks), and designing an evaluation pipeline for a whole system.

## Self-check questions (whole chapter)

1. For a customer-support bot, which evaluation method would you assign to each quality: correct policy answer, faithful to the knowledge base, polite tone, and which of two prompts is better?
2. Explain why perplexity is a poor choice for ranking assistant models.
3. Describe how you would validate an AI judge before using its scores.
4. List three reasons a leaderboard rank might not predict performance in your product.

## Hands-on tie-in with this roadmap

- [Day 25: Eval harness v1](../../days/day22_day28/day25.md) and [Day 82: Generation eval](../../days/day78_day84/day82.md): apply exact evaluation and calibrated judges to your own pipeline.
- [Day 37: Review + metrics](../../days/day36_day42/day37.md): precision, recall, F1, and choosing metrics per problem.

Next: [Chapter 4: Evaluation Criteria](../ch04/ch04_1_evaluation_criteria.md)
