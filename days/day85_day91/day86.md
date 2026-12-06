# Day 86: API + UI

[Roadmap](../../README.md) · Previous: [Day 85](day85.md) · Next: [Day 87](day87.md)

**Focus:** API + UI
**Time box:** ~2–3 hrs
**Deliverable:** usable RAG app

## Goal

Turn the RAG system into a usable app with a streaming API and a simple UI.

## Checklist

### API (~60 min)

- [ ] Build `m3-rag/app/api.py` with FastAPI: `POST /ask` (streaming via server-sent events), `GET /health`, and `POST /feedback`.
- [ ] Stream tokens, then send a final event with citations and retrieved passage ids.
- [ ] Request validation, request IDs, timeouts, and consistent error format (Day 27 patterns); structured logs without document text.

### UI (~60 min)

- [ ] Build a simple UI with Streamlit, Gradio, or a small React page: question box, streaming answer, expandable citations showing source and passage, and thumbs up/down.
- [ ] Show retrieval scores in a debug panel.

### Tests (~30 min)

- [ ] Offline API tests using fakes for retrieval and generation: normal answer, streaming order, validation errors, and the refusal path.
- [ ] Manual test with 5 questions; record issues.

## Definition of Done

- [ ] Streaming `/ask` endpoint and a UI with citations and feedback buttons.
- [ ] Offline API tests pass.

## Gotchas

- Bind to localhost and add authentication before any sharing (Day 87 covers access).

Next: [Day 87: Security & access](day87.md)
