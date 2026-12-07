# 5.2.2 Provide Sufficient Context

[Book index](../../ai_engineering_book.md) · [Best practices](ch05_2_prompt_engineering_best_practices.md) · Previous: [Write Clear and Explicit Instructions](ch05_2_1_write_clear_and_explicit_instructions.md) · Next: [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Give the model the information it needs to answer well, and reduce guessing and hallucination.

## The principle

A model only knows two things: what it learned in training and what is in the prompt. Training knowledge may be missing, outdated, or too general. **Context in the prompt is the most reliable way to supply the facts for this request.** Without it, the model tends to fill gaps with plausible-sounding guesses (see [The Probabilistic Nature of AI](../ch02/ch02_4_5_the_probabilistic_nature_of_ai.md)).

## What kinds of context help

| Context | Example |
|---------|---------|
| **Reference documents** | Policy text, product docs, contract clauses, retrieved passages |
| **User or account data** | Plan type, history, preferences (with privacy care) |
| **Conversation history** | Prior turns relevant to the current request |
| **Definitions and domain rules** | Business terms, compliance rules, style guides |
| **Examples** | Samples of good outputs in your domain (see [In-Context Learning](ch05_1_2_in_context_learning_zero_shot_and_few_shot.md)) |
| **Task background** | Goals, audience, constraints, what has been tried |
| **Tool results** | Output of searches, calculations, database queries |

## How to supply it

- **Retrieve** only the most relevant pieces on demand (RAG) rather than pasting everything.
- **Ground the answer**: tell the model to answer **only from the provided context** and to cite which part supports each claim.
- **Allow abstention**: say "If the context does not contain the answer, say you don't know." This reduces invented answers.
- **Delimit** the context clearly and label sources, so the model can reference them.
- **Keep it current**: stale context creates confident wrong answers.
- **Order it sensibly**: key passages near the start or end, and the question after long documents (see [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md)).

## Example

```text
Answer the customer's question using only the policy excerpts below.
Cite the excerpt number for each claim. If the excerpts do not answer the question,
reply: "I can't find that in the policy."

<policy>
[1] Refunds are available within 30 days of delivery for unused items.
[2] Gift cards are non-refundable.
</policy>

<question>Can I return a gift card I bought last week?</question>
```

## Balance: enough, not too much

- **Too little:** guessing, hallucination, generic answers.
- **Too much:** higher cost and latency, distraction, buried key facts, and more exposure of sensitive data.

Include what the task needs, and no more. Measure the effect of adding or removing context on your evaluation set.

## Privacy and security of context

- Send **only the data the model needs**; remove personal or confidential details that are not required.
- Enforce **access control** before retrieval so users cannot see content they are not allowed to see.
- Treat retrieved or user-provided text as **untrusted input**, since it can contain instructions meant to hijack the model (see [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md)).

## Takeaways

- Supply the facts the task depends on; do not rely on the model's memory for them.
- Ground answers in provided sources, require citations, and permit "I don't know".
- Balance sufficiency against cost, distraction, and privacy.

## Self-check questions

1. Why does adding context reduce hallucination?
2. What should the prompt say when the context lacks the answer?
3. Give two risks of putting too much context in a prompt.

## Hands-on tie-in with this roadmap

- [Day 95: Context management](../../days/day92_day98/day95.md): budgeting and summarizing context.
- [Day 87: Security & access](../../days/day85_day91/day87.md): document-level permissions and handling of sensitive data in retrieval.

Next: [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md)
