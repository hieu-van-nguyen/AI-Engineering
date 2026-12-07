# 5.3 Defensive Prompt Engineering

[Book index](../../ai_engineering_book.md) · Previous: [Organize and Version Prompts](ch05_2_7_organize_and_version_prompts.md) · Next: [Proprietary Prompts and Reverse Prompt Engineering](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Once an application is exposed to users, some will try to misuse it: to extract hidden prompts, bypass restrictions, make it say or do harmful things, or steal data. **Defensive prompt engineering** is the set of practices that anticipate and reduce such attacks.

These notes stay at the conceptual level: the kinds of attacks, what they put at risk, and how to defend. They intentionally do not provide ready-to-use attack text.

## Why it matters

Language models take instructions from text, and cannot reliably separate trusted instructions from untrusted content. That one fact underlies most of the risks. As models gain tools and access to data, the consequences grow from embarrassing outputs to data leaks and harmful actions.

## What this section covers

| Topic | Question |
|-------|----------|
| [Proprietary Prompts and Reverse Prompt Engineering](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md) | Can your prompt be kept secret, and can others reconstruct it? |
| [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md) | How do attackers bypass instructions or hijack the model? |
| [Information Extraction](ch05_3_3_information_extraction.md) | What sensitive information can leak from the model and its context? |
| [Defenses Against Prompt Attacks](ch05_3_4_defenses_against_prompt_attacks.md) | What layered defenses work? |

## Mindset

- **Assume the prompt can leak** and the model can be manipulated; do not rely on it as a security boundary.
- **Limit what the model can access and do**; the damage of an attack is bounded by its privileges.
- **Defend in layers**, and **test with red-team exercises**.
- **Balance** safety against usefulness: over-blocking frustrates legitimate users.

## Self-check questions

1. Why can't a model reliably tell instructions from data?
2. Why does giving a model more tools raise the stakes of an attack?

## Hands-on tie-in with this roadmap

- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): indirect injection, tool abuse, data exfiltration, and a red-team test set.
- [Day 108: Guardrails](../../days/day106_day112/day108.md): input and output validation and allow-lists.

Next: [Proprietary Prompts and Reverse Prompt Engineering](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md)
