# Day 75: Baseline RAG

[Roadmap](../../README.md) · Previous: [Day 74](day74.md) · Next: [Day 76](day76.md)

**Focus:** Baseline RAG
**Time box:** ~1.5–2 hrs
**Deliverable:** end-to-end RAG answering questions with sources

## Goal

Build the first end-to-end RAG pipeline with citations, then inspect how it behaves.

## Checklist

### Design (~20 min)

- [ ] In `m3-rag/app/README.md`, define the interface: `answer(question) -> {answer, citations[], retrieved[], usage}`.

### Build (~60 min)

- [ ] Create `m3-rag/app/rag.py` using your retriever (top-k, start with k=5) and your `llm_client.py`.
- [ ] Prompt: role, rules (answer only from the context, say you do not know otherwise, cite sources like `[1]`), numbered context passages, and the question inside delimiters.
- [ ] Use structured output with fields `answer`, `citations` (list of passage ids), and `confidence`; validate that every citation id exists among the retrieved passages.
- [ ] Log prompt version/hash, retrieved ids and scores, tokens, and latency.

### Try it (~30 min)

- [ ] Ask 15 questions: 10 answerable, 3 not in the corpus, and 2 with an injection attempt in a document or in the question.
- [ ] Save transcripts and mark each as correct, partly correct, wrong, or unsupported.
- [ ] Write 5 observations about where it fails (retrieval, generation, or citation).

## Definition of Done

- [ ] End-to-end RAG answers with validated citations and logged traces.
- [ ] 15 transcripts annotated with failure types.

## Gotchas

- Do not tune the prompt on these 15 questions; build the eval first (Day 76).

Next: [Day 76: Retrieval eval set](day76.md)
