# 6.1.4 RAG Beyond Texts

[Book index](../../ai_engineering_book.md) · [RAG](ch06_1_rag.md) · Previous: [Retrieval Optimization](ch06_1_3_retrieval_optimization.md) · Next: [Agents](ch06_2_agents.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

See how retrieval extends to images, tables, databases, graphs, and other kinds of data, and what changes in each case.

## The general pattern

RAG is about getting the right information into the model's context. The information does not have to be plain text documents. For each data type, ask three questions:

1. How do I **represent** it so it can be searched?
2. How do I **retrieve** the relevant parts?
3. How do I **present** it to the model so it can use it?

## Multimodal RAG: images, audio, and video

| Approach | Idea | Notes |
|----------|------|-------|
| **Caption or transcribe, then use text RAG** | Convert images to descriptions, audio and video to transcripts, then index the text | Simple, uses existing pipeline; loses detail the caption omits |
| **Multimodal embeddings** | Embed images and text into a shared space so a text query can find images (and the reverse) | Preserves visual content; depends on the embedding model |
| **Retrieve the image itself and pass it to a multimodal model** | The generator sees the actual picture, chart, or page | Needs a model that accepts images; costs more tokens |
| **Time-aware retrieval** | Index video and audio segments with timestamps | Lets answers point to the moment in the recording |

Practical points:

- **Documents with layouts** (scanned pages, slides, forms) may need **layout-aware parsing** or OCR. OCR errors silently corrupt the index, so inspect samples.
- Charts and figures often hold the answer; text-only extraction can miss them.
- Evaluate with questions whose answers live in the non-text content.

## Tabular and structured data (SQL and APIs)

Questions like "What was revenue last quarter by region?" are answered by **querying**, not by searching text chunks.

- **Text-to-SQL:** the model writes a query from the question and the **schema** (retrieve only the relevant tables and columns if the schema is large), your system executes it, and the **result** goes back as context for the answer.
- **API retrieval:** the model calls an API (orders, inventory, tickets) through a tool and uses the response.
- **Table-as-text:** small tables can be converted to text (Markdown, CSV, or sentences) and retrieved like documents; large tables are better queried.

Cautions:

- Run generated queries with **read-only, least-privilege** access and limits on time and rows.
- Validate queries before execution where possible, and show the query for audit.
- Evaluate with **execution accuracy**: does the query return the right result? (see [Functional Correctness](../ch03/ch03_3_1_functional_correctness.md)).

## Knowledge graphs and GraphRAG

Some questions need **relationships** and multi-hop reasoning ("Which suppliers of the parts in product X are in region Y?"). Text-chunk similarity may not connect the pieces.

- **Knowledge graph:** entities (nodes) and relationships (edges), built from data or extracted from text by a model.
- **GraphRAG-style approaches:** retrieve connected subgraphs or summaries of communities of related entities, then give them to the model, which helps with broad "what are the main themes" questions and multi-hop questions.
- Costs: building and maintaining the graph is expensive and error-prone; start only if simple retrieval fails on relationship-heavy questions.

## Code retrieval

Searching a codebase differs from prose: split by **functions, classes, and files**, include signatures and docstrings, use **both** lexical search (identifiers matter) and semantic search, and follow references (imports, call graphs). Keep file paths and line ranges as metadata so the model can cite locations.

## Web search and external sources

Search engines and web fetch tools provide fresh, broad information. Treat results as **untrusted** (injection risk) and track source and date. See [Tools](ch06_2_2_tools.md).

## Combining sources

Real applications blend sources: a support assistant may search help articles (text), look up an order (API), and check a policy table (SQL). A **router** or an agent decides which source to query, and the answer cites each.

## Evaluation

Evaluate each data type with its own retrieval metric (recall for chunks, execution accuracy for SQL, relevance for images) and the whole answer for faithfulness. Create test questions that need the non-text sources.

## Takeaways

- RAG generalizes: represent, retrieve, and present any data type.
- Images and audio can be captioned or embedded; tables and APIs are queried; relationships may need graphs.
- Use least-privilege access for queries and treat external content as untrusted.

## Self-check questions

1. Describe two ways to make images searchable.
2. Why is text-to-SQL better than chunk retrieval for aggregate questions?
3. When might a knowledge graph be worth building?

## Hands-on tie-in with this roadmap

- [Day 68: Document loading](../../days/day64_day70/day68.md): PDFs, tables, and OCR caveats.
- [Day 85: Advanced patterns](../../days/day85_day91/day85.md): GraphRAG concept, agentic retrieval, and long-context versus RAG.

Next: [Agents](ch06_2_agents.md)
