# Day 19: Prompt Management

[Roadmap](../../README.md) · Previous: [Day 18](day18.md) · Next: [Day 20](day20.md)

**Focus:** Prompt management
**Time box:** ~1.5–2 hrs
**Deliverable:** `prompts/` directory with versions and a loader

## Goal

Move prompts out of code into versioned, testable files, and learn the basics of prompt injection so you design with untrusted input in mind.

## Checklist

### 1. Concepts (~20 min)

- [ ] In `notes/prompt-management.md`, write down why prompts shouldn't be inline strings (review in PRs, versioning, A/B tests, non-engineer edits, reproducibility).
- [ ] Read the OWASP Top 10 for LLM Applications entry on prompt injection. Summarize direct vs indirect injection in 3 sentences.

### 2. Prompt directory (~25 min)

Create `m1-foundations/prompts/`:

- [ ] Structure: `prompts/<task>/v1.j2`, `v2.j2` (e.g., `email_extract/`, `tool_assistant/`).
- [ ] Each template has a small header/metadata block (name, version, description, variables, last-changed note), for example as YAML front matter.
- [ ] Move the Day 15 extraction prompt and the Day 17/18 system prompt into files; create a `v2` of one with a deliberate improvement.
- [ ] Install Jinja: `uv add jinja2`.

### 3. Loader (~40 min)

Create `m1-foundations/prompts/loader.py`:

- [ ] `load_prompt(task, version="latest")` returns a typed object with `text`, `version`, and `variables`.
- [ ] Render with Jinja using `StrictUndefined` so a missing variable raises an error instead of silently printing nothing.
- [ ] Use an autoescape-safe approach for untrusted values; render user input as data inside delimiters, never as template code.
- [ ] Compute a short content hash of each prompt so you can log which exact prompt produced an output.
- [ ] Unit tests: renders correctly, missing variable raises, unknown version raises, hash changes when the file changes.
- [ ] Update the extractor and tool assistant to load prompts via the loader and log the prompt name, version, and hash on every call.

### 4. Prompt injection exercise (~25 min)

- [ ] Write 6 injection attempts in `m1-foundations/prompts/injection_cases.md`: direct ("ignore previous instructions"), role-play, an email body containing instructions, a "document" a tool returns with hidden instructions, delimiter escape (`</email>` in the input), and a request to reveal the system prompt.
- [ ] Run them against your extractor and tool assistant; record whether each succeeded.
- [ ] Apply 2 mitigations (e.g., clearly delimit untrusted data, state that data is not instructions, validate output against schema, restrict tools) and re-run.
- [ ] Note in `notes/prompt-management.md`: what worked, what didn't, and why prompt-only defenses aren't sufficient on their own.

### 5. Wrap-up (~10 min)

- [ ] Journal entry.

## Definition of Done

- [ ] `prompts/` directory with at least 2 tasks and at least one task having 2 versions.
- [ ] Loader with strict rendering, version selection, content hash, and passing tests.
- [ ] Both Week 3 programs load prompts via the loader and log version + hash.
- [ ] 6 injection cases run before/after mitigations, with results noted.

## Gotchas

- Never render untrusted text with Jinja's template engine as the template itself (template injection); pass it as a variable.
- A passing injection test today isn't proof of safety; treat model output as untrusted too.

Next: [Day 20: Testing LLM code](day20.md)
