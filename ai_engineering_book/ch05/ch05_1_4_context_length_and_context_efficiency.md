# 5.1.4 Context Length and Context Efficiency

[Book index](../../ai_engineering_book.md) · [Introduction to prompting](ch05_1_introduction_to_prompting.md) · Previous: [System Prompt and User Prompt](ch05_1_3_system_prompt_and_user_prompt.md) · Next: [Prompt Engineering Best Practices](ch05_2_prompt_engineering_best_practices.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the limits of the context window, how models use long inputs, and how to spend context wisely.

## Context length

The **context window** is the maximum number of tokens a model can take in a single request, including the prompt, conversation history, retrieved documents, and often the generated output. Limits differ by model and change over time, so check current documentation for yours rather than assuming a figure.

Things to remember:

- It is measured in **tokens**, not words or characters; token counts depend on the tokenizer and language (see [Day 10: Tokenization](../../days/day8_day14/day10.md)).
- **Longer context costs more** and can add latency, since the model processes every token (see [Model Architecture](../ch02/ch02_2_1_model_architecture.md)).
- A bigger window does not mean the model uses all of it equally well.

## Context efficiency: how well the model uses what you give it

Research and practice show that models do not use all positions in a long prompt equally:

- Information near the **beginning and end** is often used more reliably than information buried in the **middle**.
- Retrieval of a single fact from a long document is easier than **reasoning across many scattered facts**.
- Accuracy can **drop as context grows**, especially with distracting or irrelevant material.
- Simple "find the fact" tests can overstate real long-context ability, so test on tasks like yours.

So the useful question is not "how much fits?" but "how much does the model use *well*?"

## Spend context wisely

| Technique | Idea |
|-----------|------|
| **Include only what is relevant** | Retrieve the few best passages instead of whole documents |
| **Put key material at the start and end** | Place critical instructions and facts where the model attends most |
| **Trim and compress** | Remove boilerplate; summarize long histories |
| **Structure the content** | Labeled sections help the model find things |
| **Avoid duplication** | Do not repeat the same text in several places |
| **Reuse stable prefixes** | Where the provider supports prefix caching, keep the stable part first and identical |
| **Split the task** | Use several smaller prompts instead of one overloaded prompt (see [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md)) |
| **Budget tokens explicitly** | Reserve space for output and for history |

## Managing conversation history

Because the model has no memory, history is resent each turn and grows. Options:

- Keep the last N turns, and drop older ones.
- **Summarize** older turns into a short running summary.
- Store facts in an external memory and retrieve what matters.

Choose based on how much past detail the task truly needs.

## Measure it

- Test your task at **different context lengths and positions** of the key information.
- Compare "everything in context" against "retrieved subset" on quality and cost.
- Track input tokens per request and cost (see [Cost and Latency](../ch04/ch04_1_4_cost_and_latency.md)).

## Takeaways

- The context window is a token budget shared by prompt, history, documents, and output.
- Models use long context unevenly; relevance and placement matter.
- Trim, structure, and place carefully, and measure rather than assume.

## Self-check questions

1. What counts against the context window?
2. Why might a fact in the middle of a long prompt be used less reliably?
3. Name three ways to reduce the tokens a conversation consumes.

## Hands-on tie-in with this roadmap

- [Day 10: Tokenization](../../days/day8_day14/day10.md): token counts across content types and the cost impact.
- [Day 95: Context management](../../days/day92_day98/day95.md): budgeting, truncation, summarization, and prompt caching.

Next: [Prompt Engineering Best Practices](ch05_2_prompt_engineering_best_practices.md)
