# Day 6: Mini Project

[Roadmap](../../README.md) · Previous: [Day 5](day5.md) · Next: [Day 7](day7.md)

**Focus:** Mini project
**Time box:** ~3–4 hrs (Saturday)
**Deliverable:** working CLI + 3 pytest tests

## Goal

Ship a small, tested, typed command-line tool that loads a CSV, validates each row with pydantic, and prints summary stats. This is the pattern you'll reuse for eval datasets later.

## Requirements

The CLI `uv run python -m m1-foundations.csvtool path/to/file.csv` (or a `__main__.py` entry point of your choice) must:

1. Load a CSV (use the cleaned file from Day 5 or a new small one).
2. Validate every row against a pydantic model.
3. Report valid vs invalid row counts, with the first N validation errors (row number + reason).
4. Print summary stats on valid rows (count, mean/min/max for numeric columns, top values for a categorical column).
5. Exit with a non-zero status code if any rows are invalid (and a `--strict`/`--lenient` flag to control this).

## Checklist

### 1. Design (~20 min)

- [ ] Create `m1-foundations/csvtool/` with `__init__.py`, `models.py`, `loader.py`, `stats.py`, `cli.py`.
- [ ] Write the pydantic row model in `models.py` (use `Literal`, `Field(ge=...)`, optional fields).
- [ ] Sketch the CLI usage and flags in a docstring or `csvtool/README.md`.

### 2. Implement (~90 min)

- [ ] `loader.py`: read the CSV with `pandas` or `csv.DictReader`; yield `(row_number, raw_dict)`. Use `pathlib.Path`; fail clearly on a missing file.
- [ ] Validation function: returns `(valid_rows: list[Model], errors: list[RowError])` where `RowError` is a dataclass with `row`, `field`, `message`.
- [ ] `stats.py`: pure functions computing summary stats from valid rows (pandas OK).
- [ ] `cli.py`: use `argparse` (or `typer` if you prefer) with a clear `--help`.
- [ ] Add type hints everywhere; run `uv run mypy m1-foundations/csvtool`.
- [ ] (Optional) Use an async or concurrent loader only if it makes sense; don't force it.

### 3. Tests (~45 min)

- [ ] Create `m1-foundations/tests/test_csvtool.py` and test fixtures under `tests/fixtures/` (tiny CSV files).
- [ ] Test 1: valid file → all rows valid, stats correct.
- [ ] Test 2: file with bad rows → correct invalid count and error details (row number + field).
- [ ] Test 3: CLI behavior, via `subprocess` or `capsys`: missing file returns a clear error; strict mode exits non-zero.
- [ ] Run `uv run pytest -q` and fix failures.
- [ ] Check coverage quickly: `uv add --dev pytest-cov` then `uv run pytest --cov=m1-foundations/csvtool`.

### 4. Polish (~30 min)

- [ ] Add `csvtool/README.md` with usage and an example output.
- [ ] Run a linter/formatter: `uv add --dev ruff` then `uv run ruff check . && uv run ruff format .`.
- [ ] Manually run the CLI on one valid and one invalid file; paste output in the README.
- [ ] Journal entry.

## Definition of Done

- [ ] CLI runs and prints valid/invalid counts and summary stats.
- [ ] Exit code behavior works as specified.
- [ ] At least 3 pytest tests pass.
- [ ] `mypy` and `ruff` are clean (or known exceptions documented).
- [ ] README with usage and sample output.

## Stretch (optional)

- Add `--output json` to emit stats as JSON.
- Add `--limit-errors N`.

Next: [Day 7: Review](day7.md)
