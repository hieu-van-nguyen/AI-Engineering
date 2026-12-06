# Day 2: Python Refresh

[Roadmap](../../README.md) · Previous: [Day 1](day1.md) · Next: [Day 3](day3.md)

**Focus:** Python refresh
**Time box:** ~1.5–2 hrs
**Deliverable:** `m1-foundations/py_refresh.py` with typed examples

## Goal

Write modern, typed Python, the style every AI SDK (and pydantic-based structured output) assumes.

## Checklist

### 1. Type hints (~20 min)

- [ ] Read the Python `typing` docs sections on `list[str]`, `dict[str, int]`, `X | None`, `Literal`, `TypedDict`.
- [ ] In `m1-foundations/py_refresh.py`, write 3 functions with full type hints (e.g., `def word_count(text: str) -> dict[str, int]`).
- [ ] Install a checker and run it: `uv add --dev mypy` then `uv run mypy m1-foundations/py_refresh.py` (should pass cleanly).

### 2. Dataclasses (~15 min)

- [ ] Write a `@dataclass(frozen=True)` called `Message` with `role: str` and `content: str`.
- [ ] Add a `Conversation` dataclass holding `list[Message]` using `field(default_factory=list)`.
- [ ] Add a method `add(role, content)` and a method `to_dicts()` returning a list of dicts (the shape chat APIs use).

### 3. pydantic (~30 min)

- [ ] Define `class Ticket(BaseModel)` with `id: int`, `title: str`, `priority: Literal["low","medium","high"]`, `tags: list[str] = []`.
- [ ] Validate good data: `Ticket.model_validate({...})`.
- [ ] Validate bad data (wrong type, missing field, invalid priority) and catch `ValidationError`; print `e.errors()` for each case.
- [ ] Round-trip: `ticket.model_dump_json()` and `Ticket.model_validate_json(...)`.
- [ ] Add one `field_validator` (e.g., title must not be blank).

### 4. pathlib and context managers (~25 min)

- [ ] Use `Path` to: build `data/sample.txt`, create parent dirs (`mkdir(parents=True, exist_ok=True)`), write, read, list `*.txt` with `glob`.
- [ ] Write your own context manager two ways: a class with `__enter__/__exit__`, and with `@contextmanager`. Make it a simple `timer` that prints elapsed seconds.
- [ ] Use `with open(...)` or `Path.read_text()` for all file I/O (no unclosed handles).

### 5. Wrap-up (~10 min)

- [ ] Add `if __name__ == "__main__":` block that runs a demo of each section.
- [ ] Run `uv run python m1-foundations/py_refresh.py` end to end.
- [ ] Fill in `journal/` for the day.

## Definition of Done

- [ ] `py_refresh.py` runs without errors and demonstrates all 5 topics.
- [ ] `mypy` passes on the file.
- [ ] You can explain the difference between a dataclass and a pydantic model (write 2 sentences in your journal: validation, parsing, serialization).

## Stretch (optional)

- Add `pydantic.Field(..., description="...")` to every field and print `Ticket.model_json_schema()`. You'll use this in Week 3 for structured output.

Next: [Day 3: Python async](day3.md)
