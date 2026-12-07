# 7.2.3 Finetuning and RAG

[Book index](../../ai_engineering_book.md) · [When to finetune](ch07_2_when_to_finetune.md) · Previous: [Reasons Not to Finetune](ch07_2_2_reasons_not_to_finetune.md) · Next: [Memory Bottlenecks](ch07_3_memory_bottlenecks.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Decide between finetuning and RAG, or combine them, based on what kind of failure you see.

## The central distinction

| Failure type | Meaning | Remedy |
|--------------|---------|--------|
| **Information-based** | The model lacks or misstates facts: private data, recent events, details of your products | **RAG** (supply the facts in context) |
| **Behavior-based** | The model has the facts but does not act as you need: wrong format, tone, reasoning pattern, task execution | **Finetuning** (change how it behaves) |

A useful short rule: **RAG is for facts, finetuning is for form.** Diagnose by reading failures: if a human given the same context would produce the right answer, the fix is probably behavioral; if the human would need to look something up, it is informational.

## Comparison

| Aspect | RAG | Finetuning |
|--------|-----|------------|
| What it changes | The prompt's context | The model's weights |
| Adds new or fresh knowledge | Yes; update the index | Poorly; needs retraining |
| Shows sources and citations | Yes | No |
| Access control per user | Yes (filter at retrieval) | Hard; the weights are shared |
| Changes style, format, behavior | Weakly | Strongly |
| Upfront effort | Pipeline and index | Data, training, evaluation |
| Per-request cost | Higher input tokens (retrieved context) | Lower input tokens; maybe a smaller model |
| Latency | Retrieval step plus longer prompt | Often lower |
| Update speed | Fast | Slow |
| Failure style | Retrieval misses, ignored context | Forgetting, stale behavior |
| Maintenance | Index freshness, retriever quality | Retraining, versioning |

## Evidence from practice

- For **knowledge-heavy** tasks, retrieval commonly beats finetuning, and finetuning on top of RAG adds modest gains, so try RAG first.
- For **behavior-heavy** tasks (format, style, skill), finetuning often wins and can shorten prompts.
- Many problems need both **facts and form**.

Test on your data rather than assuming: build one evaluation set and compare prompt-only, RAG, finetuned, and finetuned plus RAG.

## Combining them

A common production design:

1. **RAG** supplies current, private, citable facts.
2. A **finetuned model** (often a smaller one) reads the retrieved context and produces answers in the required format and style, and has learned to use retrieved context well and to say "not found".

Finetuning can also improve RAG components themselves: the **embedding model** (see [Retrieval Optimization](../ch06/ch06_1_3_retrieval_optimization.md)), a **reranker**, or a **query-rewriting** model.

## A practical order of attack

```
1. Better prompts and examples; measure.
2. Add retrieval for missing facts ([RAG](../ch06/ch06_1_rag.md)); measure.
3. If failures are now behavioral, collect examples of correct behavior.
4. Finetune a model (start with a parameter-efficient method); compare with steps 1-2.
5. Combine, if the gains add up and justify the cost.
```

## Diagnosing with a failure table

Take 50 or so failing cases and label each:

| Label | Count | Suggests |
|-------|-------|----------|
| Missing or wrong fact | ... | RAG, better retrieval |
| Wrong format or schema | ... | Clearer prompt, structured output, finetuning |
| Wrong tone or style | ... | Examples, finetuning |
| Reasoning error | ... | Decomposition, thinking steps, stronger model, maybe finetuning |
| Refused or over-refused | ... | Prompt and policy changes, preference tuning |
| Retrieval returned nothing useful | ... | Improve retrieval (chunking, hybrid, reranking) |

The distribution of labels points to the right investment.

## Takeaways

- RAG fixes information problems; finetuning fixes behavior problems.
- RAG gives freshness, citations, and access control; finetuning gives format, style, and efficiency.
- Try prompting, then RAG, then finetuning, and combine only when evaluation shows added value.

## Self-check questions

1. A support bot gives correct policy but in the wrong tone. RAG or finetuning?
2. A bot cites outdated prices. RAG or finetuning?
3. Describe a system that uses both, and what each part contributes.

## Hands-on tie-in with this roadmap

- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): `notes/prompt-vs-rag-vs-finetune.md`.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): compare tuned, base, and prompted models on a held-out set.

Next: [Memory Bottlenecks](ch07_3_memory_bottlenecks.md)
