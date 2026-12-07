# 5.1.3 System Prompt and User Prompt

[Book index](../../ai_engineering_book.md) · [Introduction to prompting](ch05_1_introduction_to_prompting.md) · Previous: [In-Context Learning: Zero-Shot and Few-Shot](ch05_1_2_in_context_learning_zero_shot_and_few_shot.md) · Next: [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the roles in a model request and how developer instructions differ from user input.

## The roles

Chat-style APIs structure input as a list of messages with roles:

| Role | Written by | Purpose |
|------|------------|---------|
| **System** | The developer | Sets the model's role, rules, tone, boundaries, and format for the whole conversation |
| **User** | The end user (or your application on their behalf) | The request or question for this turn |
| **Assistant** | The model (or your examples of the model's replies) | Earlier replies; also used to show examples |
| **Tool / function** | Your code | Results of tool calls returned to the model |

Provider APIs differ in how they place the system prompt (a separate field or the first message) and in role names. Check current documentation.

## System prompt

Holds the **standing instructions** that should apply across turns:

- Persona and tone ("You are a patient math tutor").
- Task rules and constraints (format, length, allowed topics).
- Policies (what to refuse, how to escalate).
- Tool descriptions and usage rules.
- Background knowledge or style guides.

Because it is sent with every request, it **adds tokens each time**; keep it focused. Stable system prompts are also good candidates for prefix reuse when a provider supports it.

## User prompt

Holds the **specific request** for this turn plus any content the user supplied or the application added (retrieved documents, form data). It changes from request to request.

## Why separate them

- **Clarity:** durable rules are kept apart from changing input.
- **Priority:** models are usually trained to give the system prompt more weight than user text, so system rules tend to hold when users ask for something conflicting. This helps, but it is **not a guarantee** (see [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md)).
- **Maintainability:** you can change the system prompt without touching user-facing logic, and version it separately.

## How the model actually sees them

Internally, the roles are formatted into a single token sequence with special markers, and the model predicts a continuation. There is no hard technical wall between system and user text. That is why instruction priority is a trained tendency rather than an enforced rule, and why security should not rely on the system prompt alone.

## Practical guidelines

- Put **non-negotiable rules and role** in the system prompt, and **task-specific input** in the user message.
- Keep the system prompt **short, clear, and testable**; remove instructions that no test depends on.
- Do **not store secrets** (keys, credentials, private data) in a system prompt; assume it can be extracted.
- **Delimit** user-provided or retrieved content so it is not mistaken for instructions.
- Test conflicting situations: a user asking the model to ignore its rules.
- For multi-turn chat, remember the model has **no memory** beyond what you resend; conversation history is part of the prompt.

## Takeaways

- System prompts hold standing rules from the developer; user prompts hold the current request.
- Role priority is a trained tendency, not a security boundary.
- Keep system prompts focused and free of secrets.

## Self-check questions

1. What belongs in a system prompt and what in a user prompt?
2. Why is the system prompt not a reliable security mechanism?
3. Why should you avoid putting credentials in a system prompt?

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): the system, user, and assistant roles and the no-memory property.
- [Day 11: Prompting basics](../../days/day8_day14/day11.md): role and explicit rules in prompt variants.

Next: [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md)
