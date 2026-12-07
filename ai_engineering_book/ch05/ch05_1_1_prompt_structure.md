# 5.1.1 Prompt Structure

[Book index](../../ai_engineering_book.md) · [Introduction to prompting](ch05_1_introduction_to_prompting.md) · Previous: [Introduction to Prompting](ch05_1_introduction_to_prompting.md) · Next: [In-Context Learning: Zero-Shot and Few-Shot](ch05_1_2_in_context_learning_zero_shot_and_few_shot.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know the parts a prompt is made of, so you can build and debug prompts deliberately.

## The parts of a prompt

| Part | Purpose | Example |
|------|---------|---------|
| **Task description** | What the model should do, its role, and the audience | "You summarize customer emails for a support team." |
| **Instructions and constraints** | Rules, format, length, things to avoid | "Use at most three bullet points. Do not include personal data." |
| **Examples** | Sample inputs and ideal outputs (see the next note) | Two or three input/output pairs |
| **Context** | Information the model needs: documents, records, conversation history | Retrieved articles, a customer record |
| **The input / the task instance** | The specific item to handle now | The email to summarize |
| **Output indicator** | A cue about where and how the answer starts | "Summary:" or a JSON opening |

Not every prompt needs every part. Simple tasks may need only an instruction and an input; complex ones use all of them.

## Example layout

```text
[Role and task]
You are a support analyst. Classify each ticket into exactly one category.

[Rules]
Categories: billing, shipping, account, other.
If unsure, use "other". Answer with the category name only.

[Examples]
Ticket: "I was charged twice."  -> billing
Ticket: "Where is my package?" -> shipping

[Input]
Ticket: "{ticket_text}"

[Output cue]
Category:
```

## Delimiters and structure

Separate parts clearly so the model can tell instructions from data:

- Use **labeled sections**, XML-style tags, or fenced blocks, for example `<ticket>...</ticket>`.
- Keep the **same delimiters** across prompts; consistency helps both you and the model.
- Delimiting untrusted input also reduces confusion between instructions and content (see [Defenses Against Prompt Attacks](ch05_3_4_defenses_against_prompt_attacks.md)).

## Ordering

- Put **stable parts first** (role, rules, examples) and **variable parts last** (the input). This helps readability, and some providers can reuse a repeated prefix to reduce cost and latency; check current provider documentation.
- Restate **critical constraints near the end** for long prompts, since models can pay less attention to material in the middle of a long context (see [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md)).
- Place the **question or task after long documents** when the task depends on them.

## Format of the model's input matters

Models are trained on specific message formats (roles such as system, user, assistant). Sending text in the wrong template can degrade results, especially for open models. Use the provider's chat message format or the model's documented template instead of building raw strings by hand.

## Treat prompts as code

Prompts are artifacts with parameters (the variable parts) and versions. Build them with templates and test them (see [Organize and Version Prompts](ch05_2_7_organize_and_version_prompts.md)).

## Takeaways

- A prompt combines task description, constraints, examples, context, input, and an output cue.
- Use clear delimiters and a consistent order: stable first, variable last.
- Use the model's expected message format.

## Self-check questions

1. List five parts of a prompt.
2. Why delimit the input from the instructions?
3. Why put stable content before variable content?

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md): role, rules, delimiters, output format, and examples across five variants.

Next: [In-Context Learning: Zero-Shot and Few-Shot](ch05_1_2_in_context_learning_zero_shot_and_few_shot.md)
