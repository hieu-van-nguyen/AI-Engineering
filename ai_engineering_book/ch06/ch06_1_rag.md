# 6.1 RAG

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 5 Summary](../ch05/ch05_4_summary.md) · Next: [RAG Architecture](ch06_1_1_rag_architecture.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A model answers well only if it has the right information. Its built-in knowledge is general, can be outdated, and does not include your private data. **Retrieval-augmented generation (RAG)** fixes this by **fetching relevant information at request time and placing it in the prompt**. The model then answers using that context.

In short: RAG is a way to build **context that is specific to each query**, instead of hoping the model already knows the facts.

## Why use RAG

| Need | How RAG helps |
|------|----------------|
| **Private or proprietary knowledge** | Search your own documents, tickets, and databases |
| **Fresh information** | Update the index instead of retraining the model |
| **Less hallucination** | Ground answers in sources and cite them (see [Provide Sufficient Context](../ch05/ch05_2_2_provide_sufficient_context.md)) |
| **Data too large for the context window** | Retrieve only the relevant pieces |
| **Access control and auditability** | Filter by user permissions; show sources |
| **Lower cost than finetuning for knowledge** | No training run to add or change facts |

RAG supplies **knowledge**. It does not by itself change the model's style or skills; that is where finetuning may help (see [Domain-Specific Models](../ch02/ch02_1_2_domain_specific_models.md)).

## RAG versus long context

Long context windows let you paste many documents directly, which can be simpler for small corpora. RAG still matters because:

- Large corpora do not fit in any window.
- Sending everything costs more and can distract the model (see [Context Length and Context Efficiency](../ch05/ch05_1_4_context_length_and_context_efficiency.md)).
- Retrieval lets you enforce permissions and cite exact sources.

Often the best systems combine both: retrieve a focused set, then let the model read it with a generous window.

## What this section covers

| Topic | Question |
|-------|----------|
| [RAG Architecture](ch06_1_1_rag_architecture.md) | What are the parts and how does data flow? |
| [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md) | How do you find relevant chunks (keyword, semantic, hybrid)? |
| [Retrieval Optimization](ch06_1_3_retrieval_optimization.md) | How do you improve what gets retrieved? |
| [RAG Beyond Texts](ch06_1_4_rag_beyond_texts.md) | What about images, tables, graphs, and other data? |

## Self-check questions

1. What problem does RAG solve that prompting alone cannot?
2. Why does long context not make RAG obsolete?

## Hands-on tie-in with this roadmap

- [Day 61: RAG overview](../../days/day57_day63/day61.md): why RAG, the architecture, and failure modes.
- [Day 75: Baseline RAG](../../days/day71_day77/day75.md): an end-to-end RAG that answers with sources.

Next: [RAG Architecture](ch06_1_1_rag_architecture.md)
