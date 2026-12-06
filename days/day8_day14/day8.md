# Day 8: How LLMs Work (Intro)

[Roadmap](../../README.md) · Previous: [Day 7](../day1_day7/day7.md) · Next: [Day 9](day9.md)

**Focus:** How LLMs work (intro)
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/llm-basics.md` (1 page, in your own words)

## Goal

Build an accurate mental model of what an LLM is and what the knobs do, so API behavior in Days 9–13 isn't magic.

## Checklist

### 1. Read/watch (~45 min)

- [ ] Watch or read one intro to LLMs (e.g., Karpathy's *Intro to Large Language Models*, or the Hugging Face *LLM Course* intro chapter).
- [ ] Skim the "messages", "system prompt", and "sampling parameters" sections of the Anthropic and OpenAI API docs (check the current docs; names change).
- [ ] While reading, jot down answers to the questions in section 2.

### 2. Questions you must be able to answer (~30 min)

Answer each in 1–3 sentences in `notes/llm-basics.md`:

- [ ] What is a token? Why not characters or words?
- [ ] What does an LLM actually predict at each step?
- [ ] What is the context window? What happens when you exceed it?
- [ ] What are input vs output tokens, and why are they priced differently?
- [ ] What does `temperature` do? What about `top_p`? When would you set temperature to 0?
- [ ] Why can the same prompt produce different outputs, and why can temperature 0 still vary slightly?
- [ ] What are the `system`, `user`, and `assistant` roles for?
- [ ] Why do models hallucinate? Name one mitigation.
- [ ] The model has no memory between calls. What does that imply for chat apps?
- [ ] Training vs inference: what happens at each?

### 3. Hands-on demo (~20 min)

- [ ] In a notebook or playground (provider console or an approved internal tool), send the same prompt 3 times at temperature 0 and 3 times at temperature 1. Paste the 6 outputs in `notes/llm-basics.md` under "Experiment".
- [ ] Write 2 sentences on what you observed.

### 4. Write the one-pager (~15 min)

- [ ] Structure `notes/llm-basics.md`: Tokens · Context window · Sampling (temperature/top-p) · Roles · Limits (hallucination, no memory, knowledge cutoff) · Experiment.
- [ ] Keep it to about one page, in your own words (no copy-paste).
- [ ] Add a "Still confused about" list (3 items) to revisit later.
- [ ] Journal entry.

## Definition of Done

- [ ] `notes/llm-basics.md` covers all 6 sections and the 10 questions.
- [ ] Temperature experiment recorded with your observation.
- [ ] You can explain to a colleague, in under 2 minutes, what happens when you send a prompt.

Next: [Day 9: First API call](day9.md)
