# 1.4.3 AI Engineering Versus Full-Stack Engineering

[Book index](../../ai_engineering_book.md) · [Stack overview](ch01_7_the_ai_engineering_stack.md) · Previous: [AI Engineering Versus ML Engineering](ch01_7_2_ai_engineering_versus_ml_engineering.md) · Next: [Summary](ch01_8_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

See why software and full-stack engineers are well placed to become AI engineers, and which extra skills they need.

## Why the two are close

AI engineering is product-first and sits mostly in the application layer, where the work looks like ordinary software development: build an API, a user interface, data flows, and deployment. Because models are available as services, a full-stack engineer can call one with a few lines of code and ship a feature.

The same ecosystem trends point the same way: tooling and SDKs for AI applications exist in the common web languages, not only in Python, and application frameworks increasingly offer streaming, chat components, and model-calling helpers.

## What full-stack skills already cover

- **Interfaces:** designing chat, streaming, and feedback UIs; handling partial output and loading states.
- **APIs and backends:** authentication, rate limiting, queues, databases, background jobs.
- **Deployment and operations:** containers, CI/CD, monitoring, rollbacks.
- **Iteration habits:** shipping small, measuring, and refining based on usage.

## What AI engineering adds

| New concern | Why it differs from ordinary software |
|-------------|----------------------------------------|
| **Probabilistic outputs** | The same input can yield different results; tests cannot rely on exact equality. |
| **Evaluation** | Quality is judged with datasets, rubrics, and judges, not only unit tests. |
| **Prompt and context design** | Behavior is shaped with text, examples, and retrieved information. |
| **Cost and latency per request** | Each call has a price and noticeable delay; design must budget for both. |
| **Safety and security** | Prompt injection, data leakage, harmful output, and misuse. |
| **Data work** | Retrieval corpora, chunking, embeddings, and labeled evaluation sets. |
| **Failure handling** | Validate model output, retry or repair it, and fall back gracefully. |

## Skills map for a software engineer moving into AI engineering

1. Learn how models work at a practical level: tokens, context windows, sampling.
2. Learn to call model APIs, stream results, and handle errors and rate limits.
3. Learn structured output and tool calling.
4. Build an evaluation habit: datasets, metrics, regression tests.
5. Learn retrieval and agent patterns when the product needs them.
6. Add observability, cost control, and guardrails.
7. Go deeper into finetuning and inference optimization only when the evidence requires it.

## Takeaways

- Full-stack engineers already own much of the application layer; their gap is mainly evaluation, prompt/context design, and handling non-determinism.
- Software-engineering discipline (testing, observability, iteration) is a strength to apply, not set aside.

## Self-check questions

1. Name three full-stack skills that transfer directly to AI applications.
2. Why can't a normal unit test with exact equality cover most model outputs?
3. Which two new skills would you learn first to ship a safe, useful feature?

## Hands-on tie-in with this roadmap

- [Day 86: API + UI](../../days/day85_day91/day86.md): a streaming service plus a simple user interface.
- [Day 28: Dockerize + CI](../../days/day22_day28/day28.md): packaging and CI with an eval job.
- [Day 169: Deploy](../../days/day169_day175/day169.md): deploy with CI/CD and rollback.

Next: [Summary](ch01_8_summary.md)
