# 10.1 AI Engineering Architecture

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 9 Summary](../ch09/ch09_3_summary.md) · Next: [Step 1. Enhance Context](ch10_1_1_step_1_enhance_context.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A production AI application is rarely "a prompt and a model". It is a **system** that grows in stages as problems appear. A sensible way to build one is to start with the simplest possible design and add one component at a time, each added only when evidence shows you need it. Every component brings benefits and costs: more capability, but more complexity, more latency, more failure modes, and more things to evaluate and monitor.

## Start simple

```
User query -> Model API -> Response
```

This baseline is enough to prove value and to collect your first evaluation data ([Planning AI Applications](../ch01/ch01_6_planning_ai_applications.md)). From here, add components in response to real failures, not because an architecture diagram looks impressive.

## Five steps of growth

| Step | Component | Problem it addresses |
|------|-----------|----------------------|
| 1 | [Enhance context](ch10_1_1_step_1_enhance_context.md) | The model lacks the information or tools it needs |
| 2 | [Guardrails](ch10_1_2_step_2_put_in_guardrails.md) | Unsafe inputs, leaks, and bad outputs |
| 3 | [Model router and gateway](ch10_1_3_step_3_add_model_router_and_gateway.md) | Many models and providers, cost control, access management |
| 4 | [Caches](ch10_1_4_step_4_reduce_latency_with_caches.md) | Latency and cost of repeated work |
| 5 | [Agent patterns](ch10_1_5_step_5_add_agent_patterns.md) | Tasks that need loops, tools, and write actions |

The order is a common path, not a law: a team with a safety-critical use case may add guardrails first, and a team with huge volume may add caching early.

## The full picture

```
                    +---------- gateway: auth, quotas, logging, routing ----------+
                    |                                                             |
User -> input guardrails -> context construction (retrieval, tools, memory)
                                 -> router -> model(s) -> output guardrails -> response
                                         ^         |
                                         |   caches (exact, semantic, prompt/prefix)
                                         +-- agent loop: plan, act, observe (writes gated)
All of it -> logs, traces, metrics -> monitoring, evaluation, feedback -> improvements
```

The rest of the chapter adds the cross-cutting layers that wrap this pipeline: [Monitoring and Observability](ch10_2_monitoring_and_observability.md), [AI Pipeline Orchestration](ch10_3_ai_pipeline_orchestration.md), and [User Feedback](ch10_4_user_feedback.md).

## Design principles

1. **Add components for evidence-based reasons.** Each one should fix a measured failure.
2. **Evaluate every component and the whole** ([Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md)).
3. **Make each component observable.** If you cannot see it in traces and metrics, you cannot debug it.
4. **Keep components replaceable**: models, vector stores, and providers change quickly, so avoid hard-wiring them.
5. **Budget latency and cost per component** and check the sum against your targets ([Cost and Latency](../ch04/ch04_1_4_cost_and_latency.md)).
6. **Fail safe**: define fallbacks, timeouts, and degraded modes.
7. **Protect data** at every boundary: what leaves your environment, what is logged, what is cached.

## Build, buy, and compose

Many pieces (gateways, guardrail services, tracing, orchestration, vector stores) exist as open-source projects and commercial services. Decide per component whether to build or adopt, using the same criteria as for models: control, privacy, cost, time, and integration effort ([Model Build Versus Buy](../ch04/ch04_2_2_model_build_versus_buy.md)).

## Self-check questions

1. Why start from the simplest pipeline and add components later?
2. For each of the five steps, name the problem that would make you add it.
3. What costs does every added component bring?

## Hands-on tie-in with this roadmap

- [Day 121: Production architecture](../../days/day120_day126/day121.md): gateway, queues, workers, caches, model routing, and fallbacks in one diagram.
- [Day 175: System design practice](../../days/day169_day175/day175.md): written designs for an enterprise RAG, a support agent, and an LLM gateway.

Next: [Step 1. Enhance Context](ch10_1_1_step_1_enhance_context.md)
