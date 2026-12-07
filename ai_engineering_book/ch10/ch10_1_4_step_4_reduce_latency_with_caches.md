# 10.1.4 Step 4. Reduce Latency with Caches

[Book index](../../ai_engineering_book.md) · [AI engineering architecture](ch10_1_ai_engineering_architecture.md) · Previous: [Step 3. Add Model Router and Gateway](ch10_1_3_step_3_add_model_router_and_gateway.md) · Next: [Step 5. Add Agent Patterns](ch10_1_5_step_5_add_agent_patterns.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Use caching to avoid repeating expensive work, and know the different cache types, their risks, and how to measure them.

Figures are illustrative arithmetic; the discount in the prompt-caching example is a hypothetical value, so check each provider's current terms.

## Two families of cache

| Family | Where it lives | Reuses | Covered in |
|--------|----------------|--------|------------|
| **Inference-level caches** | Inside the model server | Internal attention state (the KV cache) for shared prompt prefixes | [Inference Service Optimization](../ch09/ch09_2_2_inference_service_optimization.md) |
| **Application-level caches** | In your system or gateway | Whole responses, or intermediate results | This section |

Inference-level reuse speeds up *computing* a response; application-level caching can *skip* the model call entirely. They are complementary.

## 1. Exact (response) cache

Store the answer for an identical request and return it on a repeat.

- **Key:** a hash of the normalized request: model, parameters, system prompt, user input, and any context that affects the answer.
- **Works for:** repeated, deterministic or low-variance requests (FAQ lookups, common classifications, shared reports).
- **Strengths:** instant, free, and exactly correct for that key.
- **Weaknesses:** low hit rate for free-form chat, since near-identical questions miss.

## 2. Semantic cache

Return a stored answer for a request that is **similar in meaning** to an earlier one.

```
new query -> embed -> nearest stored query (similarity >= threshold?) -> yes: return stored answer
                                                                       -> no:  call model, store result
```

| Aspect | Notes |
|--------|-------|
| **Benefit** | Higher hit rate than exact matching for natural language |
| **Core risk** | **False hits**: two questions that look alike but need different answers ("Can I return a gift?" versus "Can I return a gift without a receipt?") |
| **Threshold** | Higher means fewer false hits and fewer hits; tune on real traffic by reading near-threshold pairs |
| **Extra costs** | Embedding every request, a vector index, and invalidation logic |
| **Safety** | Never share cached answers across users when the answer depends on private data or permissions |

Start with exact caching; add semantic caching only if measurements show a worthwhile hit rate at a safe threshold.

## 3. Prompt (prefix) caching at the provider

Many providers cache the processed form of a long, repeated prompt prefix and charge less for cached input tokens.

### Worked example (hypothetical discount)

A prompt has 3,000 stable prefix tokens and 200 variable tokens. If cached tokens cost 0.1 of the normal input price (hypothetical):

- Effective input cost = (3,000 × 0.1 + 200) / 3,200 = 500 / 3,200 = **0.156**, about **84% cheaper** per request, and TTFT also falls because the prefix does not need reprocessing.

To benefit, put **stable content first** (instructions, tool definitions, documents) and **variable content last**, and keep the prefix **byte-identical** between requests ([Organize and Version Prompts](../ch05/ch05_2_7_organize_and_version_prompts.md)). Cached prefixes expire after a short time, so traffic patterns matter.

## 4. Caching other parts of the pipeline

| Cached item | Example |
|-------------|---------|
| **Embeddings** | Embedding of a repeated document or query |
| **Retrieval results** | Top-k passages for frequent queries |
| **Tool results** | Responses from slow or rate-limited APIs, with short lifetimes |
| **Intermediate generations** | Summaries of long documents reused across requests |
| **Guardrail verdicts** | Classification of identical text |
| **Query rewrites and routing decisions** | For repeated inputs |

## Worked example: expected savings

Suppose 30% of requests hit a response cache. A hit costs about 1% of a model call and takes 0.05 s; a miss costs 1 unit and takes 6.4 s.

- Expected cost per request = 0.7 × 1 + 0.3 × 0.01 = **0.703 units**, a **29.7% saving**.
- Expected latency = 0.7 × 6.4 + 0.3 × 0.05 = **4.495 s** (illustrative).

Savings scale with hit rate, so **measure the real hit rate** before investing, and track it continuously.

## Hard problems

| Problem | Why it matters | Mitigation |
|---------|----------------|------------|
| **Invalidation** | Cached answers go stale when data, prompts, or models change | Time-to-live, versioned keys (include model and prompt version), explicit purge on data updates |
| **Personalization and permissions** | A cached answer may reveal data to the wrong user | Include user or tenant in the key, or cache only non-personalized parts |
| **Non-determinism** | Sampling makes responses vary; users may want fresh variants | Cache when low temperature or variety is not important |
| **Privacy** | Cache contents are stored data | Apply retention limits, encryption, and no caching of sensitive requests |
| **Wrong answers persist** | One bad cached answer is served many times | Cache only validated outputs; allow purge; monitor feedback |
| **Prompt injection poisoning** | An attacker could cause a bad answer to be cached for others | Do not cache outputs derived from untrusted content for shared keys |
| **Complexity** | Another system to operate and debug | Log hits and misses in traces |

## Measuring caches

- **Hit rate** (by cache type, route, and request kind).
- **Latency and cost with and without** the cache.
- **Quality of cached answers** (sampled review) and **false-hit rate** for semantic caches.
- **Staleness incidents** and purge activity.

Cache metrics belong on the same dashboards as other system metrics ([Metrics](ch10_2_1_metrics.md)).

## Takeaways

- Inference-level caches reuse internal state; application-level caches skip calls.
- Exact caching is safe and simple; semantic caching raises hit rate but risks false hits and needs tuned thresholds.
- Provider prompt caching rewards prompts with stable prefixes and variable content last.
- Invalidation, permissions, privacy, and poisoning are the real difficulties; measure hit rate and answer quality.

## Self-check questions

1. Why include model and prompt version in a cache key?
2. Give an example of a false hit in a semantic cache.
3. A prompt has 2,000 stable and 500 variable tokens with cached tokens at 0.1 price. What is the effective input cost fraction?

## Hands-on tie-in with this roadmap

- [Day 123: Caching](../../days/day120_day126/day123.md): prompt, semantic, and response caching with measured cost and latency reduction.
- [Day 132: Cost engineering](../../days/day127_day133/day132.md): caching as a cost lever.
- [Day 137: Data protection](../../days/day134_day140/day137.md): keep sensitive data out of caches and logs.

Next: [Step 5. Add Agent Patterns](ch10_1_5_step_5_add_agent_patterns.md)
