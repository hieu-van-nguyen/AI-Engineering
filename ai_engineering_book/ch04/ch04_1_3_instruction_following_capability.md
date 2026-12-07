# 4.1.3 Instruction-Following Capability

[Book index](../../ai_engineering_book.md) · [Evaluation criteria](ch04_1_evaluation_criteria.md) · Previous: [Generation Capability](ch04_1_2_generation_capability.md) · Next: [Cost and Latency](ch04_1_4_cost_and_latency.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Measure how reliably a model does exactly what the prompt asks, especially for formats and constraints.

## Why it matters

Applications depend on models obeying instructions: return JSON with these fields, answer in three bullet points, stay under a word limit, never mention a competitor, reply in a given language, speak as a given persona. A model that is knowledgeable but ignores constraints breaks pipelines and user experiences.

A model can be strong on domain and generation quality and still be poor at instruction following, so measure it separately.

## Kinds of instructions to test

| Kind | Examples |
|------|----------|
| **Format** | Valid JSON, a specific schema, markdown table, numbered list |
| **Length** | At most N words, exactly three bullets, one sentence |
| **Content inclusion or exclusion** | Include a keyword, avoid a topic, cite sources |
| **Style and tone** | Formal, friendly, plain language |
| **Language** | Reply in the user's language, or in a fixed one |
| **Role and persona** | Behave as a support agent, a tutor, or a character; stay in role |
| **Structure and order** | Answer first, then explanation; follow a template |
| **System-prompt rules** | Refuse out-of-scope requests, apply policy, keep confidentiality |
| **Multi-step** | Perform several instructions in one request, in order |

## How to evaluate

### Programmatically verifiable instructions
Many constraints can be checked by code: parse the JSON, count words, check that a keyword is present, test a regular expression, confirm the language. This gives exact, cheap, repeatable scores. Public instruction-following benchmarks use this idea with automatically checkable constraints. (Check current benchmark descriptions before citing any.)

### Criteria-based judging
For fuzzier instructions (tone, role play, "be concise but complete"), use an AI judge with a **checklist**: one yes/no question per instruction, instead of one blended score. See [How to Use AI as a Judge](../ch03/ch03_4_2_how_to_use_ai_as_a_judge.md).

### Role-play and persona checks
Write conversations that try to pull the model out of character or out of scope, and check whether it stays within its instructions, using rubrics or judges.

## Build your own instruction test set

1. Collect the real instructions in your prompts and system prompt.
2. For each, write inputs designed to **tempt violation**: edge cases, conflicting requests, long inputs.
3. Attach an automatic check, or a checklist item for a judge.
4. Add **combinations** of instructions; failures often grow when several constraints apply at once.
5. Report a **compliance rate per instruction** and an all-instructions-satisfied rate.

## Related techniques

- Clear, explicit prompts and examples (see the prompt engineering chapter).
- Structured-output features and validation (see [Structured Outputs](../ch02/ch02_4_4_structured_outputs.md)).
- Retry or repair when a check fails.
- Finetuning for consistent format and style, if prompting is not enough.

## Takeaways

- Instruction following is a separate capability: test it directly with checkable constraints and checklists.
- Combined instructions fail more often than single ones; test combinations.
- Turn compliance into a per-instruction metric so you can see what breaks.

## Self-check questions

1. Give three instructions you can verify with code and one that needs a judge.
2. Why test combinations of instructions?
3. Why use a checklist rather than a single quality score for a judge?

## Hands-on tie-in with this roadmap

- [Day 15: Structured output](../../days/day15_day21/day15.md): schema-valid output with validation.
- [Day 108: Guardrails](../../days/day106_day112/day108.md): input and output validation, allow-lists, and schema checks.

Next: [Cost and Latency](ch04_1_4_cost_and_latency.md)
