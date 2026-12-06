# Day 66: Mini project

[Roadmap](../../README.md) · Previous: [Day 65](day65.md) · Next: [Day 67](day67.md)

**Focus:** Mini project
**Time box:** ~3–4 hrs (project day)
**Deliverable:** working CLI with top-5 results and scores

## Goal

Ship a small semantic search tool over your own notes with a CLI, scores, and tests.

## Checklist

### Design (~20 min)

- [ ] Write `m3-rag/semsearch/README.md` with usage, scope, and success criteria (for example, 10 test queries each with a known right note appearing in the top 5).

### Build (~120 min)

- [ ] Create the CLI (`index` and `search` commands) using `argparse` or `typer`.
- [ ] `index`: read Markdown/text from a folder (your `notes/` and `journal/`), chunk by headings or fixed size, embed, and store in your `VectorStore`.
- [ ] `search`: embed the query and print the top 5 with score, file path, line range, and a snippet.
- [ ] Add `--filter` options (source, date) from Day 65 and `--json` output.
- [ ] Make indexing incremental by skipping files whose hash is unchanged.

### Test and measure (~60 min)

- [ ] Unit tests for chunking, hashing, and CLI argument handling with a fake embedder.
- [ ] Create the 10-query check set and report hit@5.
- [ ] Try 5 natural questions you actually have about your notes; record which worked and which failed.
- [ ] Run lint and type checks.

## Definition of Done

- [ ] CLI indexes and searches your notes and prints top-5 results with scores.
- [ ] Tests pass offline; hit@5 recorded on a 10-query set.
- [ ] README documents usage and known limits.

## Gotchas

- Do not index files with secrets; add an ignore list.

Next: [Day 67: Review](day67.md)
