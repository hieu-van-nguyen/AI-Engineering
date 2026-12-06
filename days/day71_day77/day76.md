# Day 76: Retrieval eval set

[Roadmap](../../README.md) · Previous: [Day 75](day75.md) · Next: [Day 77](day77.md)

**Focus:** Retrieval eval set
**Time box:** ~2 hrs
**Deliverable:** `rag_eval.jsonl`

## Goal

Create a reliable retrieval evaluation set with 50+ question/relevant-document pairs.

## Checklist

### Plan (~15 min)

- [ ] In `m3-rag/evals/README.md`, define the record: `id`, `question`, `relevant_doc_ids` (and optional passage ids), `answer_notes`, `type` (factual, multi-hop, ambiguous, unanswerable), `tags`.

### Generate and label (~75 min)

- [ ] Sample 60+ documents or passages across sources; use an LLM to draft 1–2 questions per passage (with passage text hidden from the retrieval stage).
- [ ] Review every generated question by hand: remove trivial or leading ones, rewrite to sound like real users, and fix the labeled relevant document.
- [ ] Add 10 hand-written hard questions: multi-document, acronym-heavy, vague, and 5 unanswerable ones.
- [ ] Keep a hold-out set of 15 you will not tune on.

### Validate (~30 min)

- [ ] Script `validate_eval.py` checks unique IDs, existing document ids, type distribution, and duplicate questions.
- [ ] Check another person's or your own second pass on 10 items for label agreement.
- [ ] Freeze `rag_eval.jsonl` v1.

## Definition of Done

- [ ] `rag_eval.jsonl` with 50+ reviewed items including unanswerable ones and a hold-out split.
- [ ] Validation script passes; distribution documented.

## Gotchas

- Synthetic questions copy document wording and flatter keyword search; hand-check them.
- Do not edit v1 after freezing; create v2 instead.

Next: [Day 77: Retrieval metrics](day77.md)
