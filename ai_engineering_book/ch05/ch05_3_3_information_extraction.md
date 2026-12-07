# 5.3.3 Information Extraction

[Book index](../../ai_engineering_book.md) · [Defensive prompt engineering](ch05_3_defensive_prompt_engineering.md) · Previous: [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md) · Next: [Defenses Against Prompt Attacks](ch05_3_4_defenses_against_prompt_attacks.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how an attacker (or an accident) can pull sensitive information out of a model or its context, and how to limit it. Here "information extraction" means **unwanted disclosure**, not the useful task of extracting fields from documents.

## What can leak

| Source | What may be exposed |
|--------|---------------------|
| **The system prompt and tool descriptions** | Business rules, internal names, structure of the application (see [Proprietary Prompts](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md)) |
| **The current context** | Retrieved documents, other users' messages, account data, earlier turns |
| **Connected systems** | Records reachable through tools, search indexes, or databases |
| **Training data** | Text the model memorized: personal information, copyrighted material, secrets that were in the data |
| **Conversation logs and memory** | Stored facts about users carried across sessions |
| **Model details** | Hints about architecture or behavior through probing |

## Why it happens

- Models can **reproduce text** from their context or, sometimes, from training data, especially text that was repeated often or is distinctive.
- The model **cannot enforce access rules** by itself. If something is in context, it can be revealed.
- **Retrieval systems** without proper permission checks can place content in the prompt that the user should never see.
- **Indirect injection** can instruct the model to send data out (see [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md)).
- Shared **memory or caches** across users can mix data.

## Memorization of training data

Larger models and repeated or unique data increase memorization. The risk is that sensitive items in training or finetuning data (names, contact details, credentials, proprietary text) can be regurgitated. Mitigation starts before training: remove sensitive data, deduplicate, and avoid finetuning on data you cannot afford to expose. Finetuned models can reveal examples from the finetuning set more readily than you expect, so test for it.

## Consequences

- Privacy violations and regulatory exposure.
- Exposure of trade secrets or credentials.
- Copyright claims.
- Loss of user trust.
- Stepping stone to further attacks.

## Mitigations

1. **Data minimization.** Put in the prompt only what the model needs. What is not in the context cannot be leaked from it.
2. **Access control before retrieval.** Filter documents by the current user's permissions *before* they reach the model.
3. **Isolation.** Keep each user's context, memory, and caches separate.
4. **No secrets in prompts or context.** Keep credentials in secure services used by code, not by the model.
5. **Redaction and tokenization.** Replace sensitive values (identifiers, card numbers, personal details) with placeholders before sending, and restore them only where appropriate.
6. **Output scanning.** Detect personal data, credentials, or large overlaps with protected text in responses, and block or redact them.
7. **Least-privilege tools.** Restrict what data a tool can read and what destinations it can send to.
8. **Egress controls.** Limit outbound links, requests, and rendering of external content so injected instructions cannot send data away.
9. **Training-data hygiene.** Clean, deduplicate, and review finetuning datasets; test the resulting model for regurgitation.
10. **Logging and monitoring.** Watch for suspicious extraction patterns and unusually long or repeated outputs, with privacy-safe logging.
11. **Policy and retention.** Understand what your model provider stores and uses, and configure data handling accordingly.

## Testing

- Red-team for **system prompt disclosure**, **cross-user leakage**, and **training-data regurgitation**.
- Seed test records with **canary values** (fake but recognizable identifiers) and check whether they ever appear where they should not.
- Test retrieval with users of different permission levels.

## Takeaways

- Anything in the context can be disclosed; anything the model memorized can sometimes be reproduced.
- Reduce exposure through minimal context, access control before retrieval, isolation, redaction, and output scanning.
- Test with canaries and multi-user scenarios.

## Self-check questions

1. Why should permission filtering occur before documents reach the model?
2. Name three sources of possible leakage.
3. How can canary values help you detect a leak?

## Hands-on tie-in with this roadmap

- [Day 87: Security & access](../../days/day85_day91/day87.md): document-level permissions, PII handling, and access-control tests for retrieval.
- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): data exfiltration scenarios.

Next: [Defenses Against Prompt Attacks](ch05_3_4_defenses_against_prompt_attacks.md)
