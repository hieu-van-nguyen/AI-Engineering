# 5.2.3 Break Complex Tasks into Simpler Subtasks

[Book index](../../ai_engineering_book.md) · [Best practices](ch05_2_prompt_engineering_best_practices.md) · Previous: [Provide Sufficient Context](ch05_2_2_provide_sufficient_context.md) · Next: [Give the Model Time to Think](ch05_2_4_give_the_model_time_to_think.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Split large tasks into smaller, focused steps (prompt chaining) so each step is easier, cheaper to debug, and more reliable.

## The principle

One long prompt that asks for many things at once is hard to write, hard for the model to follow, and hard to debug. Models do better on **focused** tasks. Decomposition trades one complicated call for several simple ones.

## Example: customer support assistant

Instead of one prompt that "handles the whole conversation", chain steps:

```
1. Classify the request intent (billing / shipping / technical / other)
2. Route to a specialized prompt for that intent
3. Retrieve relevant policy or product documents
4. Draft the reply using the specialized prompt and retrieved context
5. Check the draft against rules (policy, tone, forbidden content)
6. Return the reply (or escalate to a human)
```

Each step has its own prompt, its own tests, and potentially its own (cheaper or stronger) model.

## Benefits

- **Easier prompts:** short, focused, and simpler to get right.
- **Easier debugging:** you can see which step failed (see [Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md)).
- **Targeted evaluation and improvement** per step.
- **Cost and latency control:** use small models for simple steps such as classification, and stronger models for hard steps.
- **Intermediate checks:** validate output between steps and stop early on problems.
- **Parallelism:** independent steps can run at the same time.
- **Reuse:** steps (like a safety check) can be shared across workflows.

## Costs and risks

- **More calls**, so more total latency and more things to fail or retry.
- **Error propagation:** a mistake early in the chain flows into later steps. Add validation between steps.
- **Context loss:** later steps only know what you pass along; design the hand-offs.
- **Added complexity:** orchestration code, monitoring, and more prompts to maintain.

Decompose when quality, debugging, or cost justify it; do not split a task that one clear prompt handles reliably.

## Common patterns

| Pattern | Idea |
|---------|------|
| **Prompt chaining** | Output of one step feeds the next |
| **Routing** | A classifier chooses which prompt or model handles the input |
| **Parallelization** | Run independent subtasks at once and combine results |
| **Orchestrator and workers** | A planner assigns subtasks to other prompts or agents |
| **Draft and critique** | One call writes, another reviews and improves |

## How to decide where to split

1. Write the task in words. Look for natural stages: understand, gather, decide, produce, check.
2. Split where the **type of work changes** (classification versus generation, extraction versus writing).
3. Split where you need **different tools, data, or models**.
4. Split where **verification** is possible between steps.
5. Test the chain against a single prompt on your evaluation set to confirm it helps.

## Takeaways

- Decomposing a task into focused steps improves reliability, debuggability, and cost control.
- Watch for error propagation, hand-off design, and added latency.
- Verify with measurements that the chain beats a single prompt.

## Self-check questions

1. Give two benefits and two costs of splitting a task into a chain.
2. Why is routing useful for cost control?
3. How would you validate intermediate outputs in a chain?

## Hands-on tie-in with this roadmap

- [Day 94: Workflow patterns](../../days/day92_day98/day94.md): small examples of chaining, routing, parallelization, orchestrator-workers, and evaluator-optimizer.

Next: [Give the Model Time to Think](ch05_2_4_give_the_model_time_to_think.md)
