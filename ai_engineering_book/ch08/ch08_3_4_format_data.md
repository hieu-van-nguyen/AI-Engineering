# 8.3.4 Format Data

[Book index](../../ai_engineering_book.md) · [Data processing](ch08_3_data_processing.md) · Previous: [Clean and Filter Data](ch08_3_3_clean_and_filter_data.md) · Next: [Summary](ch08_4_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Put examples into the exact structure the model and training framework expect, since format mistakes quietly ruin finetuning.

## Why format matters

A model is trained on token sequences. If the training format differs from the format used at inference time (different roles, separators, system prompt, or template), the model sees something it was not trained on, and quality drops. **Match the training format to production, and match the model's expected chat template.**

## Common record shapes

| Shape | Fields | Used for |
|-------|--------|----------|
| **Prompt and completion** | `prompt`, `completion` | Simple instruction or completion tasks |
| **Chat messages** | A list of messages, each with a `role` (system, user, assistant, and sometimes tool) and `content` | Chat models, multi-turn dialogue, tool use |
| **Instruction, input, output** | `instruction`, optional `input`, `output` | Classic instruction datasets |
| **Preference pair** | `prompt`, `chosen`, `rejected` | Preference finetuning ([Preference Finetuning](../ch02/ch02_3_2_preference_finetuning.md)) |
| **Raw text** | `text` | Continued pretraining |
| **Classification** | `text`, `label` | Task-specific classifiers |

### Example record (chat messages, JSON Lines, one record per line)

```json
{"messages": [
  {"role": "system", "content": "You are a support assistant. Answer in two sentences."},
  {"role": "user", "content": "How do I reset my password?"},
  {"role": "assistant", "content": "Open Settings, choose Security, and select Reset password. A link will be emailed to you."}
]}
```

A **JSON Lines** file stores one JSON object per line, which streams well and is easy to append to and diff.

## Apply the model's chat template

Chat models are trained with a specific way of turning messages into a single token sequence, including special markers for roles and turn boundaries. These markers differ between models.

- **Check the model card and the tokenizer's documentation** for the expected template; do not hand-write markers from memory.
- **Use the tokenizer's own template function** in your training stack, so the format is applied consistently.
- **Use the same template at inference** as in training.
- Mixing templates (for example, training on one model's format and then switching base models) usually requires reformatting the data.

## Decide what the loss covers

In supervised finetuning you choose which tokens count toward the loss:

- **Response-only loss:** the model learns to produce answers, not to repeat prompts. A common default.
- **Full-sequence loss:** also learns the prompt text; sometimes useful for domain text, but can waste capacity on prompts.
- For **multi-turn** data, decide whether to train on all assistant turns or only the last one.

Many training libraries support masking; test the effect on your task ([Finetuning Tactics](../ch07/ch07_4_3_finetuning_tactics.md)).

## Tokenization and length

- **Count tokens with the target tokenizer**; characters and words are poor proxies.
- **Truncation:** know what your framework does when examples exceed the maximum length. Silent truncation can cut off the response, teaching the model to stop mid-sentence.
- **Packing:** some setups pack several short examples into one sequence to reduce padding; make sure examples do not leak across boundaries and that masks are right.
- **End-of-sequence markers:** the model must learn when to stop, so ensure the end marker is present and trained on.

## Structured and tool-use data

- Keep **tool schemas, calls, and results** in consistent formats, with valid JSON in arguments ([Structured Outputs](../ch02/ch02_4_4_structured_outputs.md)).
- Include the **tool results** in the conversation, and decide whether the loss covers them (usually not).
- Validate that every tool call parses against its schema.

## Splits and metadata

- Create **train, validation, and test** files, after deduplication, with the same format.
- Keep a **stable ID** per example and, in a separate field or file, **metadata** (source, date, license, annotator or generator, guideline version).
- Store a **dataset card**: purpose, sources, processing steps, known limits, version.

## Validate the formatted data

Automate checks, and run them every time:

1. Every record **parses** and contains the required fields.
2. **Roles alternate** correctly, and each record ends with an assistant turn if that is what you train on.
3. **No empty** contents.
4. **Token lengths** are within limits; count how many examples would be truncated.
5. **Render a handful of examples through the real template** and read the resulting text and the loss mask.
6. **Round trip**: decode a tokenized example back to text and compare.
7. **Run a tiny training pass** (a few steps on a few examples) to catch errors before a long job.

## Common mistakes

- Training in one format and serving in another.
- Silent truncation that removes the answer.
- Forgetting the end-of-sequence marker.
- Training on prompt tokens when intended to train on responses only (or the reverse).
- Leaving system prompts out of training although production uses them.
- Mixing formats within one dataset.
- Not versioning the formatted output.

## Takeaways

- Format must match production and the model's chat template; use the tokenizer's template and check the model card.
- Choose record shape (prompt and completion, chat messages, preference pairs, raw text), the loss mask, and handling of length and end markers deliberately.
- Validate with automated checks, render real examples, and run a tiny training pass before the full run.

## Self-check questions

1. Why use the tokenizer's template function instead of writing role markers by hand?
2. What can go wrong when examples are silently truncated?
3. List four automated checks to run on a formatted dataset.

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): formats and splits for an SFT dataset.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md): train with a framework that applies the template.

Next: [Summary](ch08_4_summary.md)
