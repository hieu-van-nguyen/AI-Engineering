# 4.2.2 Model Build Versus Buy

[Book index](../../ai_engineering_book.md) · [Model selection](ch04_2_model_selection.md) · Previous: [Model Selection Workflow](ch04_2_1_model_selection_workflow.md) · Next: [Navigating Public Benchmarks](ch04_2_3_navigating_public_benchmarks.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Choose between using a model through someone else's API, running an open model yourself, or training your own.

## The options

| Option | What it means | Typical fit |
|--------|---------------|-------------|
| **Buy: model API** | Call a model hosted by a provider and pay by usage | Fastest start; small teams; variable or low volume |
| **Host an open model: self-host or managed hosting** | Run open-weight models on your own hardware or a hosting service | Control, privacy, customization, high steady volume |
| **Build: train from scratch** | Pretrain your own model | Rare; very large data, budget, and a strong reason |

Open models can also be consumed through third-party inference services, which sit between the first two options: you do not manage servers, but you choose the model.

**Open weights are not necessarily open source.** Some releases share the model weights under licenses that restrict commercial use, large-scale use, or certain applications. Read the license, and have it reviewed where needed.

## Factors to weigh

### 1. Data privacy and compliance
Sending data to a provider may be disallowed or restricted by policy, contract, or regulation. Check retention and training-use terms, and whether private deployment options exist. Self-hosting keeps data inside your environment.

### 2. Performance on your task
Use your own evaluation set. Some tasks are well served by smaller open models, especially after finetuning; others need the strongest hosted models. The gap between the two groups changes over time, so re-check.

### 3. Functionality and features
Does the model offer what your design needs: function calling, structured output, long context, multimodal input, finetuning, batch processing, guardrails, caching? Hosted APIs often bundle these; with self-hosting you assemble them.

### 4. Control and customization
Self-hosting allows finetuning, inspecting behavior at lower levels, controlling versions, and optimizing inference. APIs offer less control but less work.

### 5. Cost
- **API:** pay per token, low fixed cost, scales with usage. Costs can grow quickly at high volume.
- **Self-hosting:** hardware or rented compute, engineering, and operations; cheaper per request only at high, steady utilization.
- Compare **total cost of ownership**, including the people who will run it, on your expected volume. Avoid comparing a per-token price against raw hardware price alone.

### 6. Reliability, scale, and operations
APIs come with rate limits, outages, and provider-controlled changes. Self-hosting brings capacity planning, GPU scheduling, monitoring, and on-call duties.

### 7. Stability and lifecycle
Providers deprecate and update models, which can change behavior. Self-hosted models are fixed until you change them, but you also forgo improvements unless you upgrade.

### 8. Vendor dependence and lock-in
Heavy use of provider-specific features can make switching expensive. Use a thin abstraction layer and keep prompts and evaluations portable.

### 9. Latency and deployment location
Edge or on-device use, strict latency budgets, or offline operation may require self-hosting or small models.

### 10. Team skills and time to market
Does the team have the infrastructure experience to run models? An API often wins when speed matters.

## A quick comparison

| Aspect | Model API | Self-hosted open model |
|--------|-----------|------------------------|
| Time to start | Fast | Slower |
| Data stays in your environment | Depends on terms | Yes |
| Customization | Limited to what the provider offers | High |
| Cost shape | Pay as you go | Fixed infrastructure plus operations |
| Operations burden | Low | High |
| Access to newest frontier models | Usually first | Depends on open releases |
| Lock-in risk | Higher | Lower |

## A common path

1. Prototype and launch with a **hosted API** to learn what users need.
2. Measure real usage, quality, and cost.
3. Reconsider **self-hosting or a smaller finetuned model** if volume, privacy, latency, or cost demands it.
4. Keep both options open through an abstraction layer and a ready evaluation set.

## Takeaways

- Decide using privacy, performance on your data, features, control, total cost, operations, and lock-in.
- Start with the option that gets you learning fastest, and revisit as volume and needs grow.
- Read licenses carefully; open weights can still carry restrictions.

## Self-check questions

1. List four factors in the build-versus-buy decision.
2. Why compare total cost of ownership instead of per-token price?
3. How can an abstraction layer reduce lock-in?

## Hands-on tie-in with this roadmap

- [Day 57: Local inference](../../days/day57_day63/day57.md): run a small open model locally and compare it with an API on latency and quality.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): throughput versus latency for self-hosted serving.

Next: [Navigating Public Benchmarks](ch04_2_3_navigating_public_benchmarks.md)
