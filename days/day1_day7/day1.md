# Day 1: Setup

[Roadmap](../../README.md) · Next: [Day 2](day2.md)

**Focus:** Setup
**Time box:** ~1.5–2 hrs
**Deliverable:** repo skeleton with `journal/`, `notes/`, `.env.example`, `.gitignore`

## Goal

Have a working Python AI environment, a clean repo structure, and API keys stored safely, so every later day starts with `uv run` and nothing else.

## Checklist

### 1. Python and tooling (~30 min)

- [ ] Check what you have: `python3 --version` (target 3.12+), `git --version`.
- [ ] If Python is older than 3.12, install it from the python.org installer (no `brew`, no `curl | sh`).
- [ ] Install `uv`: `python3 -m pip install --user uv`, then `uv --version`.
  - If your network requires the corporate package mirror, configure pip/uv to use it first (ask your platform team for the index setting; don't paste URLs into this repo).
- [ ] Create the project environment from the repo root: `uv init --bare` then `uv venv --python 3.12`.
- [ ] Activate it: `source .venv/bin/activate`, and confirm `which python` points inside `.venv/`.
- [ ] Install the starter packages: `uv add jupyter pydantic httpx pytest python-dotenv`.
- [ ] Launch Jupyter once to confirm it works: `uv run jupyter lab` (then stop it with Ctrl+C).

### 2. Repo skeleton (~20 min)

- [ ] Create the folders: `mkdir -p journal notes m1-foundations m2-ml-dl m3-rag m4-agents m5-production m6-capstone days`.
- [ ] Add a `.gitkeep` file to each empty folder so Git tracks it.
- [ ] Confirm `.gitignore` ignores `.env`, `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`. Add any that are missing.
- [ ] Create `.env.example` with placeholder names only:
  ```
  ANTHROPIC_API_KEY=
  OPENAI_API_KEY=
  ```
- [ ] Create `.env` (real keys, never committed) and run `git status`. `.env` must NOT appear.

### 3. API keys (~30 min)

- [ ] Get an Anthropic API key and an OpenAI API key through your company's approved process. Use an internal gateway if your org provides one.
- [ ] Put the keys in `.env`, not in code, notebooks, or shell history.
- [ ] Verify they load without printing them:
  ```python
  import os
  from dotenv import load_dotenv
  load_dotenv()
  print({k: bool(os.getenv(k)) for k in ["ANTHROPIC_API_KEY", "OPENAI_API_KEY"]})
  ```
  Expected: both `True`.
- [ ] Set a usage/spend limit on each key if the provider allows it.

### 4. Journal and tracking (~20 min)

- [ ] Create `journal/2026-10-11.md` (use today's real date) using the template below.
- [ ] Create `journal/TEMPLATE.md` with the same template for later days.
- [ ] Create `notes/progress.md` with a table of Days 1–180 or a copy of the README checklist, so you can tick days off.
- [ ] Commit locally: `git add -A && git status` and review before committing. Confirm `.env` is not staged.

## Definition of Done

- [ ] `python --version` shows 3.12+ inside the venv.
- [ ] `uv run python -c "import pydantic, httpx, pytest"` succeeds.
- [ ] Folders `journal/`, `notes/`, `m1-foundations/` … `m6-capstone/` exist.
- [ ] `.env.example` is committed; `.env` is ignored.
- [ ] Both key checks print `True`.

## Journal Template (copy into `journal/YYYY-MM-DD.md`)

```markdown
# Day N: <focus>
- Time spent:
- What I did:
- What broke / what confused me:
- What I learned (1–3 bullets):
- Tomorrow's first step:
```

## Stuck?

- Venv issues: delete `.venv/` and re-run `uv venv --python 3.12`.
- Pip blocked by network: use the corporate mirror setting; don't disable TLS verification.

Next: [Day 2: Python refresh](day2.md)
