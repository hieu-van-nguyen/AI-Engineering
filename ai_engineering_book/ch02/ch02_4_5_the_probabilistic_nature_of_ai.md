# 2.4.5 The Probabilistic Nature of AI

[Book index](../../ai_engineering_book.md) · [Sampling](ch02_4_sampling.md) · Previous: [Structured Outputs](ch02_4_4_structured_outputs.md) · Next: [Summary](ch02_5_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why model output varies and can be wrong, and how to design applications that cope with it.

## Probabilistic by design

Because tokens are sampled from a distribution, the system is **probabilistic**. This gives creativity and flexibility, but also two classic problems: inconsistency and hallucination.

## Inconsistency

The same input can give different outputs, and small input changes can cause large output changes.

Typical symptoms:

- **Same prompt, different answers** across runs.
- **Rephrased prompt, different answer** even when meaning is the same.
- **Different results after a model update.**

Why temperature zero is not a full fix:

- Floating-point arithmetic and parallel execution can lead to slightly different scores, and near-ties may resolve differently.
- Requests may be batched differently on the provider side.
- Provider-side changes or routing may alter behavior.
- Seed options, when available, improve repeatability but usually do not promise identical output.

### Ways to reduce and manage inconsistency

- Use low temperature and fixed parameters for tasks that need repeatability.
- Pin the model version where the provider allows it.
- Cache outputs for identical inputs when consistency matters.
- Constrain output formats and use clear, specific prompts.
- Evaluate with **multiple runs** and report variation, not a single sample.
- Write tests that check properties (valid format, contains required fields, passes rubric) instead of exact strings.

## Hallucination

A **hallucination** is output that sounds plausible but is false, unsupported, or invented, such as fake citations, wrong dates, or nonexistent functions.

Explanations proposed for why it happens (verify details against the book and current research):

- **Compounding.** Once the model emits a wrong statement, it tends to continue consistently with it, building on the mistake instead of correcting it.
- **Imitation without knowledge.** If training or finetuning data include answers written by someone who knew facts the model does not, the model may learn to answer confidently regardless of what it actually knows.
- **Pattern completion.** The model is optimized to produce plausible text, not to check truth.
- **Missing or outdated knowledge**, which retrieval can supply.

### Ways to reduce and manage hallucination

| Approach | Idea |
|----------|------|
| **Grounding with retrieval or tools** | Give the model source text or let it look things up, and require answers to cite them |
| **Prompting for honesty** | Allow "I don't know" and ask for evidence |
| **Verification** | Check outputs against sources, run code, or use a second pass or judge |
| **Smaller scope** | Constrain the task so the model has less room to invent |
| **Better models and post-training** | Newer models often hallucinate less, but not never |
| **Human review** | For high-stakes cases |
| **Evaluation** | Measure faithfulness on a test set, and monitor in production |

## Design mindset

- Assume outputs are **usually right, sometimes wrong, occasionally confident and wrong**.
- Make errors cheap to catch and cheap to fix: validations, confirmations, previews, undo.
- Show sources and uncertainty to users where it helps.
- Treat variance as a quality dimension to measure, alongside accuracy.

## Takeaways

- Sampling makes behavior probabilistic: expect inconsistency and hallucination.
- Temperature zero reduces but does not eliminate variation.
- Ground answers, verify outputs, evaluate across multiple runs, and design for graceful failure.

## Self-check questions

1. Give two reasons temperature zero may still produce different outputs.
2. Describe two proposed causes of hallucination.
3. List three design measures that make a system robust to occasional wrong answers.

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): why the same prompt differs, and why temperature 0 can still vary.
- [Day 20: Testing LLM code](../../days/day15_day21/day20.md): deterministic tests with fakes, plus property checks.
- [Day 82: Generation eval](../../days/day78_day84/day82.md): faithfulness and groundedness checks.
- [Day 106: Eval harness](../../days/day106_day112/day106.md): repeat runs to measure variance.

Next: [Summary](ch02_5_summary.md)
