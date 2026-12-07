# 6.1.2 Retrieval Algorithms

[Book index](../../ai_engineering_book.md) · [RAG](ch06_1_rag.md) · Previous: [RAG Architecture](ch06_1_1_rag_architecture.md) · Next: [Retrieval Optimization](ch06_1_3_retrieval_optimization.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the main ways to find relevant chunks (term-based, embedding-based, and hybrid), how to compare them, and how to measure retrieval quality.

## Term-based (lexical) retrieval

Match the **words** in the query against the words in documents.

- **Inverted index:** a map from each term to the documents that contain it, making lookups fast.
- **TF-IDF:** scores a term higher when it appears often in a document (term frequency) but rarely across the collection (inverse document frequency).
- **BM25:** a widely used refinement of TF-IDF that dampens repeated terms and adjusts for document length. It is a strong baseline that is cheap, fast, and needs no model.

| Strengths | Weaknesses |
|-----------|------------|
| Excellent for exact terms: names, error codes, IDs, rare words | Misses synonyms and paraphrases ("car" vs "automobile") |
| Cheap, fast, simple, explainable | Sensitive to wording and spelling |
| Works without a model or GPUs | Does not understand meaning |

## Embedding-based (semantic, dense) retrieval

Convert the query and chunks to **embedding vectors** and find the nearest ones (see [Introduction to Embedding](../ch03/ch03_3_3_introduction_to_embedding.md)). Closeness is usually measured by cosine similarity.

| Strengths | Weaknesses |
|-----------|------------|
| Matches meaning, paraphrases, and different wording | Can miss exact identifiers or rare terms |
| Works across languages if the embedding model does | Needs an embedding model and vector storage |
| Good for natural-language questions | Quality depends on the embedding model and domain |
| | Less explainable: hard to say why something matched |

### Finding nearest vectors quickly

- **Exact (brute-force) search:** compare the query to every vector. Perfect results, but cost grows with collection size; fine for small collections.
- **Approximate nearest neighbor (ANN) search:** trades a little accuracy for large speedups. Common families:
  - **Graph-based** (for example HNSW): navigate a graph of neighbors.
  - **Clustering-based** (for example IVF): search only the nearest clusters.
  - **Hashing-based** (for example LSH): hash similar vectors to the same buckets.
  - **Quantization** (for example product quantization): compress vectors to save memory and speed up comparison.
- The trade-offs are **recall (how many true neighbors are found), latency, memory, build time, and update cost**. Tune on your data and measure.

### Where vectors are stored
Options include libraries for in-process search, general databases with vector extensions, and dedicated vector databases. Compare them on your needs: filtering, scale, update patterns, operations, and cost. Check current documentation rather than assuming features.

## Hybrid retrieval

Combine lexical and semantic search to get the strengths of both: run both retrievers, then merge the ranked lists.

### Reciprocal rank fusion (RRF)

RRF scores each document by its rank in each list, without needing comparable raw scores:

```
RRF score(d) = Σ over lists  1 / (k + rank_of_d_in_list)        (k is a constant, often around 60)
```

Worked example with k = 60:

| Document | Rank in keyword list | Rank in semantic list | RRF score |
|----------|----------------------|-----------------------|-----------|
| A | 1 | 3 | 1/61 + 1/63 ≈ 0.03227 |
| B | 2 | 1 | 1/62 + 1/61 ≈ 0.03252 |

B wins overall because it ranks well in both lists, even though A was first in one.

## Comparing the approaches

| Aspect | Term-based | Embedding-based | Hybrid |
|--------|------------|-----------------|--------|
| Indexing speed | Fast | Slower (embedding step) | Both |
| Query speed | Very fast | Fast with ANN | Sum of both |
| Exact term matches | Strong | Weak | Strong |
| Meaning and paraphrase | Weak | Strong | Strong |
| Storage | Small | Larger | Larger |
| Setup effort | Low | Medium | Higher |

A practical path: start with BM25 as a baseline, add embeddings, then combine and measure whether hybrid beats each alone on your questions.

## Measuring retrieval quality

You need a set of questions with known relevant chunks (see [Step 3](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)). Then compute:

| Metric | Meaning | Example |
|--------|---------|---------|
| **Recall@k** | Share of the relevant items found in the top k | 3 relevant chunks, 2 of them in the top 5: 2/3 ≈ 0.67 |
| **Precision@k** | Share of the top k that is relevant | 2 relevant in the top 5: 2/5 = 0.4 |
| **MRR** (mean reciprocal rank) | Average of 1 / rank of the first relevant result | First relevant at rank 1 for one query and rank 4 for another: (1 + 0.25) / 2 = 0.625 |
| **nDCG** | Rewards relevant results appearing higher, with graded relevance | Higher is better; 1.0 is an ideal ordering |

Retrieval **recall** is often the key metric for RAG: if the relevant chunk is not retrieved, the generator cannot use it. Also track **latency** and **cost** per query.

## Takeaways

- BM25 is a strong, cheap baseline; embeddings add semantic matching; hybrid usually does best.
- ANN search trades accuracy for speed; tune and measure.
- Evaluate with recall@k, MRR, and nDCG on your own questions.

## Self-check questions

1. Give one query where BM25 beats embeddings and one where embeddings beat BM25.
2. Compute the RRF scores for a document ranked 2nd and 2nd in two lists (k = 60).
3. Why is recall@k especially important for RAG?

## Hands-on tie-in with this roadmap

- [Day 62: Embedding models](../../days/day57_day63/day62.md): embed documents with two models.
- [Day 63: Similarity search](../../days/day57_day63/day63.md): brute force versus approximate search.
- [Day 64: Vector databases](../../days/day64_day70/day64.md): load the same data into two stores.
- [Day 77: Retrieval metrics](../../days/day71_day77/day77.md): recall@k, MRR, nDCG.
- [Day 78: Hybrid search](../../days/day78_day84/day78.md): BM25 plus dense with reciprocal rank fusion.

Next: [Retrieval Optimization](ch06_1_3_retrieval_optimization.md)
