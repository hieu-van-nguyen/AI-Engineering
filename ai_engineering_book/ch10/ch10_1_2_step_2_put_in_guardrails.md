# 10.1.2 Step 2. Put in Guardrails

[Book index](../../ai_engineering_book.md) · [AI engineering architecture](ch10_1_ai_engineering_architecture.md) · Previous: [Step 1. Enhance Context](ch10_1_1_step_1_enhance_context.md) · Next: [Step 3. Add Model Router and Gateway](ch10_1_3_step_3_add_model_router_and_gateway.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Add checks around the model so that unsafe, private, or malformed content is stopped before it causes harm.

Security notes here are conceptual; there are no attack strings.

## The idea

A model can be tricked, can make mistakes, and can leak what it was given. **Guardrails** are protective checks placed **before** the model (on inputs and on what gets sent out) and **after** it (on outputs and on actions). They reduce risk and enforce policy, but they are one layer in defense in depth, not a complete solution ([Defensive Prompt Engineering](../ch05/ch05_3_defensive_prompt_engineering.md)).

```
input -> [input guardrails] -> model -> [output guardrails] -> user
              |                              |
        block / sanitize / escalate    block / repair / regenerate / escalate
```

## Input guardrails

| Risk | Typical checks |
|------|----------------|
| **Sensitive data going to external services** | Detect and mask personal data, credentials, and confidential identifiers before calling any outside model; use approved gateways only |
| **Prompt injection and jailbreak attempts** | Classifiers and pattern checks, isolating untrusted text from instructions, restricting what tools can do ([Jailbreaking and Prompt Injection](../ch05/ch05_3_2_jailbreaking_and_prompt_injection.md)) |
| **Off-topic or out-of-scope requests** | Topic classifiers; polite refusal or redirection |
| **Abuse and policy violations** | Moderation checks; rate limits per user |
| **Oversized or malformed input** | Length limits, format validation |

A common design principle: **mask sensitive data, call the model, then unmask**, so the external model sees placeholders instead of the real values. Keep the mapping inside your environment.

## Output guardrails

| Risk | Typical checks |
|------|----------------|
| **Malformed output** | Validate against a schema; repair or retry ([Structured Outputs](../ch02/ch02_4_4_structured_outputs.md)) |
| **Hallucination or unsupported claims** | Check answers against retrieved sources; require citations; abstain when evidence is thin ([Day 84: Hallucination control](../../days/day78_day84/day84.md)) |
| **Toxic, biased, or unsafe content** | Moderation classifiers; policy checks |
| **Leaking private or system information** | Scan outputs for personal data, secrets, and instructions that should stay hidden ([Information Extraction](../ch05/ch05_3_3_information_extraction.md)) |
| **Brand, legal, or compliance issues** | Rules and classifiers for forbidden claims, required disclaimers |
| **Dangerous tool calls or actions** | Allow-lists, argument validation, approval gates ([Step 5. Add Agent Patterns](ch10_1_5_step_5_add_agent_patterns.md)) |

## Ways to implement checks

| Method | Strength | Weakness |
|--------|----------|----------|
| **Rules and patterns** | Fast, predictable, cheap | Brittle; misses paraphrases |
| **Small classifiers** | Fast and tunable | Need labeled data and maintenance |
| **LLM-based judges** | Flexible, understand nuance | Slower, costlier, can be fooled, add their own errors ([Limitations of AI as a Judge](../ch03/ch03_4_3_limitations_of_ai_as_a_judge.md)) |
| **Schema and type validation** | Exact | Only for structured output |
| **Human review** | Most reliable for high stakes | Slow and costly; reserve for risky cases |

Layer them: cheap rules first, classifiers next, LLM judges for what remains.

## What to do when a check fails

| Action | When |
|--------|------|
| **Block with a clear, safe message** | Clear violations |
| **Sanitize or redact and continue** | Sensitive data in otherwise fine input |
| **Regenerate or repair** | Format or minor quality problems |
| **Fall back to a safer default** | Uncertain cases (for example, "I could not verify that") |
| **Escalate to a human** | High-stakes or ambiguous cases |
| **Log the event** (without storing raw sensitive content) | Always, to improve the checks |

## Trade-offs

- **False positives** block good users; **false negatives** let harm through. Tune the balance to the risk of your use case.
- **Latency:** each check adds time. Run independent checks **in parallel**, and run cheap ones first.
- **Streaming conflict:** checking output before showing it delays streaming; options include checking in chunks, checking only risky categories, or retracting content after the fact.
- **Cost:** model-based checks cost tokens.
- **Coverage drift:** attackers and user behavior change, so guardrails need ongoing evaluation.

### Worked example: a filter's numbers

Test an input filter on 1,000 messages where 100 are truly bad and 900 are fine. It flags 90 of the bad ones (10 missed) and wrongly flags 40 good ones (illustrative figures).

- **Recall** = 90 / 100 = **0.90**.
- **Precision** = 90 / (90 + 40) = **0.69**.
- **False-positive rate** = 40 / 900 = **4.4%**.

A 4.4% false-positive rate means about 1 in 23 legitimate messages is blocked, which may be unacceptable for a customer-facing product even though recall looks good. Report all three numbers, on data that looks like real traffic.

## Beyond content: operational guardrails

- **Rate limits and quotas** per user and per key.
- **Cost and step budgets** for agents.
- **Timeouts and circuit breakers** so a stuck dependency does not hang everything.
- **Least privilege** for tools and credentials.
- **Data retention limits** for logs and caches.

## Evaluate and maintain guardrails

Treat guardrails as components with their own tests ([Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md)): build a labeled set of allowed and disallowed cases, measure precision and recall, re-run it when models or prompts change, and refresh it with new failure examples from monitoring and feedback ([Day 110: Prompt injection & safety](../../days/day106_day112/day110.md)).

## Takeaways

- Guardrails wrap the model with input checks (sensitive data, injection, scope) and output checks (format, grounding, safety, leaks, actions).
- Layer cheap rules, classifiers, and judge models, and choose failure actions deliberately.
- Measure precision, recall, and false-positive rate; run checks in parallel to limit latency.
- Guardrails reduce risk but never replace least privilege and defense in depth.

## Self-check questions

1. Where would you place a personal-data masking step, and why?
2. Compute precision for a filter that flags 50 items, 40 of them truly bad.
3. How do output guardrails conflict with streaming, and how can you reduce the conflict?

## Hands-on tie-in with this roadmap

- [Day 108: Guardrails](../../days/day106_day112/day108.md): input and output validation, allow-lists, budgets, and schema checks.
- [Day 136: Prompt injection defenses](../../days/day134_day140/day136.md): isolation, output filtering, and least privilege.
- [Day 137: Data protection](../../days/day134_day140/day137.md): PII detection and redaction.
- [Day 138: Content safety](../../days/day134_day140/day138.md): moderation and policy classifiers.

Next: [Step 3. Add Model Router and Gateway](ch10_1_3_step_3_add_model_router_and_gateway.md)
