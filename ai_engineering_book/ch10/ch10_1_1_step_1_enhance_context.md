# 10.1.1 Step 1. Enhance Context

[Book index](../../ai_engineering_book.md) · [AI engineering architecture](ch10_1_ai_engineering_architecture.md) · Previous: [AI Engineering Architecture](ch10_1_ai_engineering_architecture.md) · Next: [Step 2. Put in Guardrails](ch10_1_2_step_2_put_in_guardrails.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Give the model the information and abilities it needs to answer well, by building the right context for each request.

## The idea

A model only knows its training data and whatever is in the prompt. Many failures are **information failures**: the model lacks private, recent, or task-specific facts ([Finetuning and RAG](../ch07/ch07_2_3_finetuning_and_rag.md)). The first architectural step is therefore to **construct better context**: retrieve relevant knowledge, call tools for live data, and carry memory forward.

```
query -> [retrieve documents] [call tools] [load memory] [add instructions/examples]
      -> assemble prompt within the context budget -> model
```

## Sources of context

| Source | What it adds | Where it is covered |
|--------|--------------|---------------------|
| **Retrieval (RAG)** | Relevant passages from documents, databases, or the web | [RAG](../ch06/ch06_1_rag.md) |
| **Tools** | Live facts and actions: search, calculators, APIs, code execution | [Tools](../ch06/ch06_2_2_tools.md) |
| **Memory** | Earlier turns and long-term user facts | [Memory](../ch06/ch06_3_memory.md) |
| **Instructions and examples** | Task rules, format, tone, few-shot demonstrations | [Prompt Engineering](../ch05/ch05_2_prompt_engineering_best_practices.md) |
| **User and session data** | Profile, permissions, locale, current page or document | Application state |
| **Structured data** | Rows from SQL, tables, or knowledge graphs, often via generated queries | [RAG Beyond Texts](../ch06/ch06_1_4_rag_beyond_texts.md) |

## Assembling the prompt

Context is limited and costs tokens, so assembly is an engineering step of its own:

1. **Budget tokens** across the system prompt, retrieved passages, history, and room for the answer.
2. **Rank and trim**: include the most relevant items first; drop or summarize the rest.
3. **Order deliberately**: models use the beginning and end of a long context more reliably than the middle ([Provide Sufficient Context](../ch05/ch05_2_2_provide_sufficient_context.md)); put stable content first to benefit prefix reuse ([Inference Service Optimization](../ch09/ch09_2_2_inference_service_optimization.md)).
4. **Label sources** so the model can cite them and so you can debug.
5. **Respect permissions**: filter retrieval by what the current user may see, before anything reaches the prompt.
6. **Defend against injected text**: retrieved content is data, not instructions ([Defenses Against Prompt Attacks](../ch05/ch05_3_4_defenses_against_prompt_attacks.md)).

## Query-side improvements

- **Query rewriting** to resolve follow-ups ("what about the second one?") into standalone queries.
- **Routing to the right source** (documents, database, web) based on the query.
- **Decomposition** of complex questions into sub-queries ([Retrieval Optimization](../ch06/ch06_1_3_retrieval_optimization.md)).

## Costs and risks

| Cost or risk | Mitigation |
|--------------|------------|
| More tokens, higher cost and latency | Retrieve less but better; compress; cache stable prefixes |
| Irrelevant context confuses the model | Rerank, thresholds, and tests on retrieval quality |
| Stale or wrong sources | Freshness checks, document ownership, versioned indexes |
| Data exposure | Access control at retrieval; redaction; policy on what may enter prompts |
| Injection through retrieved text | Isolation, output checks, least privilege |
| Harder debugging | Log the exact context used for each request ([Logs and Traces](ch10_2_2_logs_and_traces.md)) |

## How to know it is working

Measure retrieval separately (hit rate, relevance) and answer quality separately (faithfulness, correctness); see [Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md). If answers are wrong while the right passage was retrieved, the problem is generation, not context.

## Takeaways

- Step 1 fixes information failures with retrieval, tools, memory, and well-chosen instructions.
- Prompt assembly is its own design problem: budget, rank, order, label, and apply permissions.
- Measure retrieval and generation separately, and log the context for every request.

## Self-check questions

1. List four sources of context and what each adds.
2. Why must permission filtering happen before the prompt is assembled?
3. Why order stable content before variable content?

## Hands-on tie-in with this roadmap

- [Day 75: Baseline RAG](../../days/day71_day77/day75.md): retrieval, prompt with citations, and generation.
- [Day 95: Context management](../../days/day92_day98/day95.md): context budgeting, truncation, and summarization.
- [Day 87: Security & access](../../days/day85_day91/day87.md): document-level permissions in retrieval.

Next: [Step 2. Put in Guardrails](ch10_1_2_step_2_put_in_guardrails.md)
