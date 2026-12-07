# 10.2.2 Logs and Traces

[Book index](../../ai_engineering_book.md) · [Monitoring and observability](ch10_2_monitoring_and_observability.md) · Previous: [Metrics](ch10_2_1_metrics.md) · Next: [Drift Detection](ch10_2_3_drift_detection.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Record enough about each request to debug any failure, while treating the logs themselves as sensitive data.

Figures are illustrative arithmetic.

## Logs versus traces

| | Log | Trace |
|--|-----|-------|
| What | A timestamped record of an event | The connected path of one request through all components |
| Granularity | One event | A tree of **spans**, each with start, duration, inputs, outputs, and status |
| Best for | Details and audit | Seeing where time went and which step failed |

A trace is made of **spans** (one per step: guardrail check, retrieval, model call, tool call) linked by a shared **trace ID**, with parent and child relationships showing nesting.

## Why this matters more for AI

In ordinary software, a stack trace points at the bug. In an AI system the "bug" may be a bad retrieved passage, a prompt change, a tool returning odd data, or a model quirk, and none throws an error. Without a record of **exactly what each component saw and produced**, you cannot reproduce or explain a bad answer.

## What to capture per request

| Item | Why |
|------|-----|
| **Request ID, trace ID, session ID, user or tenant ID** (pseudonymous where possible) | Correlate everything |
| **Timestamps and per-step durations** | Find latency sources |
| **Versions**: application, prompt template, model and provider, retrieval index, guardrail rules | Explain behavior changes ([Organize and Version Prompts](../ch05/ch05_2_7_organize_and_version_prompts.md)) |
| **Final prompt sent** (after assembly) and **model parameters** (temperature and others) | Reproduce the call |
| **Retrieved passages with IDs and scores** | Debug retrieval vs generation |
| **Model output** (raw and post-processed) | See what was produced versus shown |
| **Token counts and cost** | Usage and spend |
| **Tool calls**: name, arguments, results, errors, duration | Debug agents |
| **Guardrail decisions** | Understand blocks and misses |
| **Cache hits and misses**, route chosen, fallback used | Understand pipeline paths |
| **Errors and retries** | Reliability |
| **User feedback events** linked to the request | Connect outcomes to causes ([User Feedback](ch10_4_user_feedback.md)) |

### Worked example: where did the time go?

One traced request: retrieval 120 ms, input guardrail 30 ms, model call 1,800 ms, output guardrail 40 ms. Total 1,990 ms. The model call is 1,800 / 1,990 ≈ **90%** of the time, so optimizing retrieval would barely help; shortening the output or choosing a faster model would ([Inference Service Optimization](../ch09/ch09_2_2_inference_service_optimization.md)). (Illustrative figures.)

## Structuring logs

- Use **structured logs** (consistent key-value fields, such as JSON), not free text, so you can filter and aggregate.
- Use **consistent field names** across services.
- Include **log levels** and separate **audit logs** (who did what) from debug logs.
- Keep **large payloads** (full prompts and outputs) in a store with its own access and retention rules, referenced by ID from the main log.

## Tracing tools and standards

Open standards and tools exist for traces and metrics, including OpenTelemetry-style instrumentation and LLM-focused tracing platforms. Check current documentation for supported frameworks and conventions, since they change ([Day 128: Tracing & logging](../../days/day127_day133/day128.md), [Day 118: Observability](../../days/day113_day119/day118.md)).

## Privacy, security, and compliance (essential)

Logs of prompts and outputs may contain personal data, secrets, and confidential business information.

| Practice | Detail |
|----------|--------|
| **Minimize** | Log only what you need for debugging, evaluation, and audit |
| **Redact before storing** | Mask personal data, credentials, and sensitive identifiers; test the redaction ([Day 137: Data protection](../../days/day134_day140/day137.md)) |
| **Consent and notice** | Tell users what is recorded and why; honor opt-outs and applicable regulations |
| **Access control** | Limit who can read raw logs; audit access |
| **Retention limits** | Delete after a defined period; shorter for raw content |
| **Encryption** | In transit and at rest |
| **Separate environments** | Do not copy production logs into development without sanitizing |
| **Training use** | Do not use logged user data for training or evaluation unless policy and consent allow ([Data Acquisition and Annotation](../ch08/ch08_1_4_data_acquisition_and_annotation.md)) |
| **Secrets** | Never log keys or tokens; scrub headers |
| **Log-injection awareness** | User text in logs can be crafted to mislead viewers or tools; treat it as untrusted |

If you use a hosted observability service, check where data is stored and who can access it before sending raw prompts.

## Using traces

- **Debug a bad answer:** open its trace; check retrieved passages, prompt, tool results, and guardrail decisions.
- **Find slow spans** and optimize them.
- **Mine failures:** cluster bad traces (by feedback or judge score) to find recurring causes, and turn them into evaluation cases ([Failure analysis](../../days/day106_day112/day107.md)).
- **Replay:** re-run a logged request against a new prompt or model offline to compare, with sensitive data handled per policy.
- **Audit:** reconstruct who requested what and which actions an agent took.

## Cost of logging

Full prompts and outputs can be large. Control volume with **sampling** (keep all errors and flagged requests, sample the rest), **tiered storage**, and **retention rules**. Logging itself adds latency, so write asynchronously.

## Takeaways

- Traces connect every step of a request; logs record events; AI debugging needs both, with exact prompts, contexts, versions, and decisions.
- Capture versions, retrieved passages, tool calls, guardrail decisions, tokens, and cost per request.
- Treat logs as sensitive data: minimize, redact, control access, limit retention, and respect consent.
- Use traces to find slow spans, mine failures into evaluation cases, and replay changes.

## Self-check questions

1. List eight items to capture for each request.
2. Why are model, prompt, and index versions part of every record?
3. Name four privacy controls for logs.
4. In the example trace, what would you optimize first and why?

## Hands-on tie-in with this roadmap

- [Day 128: Tracing & logging](../../days/day127_day133/day128.md): traces for every LLM call with PII scrubbing.
- [Day 118: Observability](../../days/day113_day119/day118.md): trace every agent run, with tool calls, cost, and latency.
- [Day 139: Governance](../../days/day134_day140/day139.md): versioning and audit logs.

Next: [Drift Detection](ch10_2_3_drift_detection.md)
