# 6.2.2 Tools

[Book index](../../ai_engineering_book.md) · [Agents](ch06_2_agents.md) · Previous: [Agent Overview](ch06_2_1_agent_overview.md) · Next: [Planning](ch06_2_3_planning.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand what tools are, how the model calls them, how to design them well, and how to keep them safe.

## What a tool is

A **tool** is a function your system exposes to the model so it can do something it cannot do with text alone: look things up, calculate, run code, or change records. The model does not run the tool itself. It **asks** for a call; your code decides whether to run it and returns the result.

## Categories of tools

| Category | Purpose | Examples |
|----------|---------|----------|
| **Knowledge augmentation (read)** | Get information the model lacks | Document retrieval, web search, database queries, API lookups |
| **Capability extension** | Do what language models do poorly | Calculator, code interpreter, unit conversion, date arithmetic, translation, image generation |
| **Write actions (act)** | Change the world | Send a message, create a ticket, update a record, make a purchase, deploy |

Risk rises from read to write. Write tools deserve the strongest safeguards.

## How tool calling works

```
1. You describe the available tools to the model (name, description, parameters).
2. The model replies with a structured request: "call tool X with arguments {...}".
3. Your code validates the request and runs the tool (or refuses).
4. You send the result back to the model.
5. The model continues: calls another tool or writes the final answer.
```

Some models can request several tool calls at once (parallel calls). The exact message fields and names differ by provider; check current documentation.

### A generic tool description

```json
{
  "name": "get_order_status",
  "description": "Look up the shipping status of one order. Use when the user asks where an order is. Does not change anything.",
  "parameters": {
    "type": "object",
    "properties": {
      "order_id": {"type": "string", "description": "The order number, for example 'A-10293'."}
    },
    "required": ["order_id"]
  }
}
```

The model sees only this description, so it must carry the tool's purpose, inputs, and limits.

## Designing good tools

1. **Clear, specific names** that reflect the action (`get_order_status`, not `process`).
2. **Precise descriptions:** what it does, when to use it, when not to, and side effects.
3. **Strict parameter schemas:** types, enumerations, required fields, formats, and examples. Validate arguments in code; never trust the model's output.
4. **Few, distinct tools.** Many overlapping tools confuse the model. Merge or remove duplicates.
5. **Focused outputs:** return the information the model needs, in compact form. Large raw outputs waste context.
6. **Helpful error messages** that say what went wrong and how to fix the call, so the model can recover.
7. **Idempotency:** make repeated calls safe, since models and retries may call twice. Use idempotency keys for writes.
8. **Natural to the model:** prefer string or simple structured inputs over elaborate formats.
9. **Test tools in isolation** and with the model (does it choose the right tool and arguments?).

## Safety and permissions

- **Least privilege:** each tool gets only the access it needs; prefer **read-only** wherever possible.
- **Separate read and write tools,** and require **confirmation or approval** for risky writes, with a clear preview.
- **Check authorization in code** for the current user; never rely on the model to check.
- **Validate and sanitize arguments** (SQL, file paths, shell commands, URLs) to prevent misuse.
- **Sandbox** code execution and file access, with resource and network limits.
- **Limit rate, cost, and steps** per tool and per task.
- **Treat tool outputs as untrusted:** a web page or email returned by a tool can contain instructions meant to hijack the agent (see [Jailbreaking and Prompt Injection](../ch05/ch05_3_2_jailbreaking_and_prompt_injection.md)).
- **Log every call** with arguments and results for audit and debugging.

## Standard interfaces: MCP

Writing custom integrations for every tool and every application is repetitive. The **Model Context Protocol (MCP)** is an open standard for exposing tools, data resources, and prompts to AI applications through servers that clients can connect to. It lets one tool implementation work across several clients. Evaluate third-party servers with the same security care you would apply to any dependency, since they run with the access you give them.

## Choosing and managing the tool set

- Give the agent **only the tools the task needs**; more tools mean more confusion and more risk.
- For large inventories, **retrieve** the relevant tool descriptions per request instead of listing all.
- **Version tool schemas** and test the agent after changes, as with prompts (see [Organize and Version Prompts](../ch05/ch05_2_7_organize_and_version_prompts.md)).

## Evaluating tool use

Check for each request: was the **right tool** chosen, with **valid arguments**, at the **right time**, and was the result **used correctly**? See [Agent Failure Modes and Evaluation](ch06_2_4_agent_failure_modes_and_evaluation.md).

## Takeaways

- Tools turn a model into something that can read, compute, and act; your code runs them and enforces permissions.
- Good tools have clear names, tight schemas, compact outputs, helpful errors, and idempotency.
- Safety rests on least privilege, validation, approval for risky actions, sandboxing, and treating outputs as untrusted.

## Self-check questions

1. Name the three tool categories and the riskiest one.
2. Why validate tool arguments in code even if the model usually gets them right?
3. Give three properties of a well-designed tool.
4. What risk does a web-fetch tool introduce?

## Hands-on tie-in with this roadmap

- [Day 93: Tool design](../../days/day92_day98/day93.md): names, schemas, descriptions, error messages, and idempotency.
- [Day 100: MCP concepts](../../days/day99_day105/day100.md) and [Day 101: Build an MCP server](../../days/day99_day105/day101.md): expose your own tools.
- [Day 102: Use MCP in an agent](../../days/day99_day105/day102.md): connect a client to your server and a third-party one.
- [Day 103: Code & computer tools](../../days/day99_day105/day103.md): sandboxed code execution, file tools, and browser tools.

Next: [Planning](ch06_2_3_planning.md)
