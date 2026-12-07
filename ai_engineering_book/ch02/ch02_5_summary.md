# 2.5 Summary

[Book index](../../ai_engineering_book.md) · Previous: [The Probabilistic Nature of AI](ch02_4_5_the_probabilistic_nature_of_ai.md) · Next: [Chapter 3: Challenges of Evaluating Foundation Models](../ch03/ch03_1_challenges_of_evaluating_foundation_models.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 2 in one paragraph

A foundation model's behavior comes from its training data, its architecture and size, how it was post-trained, and how you sample from it. Data determines coverage, languages, and gaps. The Transformer and scaling choices determine capability, cost, and context limits. Post-training (supervised finetuning, then preference finetuning) turns a raw text predictor into an assistant. Sampling turns probabilities into text and brings inconsistency and hallucination, which applications must manage rather than ignore.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Training Data](ch02_1_training_data.md) | Behavior mirrors data: coverage, cutoff, bias, contamination |
| [Multilingual Models](ch02_1_1_multilingual_models.md) | Uneven language quality, higher token cost, evaluate each language |
| [Domain-Specific Models](ch02_1_2_domain_specific_models.md) | Escalate from prompting to retrieval, finetuning, domain models |
| [Modeling](ch02_2_modeling.md) | Architecture and size shape cost, speed, and context |
| [Model Architecture](ch02_2_1_model_architecture.md) | Transformer attention, prefill vs decode, KV cache, MoE |
| [Model Size](ch02_2_2_model_size.md) | Parameters, data, and compute; scaling laws; limits to scaling |
| [Post-Training](ch02_3_post_training.md) | Turning a predictor into an assistant |
| [Supervised Finetuning](ch02_3_1_supervised_finetuning.md) | Imitation of demonstrations; data quality dominates |
| [Preference Finetuning](ch02_3_2_preference_finetuning.md) | RLHF, DPO, verifier rewards; reward hacking and sycophancy |
| [Sampling](ch02_4_sampling.md) | Logits to probabilities to tokens |
| [Sampling Fundamentals](ch02_4_1_sampling_fundamentals.md) | Greedy vs sampling, logprobs, stop conditions |
| [Sampling Strategies](ch02_4_2_sampling_strategies.md) | Temperature, top-k, top-p, penalties, stop sequences |
| [Test Time Compute](ch02_4_3_test_time_compute.md) | Best-of-N, voting, longer reasoning; needs verification |
| [Structured Outputs](ch02_4_4_structured_outputs.md) | Prompting, validation, constrained decoding, finetuning |
| [The Probabilistic Nature of AI](ch02_4_5_the_probabilistic_nature_of_ai.md) | Inconsistency and hallucination; design for variance |

## Ideas to remember

1. A model knows what its data showed; test it on your own languages, domains, and recency needs.
2. Non-English text and long contexts cost more tokens, time, and memory.
3. Attention is powerful and expensive in context length; decoding is sequential.
4. Size alone does not decide quality: data and training recipe matter, and smaller well-trained models can win on cost.
5. Post-training shapes behavior, tone, refusals, and format.
6. SFT imitates examples; preference finetuning optimizes better-versus-worse.
7. Sampling settings are free levers: temperature, top-p, stop sequences, token limits.
8. More compute at inference can improve answers if you can verify candidates.
9. Structure output with layers: format prompts, enforced schemas, validation, and retries.
10. Assume probabilistic behavior: ground, verify, evaluate across runs, and make errors cheap to catch.

## What comes next

Chapter 3 introduces evaluation methodology: why evaluating foundation models is hard, language-modeling metrics, exact evaluation, AI as a judge, and comparative ranking.

## Self-check questions (whole chapter)

1. Explain how a raw pretrained model becomes a chat assistant.
2. Pick an application and decide: which training-data gaps could hurt it, and how would you test for them?
3. For a task of your choice, choose sampling settings and justify them.
4. Describe one way to improve accuracy using test-time compute and what it would cost.
5. List the layers you would use to make JSON output reliable.

## Hands-on tie-in with this roadmap

- [Day 53: Model families](../../days/day50_day56/day53.md) and [Day 54: Pretraining & alignment](../../days/day50_day56/day54.md): consolidate this chapter into your own notes.
- [Day 15: Structured output](../../days/day15_day21/day15.md): practice the structured-output layers.

Next: [Chapter 3: Challenges of Evaluating Foundation Models](../ch03/ch03_1_challenges_of_evaluating_foundation_models.md)
