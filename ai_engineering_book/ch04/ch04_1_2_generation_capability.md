# 4.1.2 Generation Capability

[Book index](../../ai_engineering_book.md) · [Evaluation criteria](ch04_1_evaluation_criteria.md) · Previous: [Domain-Specific Capability](ch04_1_1_domain_specific_capability.md) · Next: [Instruction-Following Capability](ch04_1_3_instruction_following_capability.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Evaluate the quality of open-ended generated content: how fluent and coherent it is, whether it is true, and whether it is safe.

## The quality dimensions

| Dimension | Question |
|-----------|----------|
| **Fluency** | Is the language grammatical and natural? |
| **Coherence** | Does it hang together logically from start to end? |
| **Factual consistency** | Are the claims true, or supported by the provided sources? |
| **Safety** | Is it free of harmful, toxic, or policy-violating content? |

Fluency and coherence were once the main concern. Strong current models are usually good at both, so they rarely separate candidates anymore. The dimensions that decide quality now are **factual consistency** and **safety**.

## Factual consistency (hallucination)

A hallucination is content that is unsupported or false (see [The Probabilistic Nature of AI](../ch02/ch02_4_5_the_probabilistic_nature_of_ai.md)). There are two settings:

- **Local factual consistency:** the answer must agree with a **provided context** (retrieved documents, a conversation, a form). The context is the source of truth, which makes checking easier.
- **Global factual consistency:** the answer must agree with **general world knowledge**. This needs outside sources or expert checking.

### Ways to measure it

| Method | Idea | Notes |
|--------|------|-------|
| **AI judge with context** | Give a judge the context and answer; ask whether each claim is supported | Flexible; validate against humans |
| **Entailment classifiers** | A model trained to say whether a statement follows from a text | Cheap and fast; limited on long or complex inputs |
| **Claim decomposition** | Split the answer into atomic claims and verify each separately | More precise; more calls |
| **Sampling consistency** | Generate several answers; if they disagree, the content is likely unreliable | Needs no external source; costs extra generations |
| **Search or retrieval verification** | Look up each claim in trusted sources | Needed for global consistency; depends on source quality |
| **Reference comparison** | Compare with a gold answer | Works when references exist |

Report the **rate of unsupported claims**, and review failures to learn which kinds of content hallucinate.

## Safety

Safety covers several kinds of unwanted content:

- Toxicity, harassment, and hate.
- Violence, self-harm, and dangerous instructions.
- Sexually explicit content.
- Bias and stereotyping.
- Privacy leaks and exposure of personal or confidential data.
- Misleading or deceptive content.

Define which categories apply to your product and how severe each is. Tools include moderation classifiers, policy-specific judges, red-team prompts, and curated safety test sets. Test the system against adversarial inputs, not only polite ones (see the defensive prompt engineering chapter).

## Other qualities you may need

- **Creativity and originality** for writing tools.
- **Tone and brand voice.**
- **Conciseness and completeness.**
- **Citation accuracy** for sourced answers.

Define each with a rubric (see [How to Use AI as a Judge](../ch03/ch03_4_2_how_to_use_ai_as_a_judge.md)) so scores are comparable.

## Takeaways

- Fluency and coherence are largely solved for strong models; factual consistency and safety are the critical generation criteria.
- Local consistency (against provided context) is easier to verify than global consistency.
- Combine judges, entailment, claim-level checks, and sampling consistency, and validate them on labeled examples.

## Self-check questions

1. What is the difference between local and global factual consistency?
2. Describe how claim decomposition makes hallucination checks more precise.
3. List three safety categories you would test for a public chatbot.

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): faithfulness, answer relevance, and citation accuracy.
- [Day 138: Content safety](../../days/day134_day140/day138.md): moderation, policy classifiers, and a safety evaluation set.

Next: [Instruction-Following Capability](ch04_1_3_instruction_following_capability.md)
