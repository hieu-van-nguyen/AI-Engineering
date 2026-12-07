# 6.1.1 RAG Architecture

[Book index](../../ai_engineering_book.md) · [RAG](ch06_1_rag.md) · Previous: [RAG](ch06_1_rag.md) · Next: [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know the components of a RAG system and how data flows through them, so you can build, test, and debug each part.

## Two main components

- **Retriever:** finds the pieces of information relevant to the query. It has two jobs: **indexing** (organizing data so it can be searched) and **querying** (finding matches for a request).
- **Generator:** the model that writes the answer from the query plus the retrieved context.

The quality of the answer is bounded by both: a great generator cannot answer from the wrong context, and a great retriever is wasted if the generator ignores it.

## The two pipelines

```
INGESTION (offline, repeated as data changes)
  Load documents -> Clean / parse -> Chunk -> Embed (and/or keyword-index) -> Store with metadata

QUERY (online, per request)
  User query -> [rewrite] -> Retrieve top-k -> [rerank / filter] -> Build prompt -> Generate -> [cite / validate]
```

Items in brackets are optional steps added for quality (see [Retrieval Optimization](ch06_1_3_retrieval_optimization.md)).

## Ingestion in detail

1. **Load and parse.** Read files, web pages, tickets, and database rows. Handle formats such as PDF, HTML, Markdown, and Word documents; tables, images, and scans need extra care.
2. **Clean.** Remove boilerplate, navigation, duplicates, and irrelevant sections; keep titles and structure.
3. **Chunk.** Split documents into pieces small enough to retrieve precisely and large enough to be meaningful. Details below.
4. **Enrich.** Attach metadata: source, title, date, section, author, language, permissions, tenant.
5. **Index.** Store text and, depending on the retriever, embeddings (see [Introduction to Embedding](../ch03/ch03_3_3_introduction_to_embedding.md)) and/or a keyword index.
6. **Update.** Handle new, changed, and deleted documents with idempotent jobs and versioning, so the index does not go stale.

### Chunking basics

Chunk size is a trade-off:

| Smaller chunks | Larger chunks |
|----------------|----------------|
| Precise matching; less noise | More context per chunk |
| May lose surrounding meaning | May include irrelevant text; fewer chunks fit in the prompt |
| More chunks to store and search | Embeddings blur several topics together |

**Overlap** between consecutive chunks reduces the chance that an answer is split across a boundary. Example: a 1,000-token document split into chunks of 200 tokens with a 50-token overlap advances 150 tokens per chunk and yields 7 chunks, the last one shorter. Splitting along **natural structure** (headings, paragraphs, code blocks) usually beats blind fixed-size cuts.

Choose chunking by measuring retrieval quality on your own questions, not by copying defaults.

## Query pipeline in detail

1. **Understand the query.** Optionally rewrite it (resolve pronouns from chat history, expand abbreviations, split into sub-questions).
2. **Retrieve** the top-k chunks, with metadata filters (for example, only documents the user may see).
3. **Rerank and filter** to keep the best few, remove duplicates, and drop low-relevance results.
4. **Assemble the prompt:** instructions, retrieved chunks with source labels, and the question. Delimit the retrieved text and say it is reference material (see [Provide Sufficient Context](../ch05/ch05_2_2_provide_sufficient_context.md)).
5. **Generate** an answer grounded in the context; ask for citations; allow "I don't know" when the context lacks the answer.
6. **Post-process.** Validate citations, check format, apply safety filters, and log what was retrieved.

## Where RAG fails

| Failure | Typical cause |
|---------|---------------|
| The answer is not in the retrieved chunks | Poor chunking, weak retriever, missing document, bad query |
| The right chunk is retrieved but ranked low or cut off | No reranking, too small k, context budget |
| Retrieved but ignored or misused | Long noisy context, weak instructions, answer buried in the middle |
| Hallucination despite context | No "unknown" option, no citation requirement |
| Stale answers | Index not updated |
| Wrong user sees the wrong data | Permission filtering missing or applied after retrieval |
| Manipulated answers | Documents contain injected instructions |

## Security and privacy

- **Enforce permissions in the retrieval step**, before content reaches the model.
- Treat retrieved text as **untrusted**: documents can carry instructions meant to hijack the model (see [Jailbreaking and Prompt Injection](../ch05/ch05_3_2_jailbreaking_and_prompt_injection.md) and [Defenses Against Prompt Attacks](../ch05/ch05_3_4_defenses_against_prompt_attacks.md)).
- Redact sensitive data at ingestion where it is not needed.

## Evaluate the parts separately

Measure **retrieval** (did the relevant chunks come back?) apart from **generation** (given the context, was the answer faithful and complete?). This lets you see which stage to fix (see [Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md)).

## Takeaways

- RAG = retriever (index + query) + generator, with offline ingestion and online query pipelines.
- Chunking, metadata, update handling, and permissions are core design decisions.
- Evaluate retrieval and generation separately, and treat retrieved content as untrusted.

## Self-check questions

1. Draw the ingestion and query pipelines.
2. Why use overlap when chunking?
3. Why must permission filtering happen before generation?
4. List three failure modes of RAG and their likely causes.

## Hands-on tie-in with this roadmap

- [Day 61: RAG overview](../../days/day57_day63/day61.md): architecture diagram and failure modes.
- [Day 68: Document loading](../../days/day64_day70/day68.md): loaders for several file types.
- [Day 69: Chunking strategies](../../days/day64_day70/day69.md): compare chunking approaches on one corpus.
- [Day 72: Incremental ingestion](../../days/day71_day77/day72.md): upserts, deletes, and versioning.
- [Day 75: Baseline RAG](../../days/day71_day77/day75.md): retrieve, prompt with citations, generate.

Next: [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md)
