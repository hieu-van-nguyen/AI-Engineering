# 2.4.4 Structured Outputs

[Book index](../../ai_engineering_book.md) · [Sampling](ch02_4_sampling.md) · Previous: [Test Time Compute](ch02_4_3_test_time_compute.md) · Next: [The Probabilistic Nature of AI](ch02_4_5_the_probabilistic_nature_of_ai.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn the ways to make a model return output in a reliable machine-readable shape, such as JSON that matches a schema.

## Why structure matters

Free-form text is fine for people, but software needs predictable fields. Typical needs:

- **Extraction:** turn text into typed records.
- **Classification and routing:** return one label from a fixed list.
- **Tool and API calls:** produce arguments that a program can execute.
- **Pipelines:** feed one model's output into another step.

A single malformed bracket or missing field can break the whole pipeline.

## Techniques, from lightest to strongest

| Technique | How it works | Strength | Weakness |
|-----------|--------------|----------|----------|
| **Prompting** | Describe the format and show examples | Easy | No guarantee; occasional drift |
| **Post-processing and repair** | Parse the output, fix common mistakes (extra prose, missing quotes), or ask the model to repair | Cheap safety net | Cannot fix every case |
| **Validation with retry** | Validate against a schema; on failure, send the error back and try again | Robust in practice | Extra cost and latency |
| **Provider structured-output or JSON modes** | The API enforces JSON or a supplied schema | Strong guarantees of shape | Check which schema features are supported; shape is valid, content may still be wrong |
| **Constrained decoding** | At each step only tokens that keep the output valid under a grammar or schema are allowed | Valid by construction | Needs support in the serving stack; limits on complex schemas |
| **Finetuning** | Train on examples of the desired format | Consistent style and format | Needs data and effort |

Check current provider documentation for which options exist and their limits.

## Valid shape is not valid content

A response can match the schema and still be wrong: a plausible but incorrect date, an invented ID, or a misclassified label. Add checks beyond the format:

- Range and type checks, enumerations, and cross-field rules.
- Verification against a source of truth where possible.
- Confidence signals or human review for low-confidence cases.
- Evaluation of field-level accuracy against labeled data.

## Design tips

- Keep schemas **simple and flat**; deeply nested or very large schemas fail more often.
- Use clear field names and short descriptions; they act as instructions.
- Provide enumerations for fixed choices, and allow an explicit "unknown" or null value so the model need not guess.
- Put reasoning fields before answer fields if you want the model to think before committing, when the schema allows it.
- Log invalid outputs; they show what to improve in prompts or schemas.
- Handle truncation: if the output hits the token limit, the structure will be incomplete.

## Takeaways

- Reliable structure comes from layers: clear prompts, enforced formats where available, validation, and retries.
- Schema-valid does not mean correct; verify content too.
- Simple schemas and explicit "unknown" options reduce errors.

## Self-check questions

1. Name three techniques for getting structured output and one weakness of each.
2. Why can a perfectly valid JSON response still be wrong?
3. How does constrained decoding guarantee valid output?

## Hands-on tie-in with this roadmap

- [Day 15: Structured output](../../days/day15_day21/day15.md): extract typed objects with pydantic validation.
- [Day 16: Failure handling](../../days/day15_day21/day16.md): repair and retry loops with metrics.

Next: [The Probabilistic Nature of AI](ch02_4_5_the_probabilistic_nature_of_ai.md)
