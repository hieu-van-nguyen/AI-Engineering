# 3.3.3 Introduction to Embedding

[Book index](../../ai_engineering_book.md) · [Exact evaluation](ch03_3_exact_evaluation.md) · Previous: [Similarity Measurements Against Reference Data](ch03_3_2_similarity_measurements_against_reference_data.md) · Next: [AI as a Judge](ch03_4_ai_as_a_judge.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand what an embedding is, how similarity between embeddings is computed, and where embeddings are used.

## What an embedding is

An **embedding** is a list of numbers (a vector) that represents an item (a word, sentence, document, image, or audio clip) so that **items with similar meaning end up close together** in the vector space.

```
"How do I reset my password?"  -> [0.12, -0.40, 0.83, ...]   (a vector with hundreds or thousands of numbers)
"I forgot my login password"   -> a nearby vector
"Best pizza recipe"            -> a far-away vector
```

The numbers are not individually interpretable; the **geometry** is what matters.

## How embeddings are produced

- A neural network, called an **embedding model**, maps input to a vector.
- Such models are trained so that related items are close and unrelated items are far, for example from text pairs or from image-caption pairs. Multimodal embedding models map different modalities (text and images) into the same space so they can be compared directly.
- Embedding models are usually separate from text-generating models and are much cheaper to run.

Facts to remember:

- The **dimension** (length of the vector) is fixed per model.
- Vectors from **different models are not comparable**; do not mix them in one index or comparison.
- Quality varies by language, domain, and text length; test on your data.

## Measuring closeness

**Cosine similarity** compares the direction of two vectors:

```
cosine(a, b) = (a · b) / (‖a‖ · ‖b‖)        range: −1 to 1 (higher = more similar)
```

Tiny example with 2-D vectors: `a = (1, 0)` and `b = (1, 1)` give `a · b = 1`, `‖a‖ = 1`, `‖b‖ = √2`, so cosine = 1/√2 ≈ **0.707**. Identical directions give 1, perpendicular vectors give 0.

Other measures include dot product and Euclidean distance; for normalized vectors they rank items the same way as cosine similarity.

## What embeddings are used for

| Use | How |
|-----|-----|
| **Semantic similarity in evaluation** | Compare an output with a reference by cosine similarity |
| **Semantic search and retrieval (RAG)** | Embed documents and the query, return the nearest vectors |
| **Clustering and topic discovery** | Group similar items |
| **Classification** | Train a small classifier on embeddings |
| **Deduplication** | Find near-duplicate texts |
| **Recommendation** | Match users with items by closeness |
| **Anomaly detection** | Flag items far from all clusters |

## Pitfalls

- High similarity does not mean the output is **correct**; two texts about the same topic can contradict each other.
- Similarity scores are not calibrated across models; thresholds must be chosen per model and task.
- Long texts compress many ideas into one vector; chunking affects results.
- Changing the embedding model requires re-embedding all stored data.

## Takeaways

- Embeddings turn items into vectors where closeness approximates meaning.
- Cosine similarity is the standard way to compare them.
- They power semantic evaluation, retrieval, clustering, and more, but similarity is not correctness.

## Self-check questions

1. Compute the cosine similarity of (1, 0) and (1, 1).
2. Why can't you compare vectors from two different embedding models?
3. Name three uses of embeddings besides evaluation.

## Hands-on tie-in with this roadmap

- [Day 4: NumPy](../../days/day1_day7/day4.md): dot product, norm, and cosine similarity from scratch.
- [Day 45: Embeddings](../../days/day43_day49/day45.md): embedding layers, similarity, and visualization.
- [Day 62: Embedding models](../../days/day57_day63/day62.md): embed documents with two models and compare.
- [Day 63: Similarity search](../../days/day57_day63/day63.md): brute-force versus approximate search.

Next: [AI as a Judge](ch03_4_ai_as_a_judge.md)
