# Day 68: Document loading

[Roadmap](../../README.md) · Previous: [Day 67](day67.md) · Next: [Day 69](day69.md)

**Focus:** Document loading
**Time box:** ~1.5–2 hrs
**Deliverable:** loader handling 4 file types

## Goal

Load real documents in several formats into clean text with structure preserved.

## Checklist

### Concepts (~25 min)

- [ ] In `notes/loading.md`, explain why parsing quality caps RAG quality: layout, headings, tables, footers, scanned images, and encoding problems.
- [ ] Compare tools by name (Unstructured, Docling, PyMuPDF, BeautifulSoup, python-docx, Markdown parsers) and note licenses and dependencies.

### Build loaders (~65 min)

- [ ] Create `m3-rag/ingest/loaders.py` with a common `Document` model (`text`, `metadata`, `source`, `page`, `section`).
- [ ] Implement loaders for four types: Markdown, HTML, PDF, and DOCX (and tables if you can).
- [ ] For HTML remove navigation and boilerplate; for PDFs keep page numbers; keep headings as structure.
- [ ] Write tests with small fixture files, including a malformed one that fails with a clear error.

### Quality check (~25 min)

- [ ] Print 5 random parsed documents next to the originals and note defects (lost tables, repeated headers, hyphenation).
- [ ] Add basic cleaning (whitespace, hyphenation, repeated headers/footers) and re-check.

## Definition of Done

- [ ] Loader handles four file types with a common document model and tests.
- [ ] Manual quality check notes list defects and fixes.

## Gotchas

- Untrusted files can be malicious; parse them in a sandbox or container and never execute embedded content.
- Check each corpus document's license before storing it.

Next: [Day 69: Chunking strategies](day69.md)
