# 6.1.3 Retrieval Optimization

[Book index](../../ai_engineering_book.md) · [RAG](ch06_1_rag.md) · Previous: [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md) · Next: [RAG Beyond Texts](ch06_1_4_rag_beyond_texts.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn the common techniques to improve what a RAG system retrieves, and how to decide which ones are worth their cost.

## Work in a measured loop

Start with a simple baseline (chunk, embed, retrieve top-k, generate). Measure retrieval recall and answer quality on your question set. Change **one thing at a time** and keep what helps (see [Iterate on Your Prompts](../ch05/ch05_2_5_iterate_on_your_prompts.md) for the same discipline). The techniques below are hypotheses to test.

## 1. Chunking strategy

| Strategy | Idea | Good for |
|----------|------|----------|
| **Fixed size with overlap** | Cut every N tokens, overlapping slightly | Simple baseline |
| **Recursive** | Split by large separators first (sections), then smaller (paragraphs, sentences) | General text |
| **Structure-aware** | Use headings, lists, tables, code blocks, or page layout | Documentation, reports, code |
| **Semantic** | Split where topic shifts, using embeddings | Long, varied text |
| **Parent-child (small-to-big)** | Search small chunks, but give the model the larger parent section | Precise matching with more context |
| **Sentence window** | Retrieve a sentence and include neighbors | Fine-grained facts |

Measure how chunk size affects retrieval hit rate on your questions, rather than adopting a default.

## 2. Enrich chunks with context

A chunk taken out of its document can be ambiguous ("The company reported an increase" without saying which company or year). Fixes:

- Add **metadata**: title, section, date, source, product.
- Prepend a short **contextual header or summary** that situates the chunk in its document before embedding it (often called contextual retrieval).
- Add generated **questions the chunk answers** or a short summary to the index, to match user phrasing.

Cost: extra model calls at ingestion; benefit: better matching.

## 3. Query transformation

User queries are often short, vague, or depend on chat history. Improve them before retrieval:

| Technique | Idea |
|-----------|------|
| **Rewriting** | Turn a conversational follow-up ("what about its price?") into a standalone query |
| **Expansion and multi-query** | Generate several variants and merge results |
| **Decomposition** | Split a complex question into sub-questions, retrieve for each |
| **Hypothetical document (HyDE)** | Have the model write a draft answer, then search with it instead of the question |
| **Step-back** | Ask a more general question first to retrieve background |
| **Routing** | Choose which index or source to search based on the query |

Each adds a model call (latency and cost) and can drift from the user's intent, so verify gains.

## 4. Hybrid search

Combine lexical and semantic retrieval with rank fusion (see [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md)). It often improves recall for queries with both exact terms and natural-language meaning.

## 5. Metadata filtering

Narrow the search with filters (date range, product, language, document type, tenant, permission) before or during vector search. This improves relevance and is required for access control and multi-tenancy.

## 6. Reranking

Retrieve a **larger candidate set** quickly (for example top 50), then rescore with a more accurate but slower model that reads the query and each candidate together (a **cross-encoder** or a reranking service), and keep the best few (for example top 5).

- Benefit: usually a meaningful relevance improvement.
- Cost: extra latency and compute proportional to the candidate set size.

## 7. Choose or adapt the embedding model

- Compare embedding models on **your** data; general rankings may not match your domain.
- Consider **finetuning** embeddings or using domain-specific ones if domain vocabulary is poorly matched.
- Re-embed everything when you change the model; keep vectors from one model only in one index.

## 8. Assemble context carefully

- **Deduplicate** near-identical chunks.
- **Order** by relevance, with key items near the start or end (see [Context Length and Context Efficiency](../ch05/ch05_1_4_context_length_and_context_efficiency.md)).
- **Limit** total tokens; more is not always better.
- **Label sources** so the model can cite them.
- Consider **compressing or summarizing** retrieved text when it is long.

## 9. Let the model decide when to retrieve

Not every question needs retrieval. A **retrieval gate** or an agent that calls a search tool (see [Tools](ch06_2_2_tools.md)) can skip retrieval for general questions and run multiple searches for hard ones. This is sometimes called agentic retrieval.

## 10. Engineering levers

- **Caching** of embeddings and frequent queries.
- **Batching** at ingestion.
- **ANN parameter tuning** to balance recall and latency.
- **Monitoring** retrieval quality in production, with user feedback and failed-query review.

## Deciding what to adopt

| Question | Action |
|----------|--------|
| Is recall low? | Improve chunking, add hybrid, enrich chunks, transform queries |
| Is recall fine but answers poor? | Rerank, trim context, improve prompting, check generation |
| Is latency too high? | Reduce candidates, cache, tune ANN, skip unnecessary steps |
| Are costs high? | Reduce extra model calls, use smaller models for rewriting or reranking |
| Are permissions an issue? | Use metadata filters and per-tenant indexes |

## Takeaways

- Improve retrieval through chunking, enrichment, query transformation, hybrid search, filtering, and reranking.
- Test each change on your own question set; each technique costs latency or money.
- Retrieval recall first, then ranking and context assembly.

## Self-check questions

1. Explain parent-child chunking and why it helps.
2. When is reranking worth its extra latency?
3. What can go wrong with query rewriting?
4. Give two uses of metadata filtering.

## Hands-on tie-in with this roadmap

- [Day 65: Metadata & filtering](../../days/day64_day70/day65.md): filtered search and multi-tenancy.
- [Day 69: Chunking strategies](../../days/day64_day70/day69.md) and [Day 70: Chunk evaluation](../../days/day64_day70/day70.md): compare chunking and measure hit rate.
- [Day 71: Metadata enrichment](../../days/day71_day77/day71.md): contextual chunk headers.
- [Day 79: Reranking](../../days/day78_day84/day79.md): before and after metrics and latency cost.
- [Day 80: Query transformation](../../days/day78_day84/day80.md): rewriting, multi-query, HyDE, and decomposition.

Next: [RAG Beyond Texts](ch06_1_4_rag_beyond_texts.md)
