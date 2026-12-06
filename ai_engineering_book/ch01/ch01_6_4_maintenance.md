# 1.3.4 Maintenance

[Book index](../../ai_engineering_book.md) · [Planning overview](ch01_6_planning_ai_applications.md) · Previous: [Milestone Planning](ch01_6_3_milestone_planning.md) · Next: [The AI Engineering Stack](ch01_7_the_ai_engineering_stack.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Plan for the life of the application after launch. AI products change under your feet: models, users, data, costs, and regulations all move.

## What changes over time

| Source of change | Effect | Response |
|------------------|--------|----------|
| **Model updates and deprecations** | Provider retires or modifies a model; behavior shifts | Pin versions where possible; re-run evaluations before switching |
| **New and cheaper models** | Better quality or lower cost becomes available | Keep the model layer swappable; re-benchmark on your own data |
| **Data and user drift** | Inputs differ from what you tested (new products, slang, topics) | Monitor inputs and outputs; refresh the evaluation set |
| **Knowledge changes** | Documents in a retrieval index go stale | Re-index, handle updates and deletions, track freshness |
| **Prompt and code changes** | A small edit regresses another case | Version prompts; run the regression suite on every change |
| **Cost and rate limits** | Usage grows; pricing or quotas change | Track cost per request; use caching, routing, and budgets |
| **Policy and regulation** | New rules on privacy, safety, or disclosure | Review periodically; keep audit logs and documentation |
| **Security threats** | New jailbreak and injection techniques | Re-test defenses; update guardrails |

## Practices that keep an app healthy

- **Abstraction layer.** Call models through a thin interface so a provider or model can be replaced without rewriting the app.
- **Version everything:** prompts, evaluation sets, model identifiers, retrieval configuration.
- **Regression evaluation in CI.** Run the evaluation set on every meaningful change and block regressions.
- **Production monitoring.** Track quality signals, errors, latency, cost, and safety events; sample real traffic for review.
- **User feedback loop.** Make it easy to report bad outputs, and review them regularly.
- **Ownership and runbooks.** Name an owner, define on-call or escalation, and document known failure modes.
- **Scheduled re-evaluation.** Re-check the system against new models and new data on a cadence, not only after incidents.
- **Sunset plan.** Know how to roll back, disable the feature, or retire it.

## Hidden costs to anticipate

- Ongoing human review and labeling.
- Evaluation runs (they use model calls too).
- Reworking prompts after model changes.
- Staying current with a fast-moving ecosystem, so favor principles and thin wrappers over deep coupling to a single tool.

## Takeaways

- Maintenance is a continuous part of the product, not an afterthought.
- Swappable models, versioned assets, regression tests, and monitoring are the core practices.

## Self-check questions

1. Why should the model call sit behind an abstraction layer?
2. What would you monitor to detect input drift?
3. Describe what should happen before you switch to a newer model.

## Hands-on tie-in with this roadmap

- [Day 88: CI evals](../../days/day85_day91/day88.md): run evaluations on every PR and fail on regression.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): score sampled production traffic.
- [Day 165: Observability](../../days/day162_day168/day165.md): tracing, dashboards, alerts, and cost tracking.

Next: [The AI Engineering Stack](ch01_7_the_ai_engineering_stack.md)
