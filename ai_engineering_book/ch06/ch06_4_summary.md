# 6.4 Summary

[Book index](../../ai_engineering_book.md) · Previous: [Memory](ch06_3_memory.md) · Next: [Chapter 7: Finetuning Overview](../ch07/ch07_1_finetuning_overview.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 6 in one paragraph

RAG and agents are the two main patterns for giving a model what it lacks. RAG retrieves relevant information at request time (through an ingestion pipeline and a query pipeline, using lexical, semantic, or hybrid retrieval, improved by chunking, enrichment, query transformation, filtering, and reranking) and extends to images, tables, graphs, and code. Agents give the model tools and a loop so it can plan and act over several steps, which creates new failure modes (invalid plans, tool errors, runaway cost, injection) that must be evaluated with task sets and traces. Memory stores what must persist beyond a single call and is retrieved selectively into context, with care for privacy, isolation, and poisoning.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [RAG](ch06_1_rag.md) | Build query-specific context; complements, not replaced by, long context |
| [RAG Architecture](ch06_1_1_rag_architecture.md) | Ingestion and query pipelines, chunking, metadata, permissions, evaluate retrieval and generation separately |
| [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md) | BM25, embeddings with ANN, hybrid with rank fusion; recall@k, MRR, nDCG |
| [Retrieval Optimization](ch06_1_3_retrieval_optimization.md) | Chunking, enrichment, query transformation, filtering, reranking, context assembly |
| [RAG Beyond Texts](ch06_1_4_rag_beyond_texts.md) | Multimodal, tabular and SQL, graphs, code, web; least-privilege queries |
| [Agents](ch06_2_agents.md) | Models that act through tools; start with the least autonomy that works |
| [Agent Overview](ch06_2_1_agent_overview.md) | The loop, ReAct, workflows versus agents, error compounding |
| [Tools](ch06_2_2_tools.md) | Read, capability, and write tools; schema design; permissions; MCP |
| [Planning](ch06_2_3_planning.md) | Plan styles, validate before executing, reflection, replanning |
| [Agent Failure Modes and Evaluation](ch06_2_4_agent_failure_modes_and_evaluation.md) | Failure taxonomy; trajectory evaluation; repeated runs; controls |
| [Memory](ch06_3_memory.md) | Short-term versus long-term; summarization; retrieval; privacy and poisoning |

## Ideas to remember

1. RAG is the cheapest way to add private, fresh knowledge, and it adds citations and access control.
2. Retrieval recall bounds answer quality: measure retrieval separately from generation.
3. BM25 is a strong baseline; embeddings add meaning; hybrid with rank fusion often wins.
4. Improve retrieval with measured experiments: chunking, enrichment, query transformation, filters, reranking.
5. Retrieval generalizes to images, tables, graphs, code, and APIs.
6. Prefer workflows when steps are known; use agents for open-ended tasks, with limits.
7. Per-step errors compound across agent steps.
8. Tools need clear descriptions, strict schemas, least privilege, approval for risky actions, and untrusted outputs.
9. Validate plans before executing and evaluate whole trajectories with repeated runs.
10. Memory is external and selective: summarize, retrieve, isolate per user, and guard against poisoning.

## What comes next

Chapter 7 covers finetuning: when it is worth doing, the memory bottlenecks of training, and techniques such as parameter-efficient finetuning. It also returns to the question of finetuning versus RAG, with this chapter as the retrieval side of that comparison.

## Self-check questions (whole chapter)

1. Design a RAG system for a document set you know: list ingestion steps, retrieval method, and three optimizations, and how you would measure each.
2. Decide whether a task needs a workflow or an agent, and justify.
3. List the tools an agent would need for a support task, and mark each as read, capability, or write, with safeguards.
4. Describe a memory design that stays within a context budget and respects user privacy.

## Hands-on tie-in with this roadmap

- [Day 75: Baseline RAG](../../days/day71_day77/day75.md) and [Day 79: Reranking](../../days/day78_day84/day79.md): build and improve a RAG system with measurements.
- [Day 92: Agent loop from scratch](../../days/day92_day98/day92.md) and [Day 105: Agent evals](../../days/day99_day105/day105.md): build and evaluate an agent.
- [Day 96: Memory](../../days/day92_day98/day96.md): add persistent memory.

Next: [Chapter 7: Finetuning Overview](../ch07/ch07_1_finetuning_overview.md).
