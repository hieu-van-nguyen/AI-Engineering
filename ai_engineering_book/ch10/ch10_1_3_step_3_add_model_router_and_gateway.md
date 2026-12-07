# 10.1.3 Step 3. Add Model Router and Gateway

[Book index](../../ai_engineering_book.md) · [AI engineering architecture](ch10_1_ai_engineering_architecture.md) · Previous: [Step 2. Put in Guardrails](ch10_1_2_step_2_put_in_guardrails.md) · Next: [Step 4. Reduce Latency with Caches](ch10_1_4_step_4_reduce_latency_with_caches.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why applications put a router in front of several models and a gateway in front of all model access, and how to design them.

Figures use hypothetical **cost units**, not real prices.

## Why more than one model

Different requests need different things. A single large model for everything is expensive and often slower than needed; a single small model fails on hard cases. Reasons to use several:

- **Cost and latency:** easy requests go to a small, cheap model.
- **Capability:** specialized models for code, vision, or particular languages.
- **Availability:** a backup when one provider fails or throttles you.
- **Risk management:** avoid dependence on one vendor.
- **Compliance:** sensitive requests stay on a self-hosted or approved model ([Model Build Versus Buy](../ch04/ch04_2_2_model_build_versus_buy.md)).

## The model router

A **router** looks at each request and chooses which model (or pipeline) handles it.

```
request -> [intent / difficulty classifier] -> small model | large model | specialist | self-hosted model
```

### Routing approaches

| Approach | How it decides | Notes |
|----------|----------------|-------|
| **Rules** | Keywords, request type, user tier, input length, source application | Simple and predictable; limited nuance |
| **Intent classifier** | A small model labels the request type (billing, coding, chit-chat) | Needs labeled examples; fast |
| **Difficulty estimate** | Predict whether a cheap model will be good enough | Hard but valuable |
| **Cascade (try cheap first)** | Run the small model, check confidence or validity, escalate on failure | Saves cost when most requests are easy; adds latency when escalating |
| **Learned router** | A model trained on past outcomes to pick the best option | Needs data and monitoring; can drift |
| **Policy and data sensitivity** | Route by data classification or tenant | Compliance-driven |

### Worked example: blended cost

Suppose a small model costs 1 unit per million tokens and a large one 10 units, and the router sends 70% of requests to the small model and 30% to the large model (equal token counts for simplicity).

- Blended cost = 0.7 × 1 + 0.3 × 10 = **3.7 units**, versus 10 units for sending everything to the large model: a **63% saving**.
- The risk: if 10% of the hard requests are wrongly sent to the small model, 0.3 × 0.1 = **3% of all requests** get a model that may be too weak. Measure quality **per route** and watch the misrouted slice, not just the overall average.

(Illustrative figures. The router's own cost and latency also count.)

### Router pitfalls

- **Misrouting** hard requests to weak models.
- **Router drift** as traffic changes ([Drift Detection](ch10_2_3_drift_detection.md)).
- **Added latency** from classification or cascades.
- **Inconsistent behavior** between models (different tone, format), which users notice.
- **Evaluation complexity:** each route needs its own tests, plus end-to-end tests.

## Fallbacks and resilience

| Mechanism | Purpose |
|-----------|---------|
| **Retries with backoff** | Survive transient errors |
| **Provider failover** | Switch to a backup model or provider on errors or timeouts |
| **Circuit breaker** | Stop calling a failing dependency for a while |
| **Timeouts** | Bound the wait |
| **Degraded mode** | Return a cached or simpler answer when everything else fails |

Backup models may behave differently, so test the fallback path with your evaluation set, not only that it "responds".

## The model gateway

A **gateway** is a single access point between your applications and all model providers (hosted and self-hosted). Instead of every service embedding provider SDKs and keys, they call the gateway.

```
apps -> [model gateway] -> provider A | provider B | self-hosted models
          auth, keys, quotas, logging, routing, caching, guardrails, cost tracking
```

### What a gateway provides

| Function | Benefit |
|----------|---------|
| **Unified interface** | One API format for many models; switching or adding a model needs no application change |
| **Centralized credentials** | Keys live in one controlled place, not scattered in code; rotate in one spot |
| **Access control and quotas** | Per-team or per-user permissions, rate limits, and budgets |
| **Cost tracking** | Usage and spend by team, feature, and model |
| **Logging and tracing** | Consistent records of requests for debugging and audit ([Logs and Traces](ch10_2_2_logs_and_traces.md)) |
| **Routing and fallback** | The router and failover live here |
| **Caching and guardrails** | Shared caches and checks applied consistently ([Step 4. Reduce Latency with Caches](ch10_1_4_step_4_reduce_latency_with_caches.md), [Step 2. Put in Guardrails](ch10_1_2_step_2_put_in_guardrails.md)) |
| **Policy enforcement** | Ensure only approved models and approved data paths are used |

### Gateway trade-offs

- **Another hop:** adds a little latency and a component that must be highly available.
- **Single point of failure** if not deployed redundantly.
- **Feature lag:** a unified interface may not expose every provider-specific feature immediately.
- **Build or adopt:** open-source and commercial gateways exist; weigh control and integration against effort.

Because the gateway sees all traffic, it is a sensitive system: secure it, limit what it logs, and apply retention rules ([Day 137: Data protection](../../days/day134_day140/day137.md)).

## Takeaways

- A router sends each request to the best-fit model by rules, classifiers, difficulty estimates, cascades, or policy.
- Blended cost can fall sharply, but quality must be measured per route, including misrouted requests.
- Fallbacks (retries, failover, circuit breakers, timeouts) need testing against quality, not just availability.
- A gateway centralizes credentials, access, quotas, logging, cost tracking, and policy for all model calls.

## Self-check questions

1. Compute the blended cost if 80% of requests go to a model costing 2 units and 20% to one costing 12 units.
2. Why should quality be measured per route?
3. List four things a gateway centralizes.

## Hands-on tie-in with this roadmap

- [Day 124: Model routing & fallbacks](../../days/day120_day126/day124.md): small-versus-large routing, failover, and circuit breakers with outage tests.
- [Day 121: Production architecture](../../days/day120_day126/day121.md): where gateway and router sit in the service.
- [Day 175: System design practice](../../days/day169_day175/day175.md): design an LLM gateway.

Next: [Step 4. Reduce Latency with Caches](ch10_1_4_step_4_reduce_latency_with_caches.md)
