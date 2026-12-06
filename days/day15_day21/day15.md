# Day 15: Structured Output

[Roadmap](../../README.md) · Previous: [Day 14](../day8_day14/day14.md) · Next: [Day 16](day16.md)

**Focus:** Structured output
**Time box:** ~1.5–2 hrs
**Deliverable:** extractor that turns emails into typed objects

## Goal

Turn free-text emails into validated, typed Python objects, the foundation of every reliable LLM pipeline.

## Notes before you start

- Provider features for structured output differ (JSON mode, schema-constrained decoding, tool-based extraction). Check the current docs for the option available on your provider; don't copy call signatures from old tutorials.
- Use **synthetic** emails only. No real customer or company data in external APIs.
- Build on your `llm_client.py` from Day 13.

## Checklist

### 1. Read (~20 min)

- [ ] Read your provider's docs on structured output / JSON mode. Note in `notes/structured-output.md`: what is guaranteed (valid JSON? schema match?) and what is not (correct values).
- [ ] Re-read your Day 2 pydantic notes: `model_json_schema()`, `model_validate_json()`, `Field(description=...)`.

### 2. Define the schema (~20 min)

- [ ] Create `m1-foundations/extractor/schema.py` with a pydantic model `EmailInfo`, for example:
  - `sender_name: str | None`
  - `intent: Literal["question", "complaint", "request", "feedback", "other"]`
  - `urgency: Literal["low", "medium", "high"]`
  - `due_date: date | None`
  - `action_items: list[str]`
  - `summary: str` (max ~200 chars)
- [ ] Add `Field(description=...)` to every field; descriptions are part of the prompt.
- [ ] Print `EmailInfo.model_json_schema()` and read it.

### 3. Sample data (~15 min)

- [ ] Write 10 synthetic emails in `m1-foundations/extractor/emails/` (one file each or a `.jsonl`): include a clear one, a vague one, one with a date in relative form ("by next Friday"), one with no action items, one with multiple requests.
- [ ] Save a hand-written expected `EmailInfo` JSON for at least 5 of them (reused on Day 16).

### 4. Build the extractor (~40 min)

- [ ] Create `extractor/extract.py` with `extract_email_info(email_text: str) -> EmailInfo`.
- [ ] Prompt: role, rules (use `null` when unknown; do not guess), the schema, and the email wrapped in delimiters.
- [ ] Use your provider's structured-output mechanism with `EmailInfo`'s schema. Set temperature to 0.
- [ ] Parse with `EmailInfo.model_validate_json(...)`.
- [ ] CLI: `uv run python -m m1-foundations.extractor.extract emails/e01.txt` prints the typed object.

### 5. Try it and inspect (~15 min)

- [ ] Run all 10 emails. Record how many parse and validate on the first try.
- [ ] Compare against your 5 expected answers by eye; note field-level mistakes.
- [ ] Journal entry.

## Definition of Done

- [ ] `EmailInfo` schema with descriptions exists.
- [ ] Extractor returns a validated `EmailInfo` for the sample emails.
- [ ] Parse/validation success count recorded (e.g., "9/10 valid on first try").
- [ ] You can explain the difference between "valid JSON", "matches the schema", and "correct values".

## Gotchas

- Schema-valid output can still be wrong. Day 16 adds retries and metrics; Week 4 adds real evals.
- Never put secrets or real personal data in sample emails.

Next: [Day 16: Failure handling](day16.md)
