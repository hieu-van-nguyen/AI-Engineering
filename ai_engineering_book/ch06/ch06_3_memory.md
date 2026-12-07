# 6.3 Memory

[Book index](../../ai_engineering_book.md) · Previous: [Agent Failure Modes and Evaluation](ch06_2_4_agent_failure_modes_and_evaluation.md) · Next: [Summary](ch06_4_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A model call has **no memory**: it only knows what is in the prompt. Anything that must carry across turns, steps, or sessions has to be **stored by the application and placed back into the context** when needed. Memory makes chat feel continuous, lets agents work across many steps without losing track, and lets applications personalize over time. It is also a source of cost, errors, and privacy risk.

Memory is closely related to RAG: both **select information from a store and add it to the prompt**. Here the store holds the system's own history and learned facts, instead of external documents.

## Three kinds of memory

| Kind | What it is | Capacity | Persistence |
|------|------------|----------|-------------|
| **Internal knowledge** | What the model learned in training (its weights) | Large, general | Fixed until the model changes |
| **Short-term memory** | The current context window: the conversation, recent tool results, a scratchpad | Limited by the window | Lasts for the request or session |
| **Long-term memory** | External storage (database, files, vector index) the system reads and writes | Practically unlimited | Persists across sessions |

Short-term memory is fast and directly visible to the model but small and costly per token. Long-term memory is large and cheap to store but must be **retrieved selectively** to fit in the window (see [Context Length and Context Efficiency](../ch05/ch05_1_4_context_length_and_context_efficiency.md)).

## What to remember

- **Conversation history:** earlier messages and decisions.
- **User profile and preferences:** language, tone, interests, constraints.
- **Facts and decisions:** things the user stated or confirmed.
- **Task state:** goals, plan, completed steps, intermediate results (for agents).
- **Past experiences (episodes):** what was tried, what worked, and what failed, so the agent can reuse lessons.
- **Procedures and rules:** how to do recurring tasks.

Store only what is **useful and permitted**; remembering everything adds noise, cost, and privacy exposure.

## Managing short-term memory

The history grows each turn and eventually exceeds the budget. Options:

| Strategy | How it works | Trade-off |
|----------|--------------|-----------|
| **Sliding window** | Keep the last N turns | Simple; forgets early details |
| **Summarization** | Replace older turns with a running summary | Keeps gist; can lose or distort details |
| **Selective retention** | Keep important messages (decisions, constraints) and drop chit-chat | Needs a rule or model to judge importance |
| **Tool-output trimming** | Shorten or drop large tool results after use | Saves a lot of space in agent loops |
| **Scratchpad / working notes** | Keep a compact structured state (goal, plan, facts) separate from raw history | Clear and compact; must be kept consistent |

Agents that run many steps should **compact their history** automatically, keeping the goal, the current plan, key results, and recent steps.

## Building long-term memory

### Writing
- Decide **when to write:** at the end of a session, after key events, or when a rule fires (for example, the user states a preference).
- Decide **what to write:** extract concise facts or summaries instead of raw transcripts, often by asking the model to propose memory items.
- Add **metadata:** user, timestamp, source, confidence, and category.
- **Deduplicate and merge** with existing memories to avoid contradictions.

### Reading
- **Retrieve** relevant memories for the current request, using embeddings, keywords, filters (user, recency), or structured lookups, as in [Retrieval Algorithms](ch06_1_2_retrieval_algorithms.md).
- Place retrieved memories in the prompt with clear labels, and tell the model they are background notes that may be outdated.

### Structures
- **Plain text snippets or summaries** in a vector index: flexible and easy.
- **Key-value profile** (preferences and settings): precise, easy to update.
- **Structured records or a knowledge graph** for entities and relations: good for reasoning over relationships.
- **Event logs** of episodes, searchable by similarity or time.

### Consolidation and forgetting
- **Reflect and consolidate:** periodically summarize many small memories into fewer, higher-level ones.
- **Expire** stale or low-value items; give users ways to **view, edit, and delete** memories.
- Resolve **conflicts**: newer or user-confirmed facts override older ones, and are marked with dates.

## Risks and how to handle them

| Risk | Mitigation |
|------|------------|
| **Privacy:** storing personal data | Collect minimally, get consent where needed, set retention limits, allow deletion, follow policy |
| **Cross-user leakage** | Isolate memory per user or tenant; filter by user in every query (see [Information Extraction](../ch05/ch05_3_3_information_extraction.md)) |
| **Memory poisoning:** malicious content saved as a "fact" and reused later | Treat content from tools and documents as untrusted; do not auto-save instructions from untrusted sources; review or validate writes |
| **Stale or wrong memories** | Timestamps, confidence, user correction, and verification before relying on them |
| **Irrelevant retrieval adding noise** | Limit the number of memories; rank by relevance and recency; measure usefulness |
| **Cost and latency** | Cache, limit retrieval, and keep memory items short |
| **Creepiness or overpersonalization** | Use memory in ways users expect and can control |

## Evaluating memory

- **Recall:** after a session, does the system remember the facts it should (and use them)?
- **Relevance:** does retrieval return useful memories and avoid distracting ones?
- **Accuracy and freshness:** are remembered facts correct and current? Does it handle updates and contradictions?
- **Forgetting and deletion:** are deleted items really gone from the store and from derived summaries?
- **Isolation:** do canary facts from one user ever appear for another?
- **Impact:** does memory improve task success, satisfaction, or efficiency enough to justify its cost?

Build multi-session test scripts: tell the system something in session one, change it in session two, and check behavior in session three.

## Takeaways

- Models have no built-in memory: short-term memory is the context window; long-term memory is external storage you retrieve from.
- Manage context growth with windows, summaries, selective retention, and compaction; write concise, deduplicated long-term memories with metadata.
- Handle privacy, isolation, poisoning, and staleness explicitly, and test across sessions.

## Self-check questions

1. Name the three kinds of memory and how they differ in capacity and persistence.
2. Give two strategies to keep a long conversation within the context budget.
3. What is memory poisoning and how can you reduce it?
4. How would you test that memory works across sessions?

## Hands-on tie-in with this roadmap

- [Day 95: Context management](../../days/day92_day98/day95.md): budgeting, truncation, summarization, and compaction.
- [Day 96: Memory](../../days/day92_day98/day96.md): short-term versus long-term memory and a persistent memory store.

Next: [Summary](ch06_4_summary.md)
