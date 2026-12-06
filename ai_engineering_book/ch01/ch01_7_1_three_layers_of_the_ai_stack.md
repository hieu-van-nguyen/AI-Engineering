# 1.4.1 Three Layers of the AI Stack

[Book index](../../ai_engineering_book.md) · [Stack overview](ch01_7_the_ai_engineering_stack.md) · Previous: [The AI Engineering Stack](ch01_7_the_ai_engineering_stack.md) · Next: [AI Engineering Versus ML Engineering](ch01_7_2_ai_engineering_versus_ml_engineering.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the three layers of an AI application stack and what lives in each.

## The layers (bottom to top)

```
+--------------------------------------------------+
| Application development                          |  prompts, context, evaluation, interface
+--------------------------------------------------+
| Model development                                |  training, finetuning, datasets, inference optimization
+--------------------------------------------------+
| Infrastructure                                   |  serving, compute, data, monitoring
+--------------------------------------------------+
```

### 1. Infrastructure

The foundation for everything above it.

- **Serving:** running models and exposing them through an API reliably.
- **Compute management:** GPUs and other accelerators, scheduling, scaling, cost control.
- **Data management:** storage, vector stores, pipelines that feed models and applications.
- **Monitoring and observability:** logs, traces, metrics, alerts.

This layer is largely the same discipline as other software infrastructure, with extra concern for expensive hardware and large artifacts.

### 2. Model development

Work on the model itself.

- **Modeling and training:** architecture choice, pretraining, and post-training (instruction tuning, preference tuning).
- **Finetuning:** adapting an existing model to a domain or task.
- **Dataset engineering:** collecting, cleaning, labeling, and synthesizing data.
- **Inference optimization:** making models faster and cheaper through techniques such as quantization, batching, and caching.
- **Evaluation:** measuring model quality (it also appears in the application layer).

Fewer teams do this layer from scratch, because training large models is costly. Many teams touch it lightly through finetuning and optimization.

### 3. Application development

Work to turn a model into a product, typically using models that others built.

- **Evaluation:** judging whether the system is good enough, with rubrics, test sets, and automated judges.
- **Prompt engineering and context construction:** instructions, examples, retrieval, memory, and tools.
- **AI interface:** the chat window, plugin, API, or embedded feature users actually touch.

This is the layer that grew fastest with models offered as a service, and where most AI engineers work.

## Where the effort goes for a typical team

| Layer | Typical share of attention for an application team |
|-------|-----------------------------------------------------|
| Application development | Highest |
| Model development | Selective: finetuning, optimization when justified |
| Infrastructure | Mostly consumed from cloud or provider platforms |

Larger organizations and model providers invest much more in the lower layers.

## Reading across layers

Real decisions cross layers. For example, cutting cost might involve a smaller model (model layer), caching (infrastructure), and shorter prompts (application layer). Keep the whole stack in mind when diagnosing problems.

## Takeaways

- Three layers: infrastructure, model development, application development.
- Application builders focus on the top layer and rent the lower ones.
- Evaluation shows up in more than one layer and is a through-line of the craft.

## Self-check questions

1. Place these in layers: prompt design, GPU scheduling, quantization, chat UI, vector store.
2. Why do few teams do full model development from scratch?
3. Give an example of a decision that spans two layers.

## Hands-on tie-in with this roadmap

- [Day 118: Observability](../../days/day113_day119/day118.md): tracing agents and LLM calls.
- [Day 126: Containers & Kubernetes](../../days/day120_day126/day126.md): serving and deployment basics.
- [Day 53: Model families](../../days/day50_day56/day53.md): the model layer at a glance.

Next: [AI Engineering Versus ML Engineering](ch01_7_2_ai_engineering_versus_ml_engineering.md)
