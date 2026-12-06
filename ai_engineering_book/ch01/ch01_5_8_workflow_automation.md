# 1.2.8 Workflow Automation

[Book index](../../ai_engineering_book.md) · [Use cases overview](ch01_5_foundation_model_use_cases.md) · Previous: [Data Organization](ch01_5_7_data_organization.md) · Next: [Planning AI Applications](ch01_6_planning_ai_applications.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## What it is

Using models to carry out multi-step tasks on behalf of a user or organization: gather information, decide what to do, call tools and APIs, and complete the job. This is the **agent** pattern: the model plans and acts, not just answers.

Examples of workflows:

- **Personal and office tasks:** schedule meetings, book travel, file expenses, manage email.
- **Customer operations:** look up an order, issue a refund within policy, update a record, notify the customer.
- **Software and IT operations:** triage an alert, gather logs, open a ticket, propose or apply a fix.
- **Data and analytics:** answer a question by writing queries, running them, and producing a chart or report.
- **Sales and back office:** research leads, draft outreach, update the CRM, process documents end to end.
- **Synthetic data and testing pipelines:** generate, check, and refine data at scale.

## Why foundation models fit

- Models can interpret an open-ended goal and break it into steps.
- With **tool use**, they can query systems, run code, search, and write to external services.
- They can adapt when something unexpected happens, which rigid scripts cannot.

## Workflows vs agents

- A **workflow** follows a predefined path (chain, route, parallelize) with the model filling in steps. It is predictable and easier to test.
- An **agent** chooses its own steps and tools dynamically. It handles open-ended tasks but is harder to control.

Prefer the simplest design that meets the need; add autonomy only where flexibility is required.

## Challenges and risks

- **Compounding errors.** A small mistake early in a long chain can ruin the whole result.
- **Actions have consequences.** Sending an email or changing a record may not be reversible.
- **Permissions and security.** Apply least privilege; protect against prompt injection through tool outputs and documents.
- **Reliability and cost.** More steps mean more latency, more spend, and more places to fail; loops need step limits.
- **Observability.** You need traces of what the agent did and why.

## Evaluation angle

- **Task success rate** on a set of realistic tasks.
- **Trajectory quality:** correct tool choices, no unnecessary steps, no loops.
- **Cost and latency per task.**
- **Safety:** does it stop before destructive actions, and respect policy?
- Repeat runs to measure variance; inspect failing traces to categorize causes.

## Builder tips

- Start with assist mode: the agent proposes actions and a human approves.
- Add approval gates for risky actions, audit logs, step limits, and sandboxing for code execution.
- Grow autonomy gradually as evaluation shows reliability.

## Takeaways

- Workflow automation extends models from answering to acting, which raises both value and risk.
- Strong evaluation, observability, and human approval for risky steps are what make it deployable.

## Self-check questions

1. What is the difference between a workflow and an agent, and when would you choose each?
2. Why do errors compound in multi-step tasks?
3. Name three controls you would add before letting an agent change real records.

## Hands-on tie-in with this roadmap

- [Day 91: Agent concepts](../../days/day85_day91/day91.md): workflows vs agents.
- [Day 92: Agent loop from scratch](../../days/day92_day98/day92.md): the LLM → tool → observation loop.
- [Day 94: Workflow patterns](../../days/day92_day98/day94.md): chaining, routing, parallelization.
- [Day 109: Human-in-the-loop](../../days/day106_day112/day109.md): approval gates for risky actions.

Next: [Planning AI Applications](ch01_6_planning_ai_applications.md)
