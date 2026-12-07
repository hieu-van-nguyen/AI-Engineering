# 5.3.2 Jailbreaking and Prompt Injection

[Book index](../../ai_engineering_book.md) · [Defensive prompt engineering](ch05_3_defensive_prompt_engineering.md) · Previous: [Proprietary Prompts and Reverse Prompt Engineering](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md) · Next: [Information Extraction](ch05_3_3_information_extraction.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the two best-known classes of prompt attacks, what they target, and why they succeed. This note describes categories and impact only, without attack text.

## Definitions

| Term | What the attacker wants | Who is the attacker |
|------|-------------------------|---------------------|
| **Jailbreaking** | To make the model ignore its safety training or the developer's rules and produce restricted content | Usually a direct user of the model |
| **Prompt injection** | To insert instructions into the model's input so it follows them instead of (or in addition to) the developer's | A user, or the author of any content the model reads |

They overlap, and the terms are sometimes used loosely. The key distinction is the goal: jailbreaking targets **the model's restrictions**, while injection targets **the application's control flow**.

## Why these attacks work

- The model sees **one stream of text**; it has no hard separation between trusted instructions and untrusted data.
- It is trained to be **helpful and to follow instructions**, which attackers exploit.
- Safety training is a **learned tendency**, not a rule enforced by the system, so unusual phrasing or contexts can bypass it.
- Behavior is **probabilistic**: an attack that fails once may succeed on another try.

## Categories of jailbreak techniques (conceptual)

- **Role-play and persona framing:** casting the model as a character not bound by rules.
- **Hypothetical or fictional framing:** requesting restricted content as part of a story or thought experiment.
- **Obfuscation:** disguising the request through encoding, other languages, unusual formatting, or typos.
- **Multi-turn escalation:** moving gradually from acceptable to unacceptable requests across a conversation.
- **Many-example conditioning:** filling a long context with examples of the unwanted behavior.
- **Instruction conflict and override attempts:** claiming authority or asking the model to disregard earlier instructions.
- **Automated search:** algorithms that discover phrasing that reliably bypasses defenses.

New variants appear constantly, and patching one does not remove the underlying weakness.

## Direct vs indirect prompt injection

- **Direct injection:** the user's own message contains instructions that conflict with the developer's.
- **Indirect injection:** the instructions are hidden in **content the application fetches or processes**, such as a web page, email, document, code comment, image text, or tool output. The user may never see it. This is the more dangerous form for assistants that read external content or use tools.

## What is at risk

| Impact | Example scenario (generic) |
|--------|----------------------------|
| **Policy bypass** | Harmful or disallowed output from a public assistant |
| **Data exfiltration** | An assistant with access to private data is tricked into including it in a link, message, or request to an outside address |
| **Unauthorized actions** | An agent with tools sends messages, changes records, or runs commands the user never intended |
| **Misinformation and manipulation** | Hidden text biases a summary or recommendation |
| **Resource abuse** | Causing expensive loops or large outputs |
| **Reputation and legal harm** | Offensive outputs attributed to your brand |

The risk grows with the model's **privileges**: access to private data, ability to call tools, and ability to send data outward. A useful way to think about it is whether one system combines **access to private data, exposure to untrusted content, and a way to send data out**; having all three together is especially dangerous.

## Measuring exposure

- Build a **red-team test set** of attack categories relevant to your application (and refresh it).
- Measure the **attack success rate** and, equally, the **false refusal rate** on legitimate requests.
- Test **indirect** paths: documents, web pages, emails, and tool outputs your system ingests.
- Repeat tests, since success is probabilistic.
- Use public guidance such as the OWASP list of top risks for LLM applications as a checklist.

## Takeaways

- Jailbreaking targets the model's restrictions; prompt injection targets the application's instructions.
- Indirect injection through fetched content is especially risky for tool-using systems.
- Impact scales with privileges, so limit access and test systematically.

## Self-check questions

1. Explain the difference between jailbreaking and prompt injection.
2. Why is indirect injection a bigger concern for agents?
3. What three capabilities combined make an injection especially dangerous?

## Hands-on tie-in with this roadmap

- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): indirect injection, tool abuse, data exfiltration, and the OWASP list.
- [Day 87: Security & access](../../days/day85_day91/day87.md): injection through documents and PII handling in RAG.
- [Day 19: Prompt management](../../days/day15_day21/day19.md): prompt injection basics.

Next: [Information Extraction](ch05_3_3_information_extraction.md)
