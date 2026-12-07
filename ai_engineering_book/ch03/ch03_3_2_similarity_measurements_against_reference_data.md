# 3.3.2 Similarity Measurements Against Reference Data

[Book index](../../ai_engineering_book.md) · [Exact evaluation](ch03_3_exact_evaluation.md) · Previous: [Functional Correctness](ch03_3_1_functional_correctness.md) · Next: [Introduction to Embedding](ch03_3_3_introduction_to_embedding.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Score outputs by how close they are to known good answers (references), and know the strengths and limits of each similarity measure.

## Reference data

A **reference** (also called ground truth or gold answer) is a trusted correct output for an input. Similarity-based evaluation compares the model's output with it. References usually come from human experts or carefully checked sources.

Quality of references matters as much as the metric: wrong or narrow references give wrong or unfair scores. Where several answers are valid, use multiple references.

## Four ways to measure similarity

| Measure | What it checks | Good for | Weakness |
|---------|----------------|----------|----------|
| **Exact match** | Output equals the reference (after normalization) | Short factual answers, labels, numbers | Rejects correct answers phrased differently |
| **Lexical similarity** | Overlap of characters, words, or word sequences | Translation, summaries (rough) | Ignores meaning; paraphrases score low |
| **Semantic similarity** | Closeness of meaning using embeddings | Paraphrases, short answers, retrieval checks | Depends on the embedding model; can reward topical but wrong answers |
| **Human or AI judgment** (covered later) | Overall quality | Open-ended output | Cost, bias |

### Exact match
Compare strings after normalizing case, whitespace, punctuation, and number formats. Variants allow "contains the reference" or matching any of several accepted answers. Simple and strict.

### Lexical similarity
- **Fuzzy matching / edit distance:** how many character edits separate two strings. Good for catching typos.
- **N-gram overlap:** how many word sequences (unigrams, bigrams, and so on) are shared. Well-known metrics built on this idea include BLEU (precision-oriented, from machine translation), ROUGE (recall-oriented, common for summarization), and METEOR (adds stemming and synonyms). They are cheap and reproducible, but they only see surface wording.

### Semantic similarity
Convert both texts to embedding vectors and compute **cosine similarity** (see [Introduction to Embedding](ch03_3_3_introduction_to_embedding.md)). Scores reflect meaning more than wording, so a paraphrase can score high. Metrics that compare contextual token embeddings between output and reference follow the same idea.

## Choosing a threshold

Similarity scores are continuous; pass/fail needs a threshold. Set it by looking at examples around the cutoff and checking against human labels, rather than copying a value from elsewhere.

## Strengths and weaknesses overall

- **Pros:** cheap, fast, reproducible, easy to track over time.
- **Cons:** need reference data (costly to create); lexical scores penalize valid rewording; semantic scores depend on the embedding model; none verify factual truth.
- Reference-based scores correlate only loosely with human judgment on open-ended tasks such as summaries and dialogue.

## Practical guidance

- Prefer **exact match** for constrained answers and **functional correctness** when possible.
- Use lexical metrics as a quick regression signal, not as the quality verdict.
- Use semantic similarity for short, meaning-focused comparisons; validate it on a sample against human ratings.
- Keep a human-reviewed subset to check that the automated scores track quality.

## Takeaways

- Similarity evaluation needs good reference data and a measure that fits the task.
- Exact match is strict, lexical metrics see wording, semantic metrics see meaning.
- Calibrate thresholds and sanity-check against human judgment.

## Self-check questions

1. Why can a correct paraphrase fail exact match and lexical overlap?
2. Name one weakness of semantic similarity.
3. How would you choose a pass threshold for a similarity score?

## Hands-on tie-in with this roadmap

- [Day 4: NumPy](../../days/day1_day7/day4.md): implement cosine similarity without loops.
- [Day 25: Eval harness v1](../../days/day22_day28/day25.md): exact-match scoring against labeled examples.

Next: [Introduction to Embedding](ch03_3_3_introduction_to_embedding.md)
