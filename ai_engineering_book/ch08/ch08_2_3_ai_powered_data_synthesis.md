# 8.2.3 AI-Powered Data Synthesis

[Book index](../../ai_engineering_book.md) · [Augmentation and synthesis](ch08_2_data_augmentation_and_synthesis.md) · Previous: [Traditional Data Synthesis Techniques](ch08_2_2_traditional_data_synthesis_techniques.md) · Next: [Model Distillation](ch08_2_4_model_distillation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn how to use models to generate and verify training and evaluation data, and how to keep the result trustworthy.

## Safety and policy first

- Use your **approved model gateway and approved tools**. Do not send confidential, customer, or personal data to external APIs.
- **Check the provider's terms** before training a model on its outputs.
- Keep API keys in `.env` (gitignored), never in code or Git.

## What models can generate

| Kind of data | How |
|--------------|-----|
| **Instructions** | Ask a model to write realistic user requests from a topic list, a persona, or a seed set |
| **Responses** | Have a (stronger) model answer the instructions |
| **Paraphrases and rewrites** | Vary phrasing, tone, and format of existing examples |
| **Grounded question and answer pairs** | Generate questions from documents, with the source passage kept as evidence |
| **Multi-turn conversations** | Two model roles (user and assistant) talk, optionally with tools |
| **Tool-use traces** | Generate calls and results for APIs, then verify against a real or mocked tool |
| **Reasoning traces** | Step-by-step solutions, filtered by whether the final answer is correct |
| **Preference pairs** | Generate several responses, then rank them with a judge or rules |
| **Evaluation cases** | Edge cases and adversarial prompts, reviewed by humans |
| **Labels** | A model labels unlabeled text, with human review of a sample |

## A typical pipeline

```
1. Seeds         real examples, documents, schemas, taxonomy of topics and task types
2. Generate      prompt a model with seeds + instructions + diversity controls
3. Verify        rules, code execution, schema checks, retrieval-grounding, judge models
4. Filter        drop failures; score and keep the best
5. Deduplicate   remove repeats and near-duplicates
6. Human audit   read a random sample; estimate the error rate
7. Train         mix with real data
8. Evaluate      on real, human-checked held-out data
```

## Getting diversity

Models drift toward typical outputs, so push for variety:

- **Taxonomy-driven prompts:** enumerate topics, subtopics, tasks, personas, and difficulty levels, then generate for each combination.
- **Seed rotation:** show a few different real examples in each prompt.
- **Attribute injection:** vary tone, length, format, and user expertise explicitly.
- **Evolving instructions:** ask the model to make an instruction harder, more specific, or more constrained, creating a ladder of difficulty.
- **Higher sampling randomness** within reason ([Sampling](../ch02/ch02_4_sampling.md)).
- **Multiple generator models** to avoid a single style.
- **Dedup and cluster** to find collapsed regions and regenerate there.

## Verification

Generated data needs checks, ordered from most to least reliable:

| Check | Example |
|-------|---------|
| **Execution** | Run generated code against tests; solve the problem and compare answers |
| **Schema and rules** | Validate structured output; enforce length and required fields |
| **Grounding** | Verify the answer is supported by the source passage |
| **Consistency** | Generate multiple times and keep items where answers agree |
| **Judge models** | A second model scores quality against a rubric (calibrate against humans first; [AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md)) |
| **Human review** | Spot checks, and full review for the most important data |

Using a different model, or different prompts, for generation and judging reduces correlated blind spots.

### Worked example: yield of a pipeline

Generate 1,000 candidates. Deduplication removes 15%, leaving 850. A quality filter then removes 20% of those, leaving **680** usable examples, a 68% overall yield (illustrative numbers). Plan generation volume with the expected yield in mind, and **measure the real yield**, because a very low one means the prompts need work.

## Special cases

### Self-improvement loops
A model generates data, filters it with a verifier, and is trained on the survivors, then repeats. This works best when answers are **verifiable** (code, math, structured tasks). Without a strong verifier, errors accumulate.

### Synthetic evaluation data
Useful for scale, but **a human-checked core set** should anchor evaluation. Watch for the generator and the model under test sharing biases.

### Synthetic data for retrieval and RAG
Generate questions per document chunk to build retrieval evaluation sets, then have people review a sample ([Day 76: Retrieval eval set](../../days/day71_day77/day76.md)).

## Pitfalls

- Treating generated data as ground truth without auditing it.
- **Prompts that leak the answer** or style (for example, always starting "Sure!").
- **Collapse onto a few topics** because the prompt did not enforce variety.
- **Training and testing on data from the same generator**, which inflates scores.
- Ignoring **license and terms** of the generator model.
- Putting **sensitive real records** into the generation prompt.

## Takeaways

- Models can generate instructions, responses, conversations, tool traces, preference pairs, labels, and test cases.
- Pipeline: seed, generate, verify, filter, deduplicate, audit, train, evaluate on real data.
- Drive diversity deliberately, verify with execution and rules first, and keep humans in the loop.

## Self-check questions

1. Outline a pipeline that produces 500 grounded question and answer pairs from company documents.
2. List three ways to increase diversity of generated instructions.
3. Why does verifiable output make self-improvement loops safer?

## Hands-on tie-in with this roadmap

- [Day 76: Retrieval eval set](../../days/day71_day77/day76.md): synthetic questions plus human checking.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a strong model labels data for a smaller one.
- [Day 137: Data protection](../../days/day134_day140/day137.md): keep sensitive data out of generation prompts.

Next: [Model Distillation](ch08_2_4_model_distillation.md)
