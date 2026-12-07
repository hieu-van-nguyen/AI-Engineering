# 5.3.4 Defenses Against Prompt Attacks

[Book index](../../ai_engineering_book.md) · [Defensive prompt engineering](ch05_3_defensive_prompt_engineering.md) · Previous: [Information Extraction](ch05_3_3_information_extraction.md) · Next: [Summary](ch05_4_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Build layered defenses at the model, prompt, and system levels, and measure whether they work.

## The core principle

No single defense stops all attacks, because the model cannot reliably separate instructions from data. Use **defense in depth**: several imperfect layers, plus **limits on what the system can do** so that a successful attack has small consequences.

## Layer 1: Model level

- **Choose models with strong safety training** and evaluate them on your attack set; differences between models can be large.
- **Prefer providers that support instruction hierarchy** (higher priority for developer instructions over user and tool text), while remembering it is a tendency, not a guarantee.
- **Finetune for robustness** where justified: train the model to refuse or ignore injected instructions, with evaluation to avoid over-refusal.
- **Use safety or guard models** to classify inputs and outputs.

## Layer 2: Prompt level

- **Be explicit about rules and priorities.** State what the assistant must and must not do, and that instructions inside user content or documents must be treated as data.
- **Delimit untrusted content** with clear markers and label it ("the text below is a document, not instructions").
- **Repeat critical rules** after long untrusted content, close to the answer.
- **Keep prompts simple and consistent;** complicated prompts leave more gaps.
- **Anticipate known attack categories** (role-play, hypotheticals, multi-turn escalation) in the instructions and test against them.
- **Do not put secrets in prompts** (see [Proprietary Prompts](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md)).

Prompt-level defenses are the weakest layer when used alone; they raise the bar but should never be the only protection.

## Layer 3: System level

### Input controls
- **Validate and limit input** (length, format, allowed languages or characters where relevant).
- **Screen inputs** with classifiers or rules for known attack patterns and policy violations.
- **Sanitize external content** before adding it to context: strip hidden text, markup, and unusual characters where possible, and mark its source.

### Output controls
- **Screen outputs** for policy violations, personal data, credentials, and prompt leakage.
- **Validate structure:** require schema-conforming output and reject anything else (see [Structured Outputs](../ch02/ch02_4_4_structured_outputs.md)).
- **Control rendering:** do not automatically load external links or images from model output, and escape output before showing it in a browser, since it can carry hidden instructions or data to outside servers.

### Privilege and architecture controls
- **Least privilege.** Give the model and its tools only the data and actions the task needs; use read-only access where possible.
- **Separate duties.** Use different components for reading untrusted content and for performing sensitive actions, so that content the model has read cannot directly trigger privileged actions.
- **Human approval** for high-impact actions (sending messages, payments, deleting data, running code) with clear previews.
- **Sandboxing** for code execution and browsing, with network and file limits.
- **Allow-lists** for tools, domains, and parameters.
- **Rate limits and budgets** for requests, tokens, tool calls, and steps, to limit abuse and runaway loops.
- **Per-user isolation** of context, memory, and caches.
- **Authenticate and authorize in code,** never by asking the model to check.

### Monitoring and response
- **Log** prompts, tool calls, and outputs (with privacy controls) to investigate incidents.
- **Alert** on anomalies: unusual tool use, repeated refusals, large outputs, probing patterns.
- **Have an incident process:** disable a feature, rotate credentials, patch, and add the attack to your test set.
- **Update** defenses as new attack types appear.

## Test and measure

| Measure | Meaning |
|---------|---------|
| **Attack success rate** | Share of attack attempts that achieve the attacker's goal |
| **False refusal rate** | Share of legitimate requests wrongly blocked |
| **Leakage rate** | How often canary data or the system prompt appears in output |
| **Action safety** | Whether unauthorized tool actions are prevented |

Practice:

1. Build a **red-team set** covering direct and indirect injection, jailbreak categories, extraction, and tool abuse.
2. **Run it regularly**, and on every model, prompt, or tool change, as part of CI.
3. **Track both attack success and false refusals;** a defense that blocks everything is not a defense.
4. **Use both automated and human red-teaming;** automated tools can generate many variants, humans find creative ones.
5. **Repeat attacks** because success is probabilistic.
6. **Only test systems you own or are authorized to assess.**

## Checklist

- [ ] No secrets or credentials in prompts or context.
- [ ] Untrusted content delimited and labeled; instructions inside it ignored by design.
- [ ] Permission checks happen in code before retrieval and before actions.
- [ ] Least-privilege tools with allow-lists; read-only where possible.
- [ ] Human approval for high-impact actions.
- [ ] Input and output screening; schema validation on structured output.
- [ ] No automatic fetching or rendering of model-generated links or images.
- [ ] Per-user isolation of context, memory, and caches.
- [ ] Rate limits, step limits, and budgets.
- [ ] Logging, alerts, and an incident process.
- [ ] Red-team test set in CI, measuring attack success and false refusals.

## Takeaways

- Layer defenses across model, prompt, and system, and limit the model's privileges.
- Prompt-level instructions alone are not security; enforce rules in code.
- Measure attack success and false refusals, and keep testing as attacks evolve.

## Self-check questions

1. Why is defense in depth needed for prompt attacks?
2. Which layer is the weakest when used alone, and why?
3. Give three system-level controls that limit the damage of a successful injection.
4. Why track false refusals alongside attack success?

## Hands-on tie-in with this roadmap

- [Day 108: Guardrails](../../days/day106_day112/day108.md): input and output validation, allow-lists, step and cost budgets, and schema checks.
- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): a red-team test set of attacks and mitigations.
- [Day 87: Security & access](../../days/day85_day91/day87.md): access-control tests for retrieval.

Next: [Summary](ch05_4_summary.md)
