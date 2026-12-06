# Day 28: Dockerize + CI

[Roadmap](../../README.md) · Previous: [Day 27](day27.md) · Next: [Day 29](../day29_day35/day29.md)

**Focus:** Dockerize + CI
**Time box:** ~1.5–2 hrs
**Deliverable:** green CI run

## Goal

Package the service in a container and set up CI that runs lint, types, tests, and an eval on a small subset, so regressions are caught automatically.

## Notes before you start

- Use your company's approved CI system and container registry. The steps below use GitHub Actions as the example; equivalents are fine.
- **Secrets:** API keys must come from the CI platform's secret store (repository secrets) and never appear in the workflow file, Dockerfile, image layers, or logs.
- No `curl | sh` installers in the Dockerfile or workflow; use the official base image and your approved package mirror.

## Checklist

### 1. Dockerfile (~35 min)

- [ ] Create `m1-foundations/project1/Dockerfile` using a slim official Python base image (pin a specific version tag).
- [ ] Install dependencies from the lock file (`uv sync --frozen` or equivalent) in a separate layer before copying source, for build caching.
- [ ] Run as a non-root user; don't copy `.env` or `.git` into the image.
- [ ] Add a `.dockerignore` (`.env`, `.venv`, `__pycache__`, `.git`, `evals/runs`, notebooks).
- [ ] Set the start command to run `uvicorn` on `0.0.0.0:8000` inside the container; add a `HEALTHCHECK` hitting `/health`.
- [ ] Build: `docker build -t ticket-triage:dev .`
- [ ] Run with the key passed at runtime: `docker run --rm -p 127.0.0.1:8000:8000 --env-file .env ticket-triage:dev`, then call `POST /triage`.
- [ ] Check image size and that `docker history` shows no secrets.

### 2. Make a CI-sized eval (~15 min)

- [ ] Create a smoke subset of 8–10 examples (`eval_smoke.jsonl`) including at least 2 hard cases.
- [ ] Add thresholds in a small config file (e.g., category accuracy ≥ a value just below your current score, parse-failure rate ≤ 10%).
- [ ] Make `run_eval.py` exit non-zero if a threshold fails.
- [ ] Estimate cost per CI run and note it in the README.

### 3. CI workflow (~40 min)

- [ ] Create `.github/workflows/project1.yml` triggered on pull requests and pushes that touch the project folder.
- [ ] Job 1 (always): install with lock file, `ruff check`, `mypy`, `pytest` (offline tests only, no network, no keys).
- [ ] Job 2 (eval smoke): runs only when the secret is available (skip on forked PRs), reads the key from `secrets.<NAME>` as an environment variable, runs `run_eval.py` on the smoke set, and uploads the run summary as an artifact.
- [ ] Job 3 (optional): build the Docker image (no push) to verify it builds.
- [ ] Set minimal workflow permissions (`contents: read`) and pin third-party actions to a version or commit.
- [ ] Add the API key as a repository secret via the platform UI (not in the file); confirm it is masked in logs.

### 4. Get it green (~25 min)

- [ ] Push a branch and open a PR; watch the run.
- [ ] Fix failures until all required jobs pass.
- [ ] Break something on purpose (e.g., a worse prompt) and confirm the eval job fails, then revert.
- [ ] Add a CI status badge or a link to the run in the project README.

### 5. Wrap-up (~5 min)

- [ ] Journal entry, including the CI runtime and cost per run.

## Definition of Done

- [ ] Image builds, runs non-root, and serves `POST /triage` locally.
- [ ] No secrets in the Dockerfile, workflow, image history, or logs.
- [ ] CI runs lint, types, offline tests, and the smoke eval; a green run exists.
- [ ] A deliberately bad change makes the eval job fail.

## Gotchas

- Evals in CI cost money and can be flaky; keep the subset small and thresholds slightly below your baseline.
- Don't print the environment in CI steps (`env`, `set -x`); it can leak secrets.

Next: [Day 29: README + demo](../day29_day35/day29.md)
