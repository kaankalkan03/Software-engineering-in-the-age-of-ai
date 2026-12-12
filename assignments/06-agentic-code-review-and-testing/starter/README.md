# Starter — Habit Tracker

A tiny FastAPI + SQLite service for habits and daily check-ins. You'll add two features
on branches, open PRs, and run an AI reviewer.

## Setup
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt   # install development/guardrail tools
pytest                                # 3 tests should pass
uvicorn main:app --reload             # http://localhost:8000  (docs at /docs)
```

## Guardrails (Part I)
Deterministic guardrails are configured via `pyproject.toml` and enforced with:

1. **Code Formatting (Black):**
   ```bash
   black --check .   # check code formatting
   black .           # format code automatically
   ```
   *What it catches:* Inconsistent indentation, line lengths, quotes, trailing commas, and whitespace styling.

2. **Linting & Import Sorting (Ruff):**
   ```bash
   ruff check .      # check lint errors, code smells, and unused imports/variables
   ```
   *What it catches:* Pycodestyle errors/warnings, Pyflakes rules, bugbears (`B`), comprehensions (`C4`), import sorting (`I` / isort), and Python upgrades (`UP`).

3. **Automated Testing (Pytest):**
   ```bash
   pytest -v         # run test suite
   ```
   *What it catches:* Behavioral regressions, broken API contracts, database query bugs, and logic errors. Fails with a non-zero exit code (`Exit Code: 1`) on any test failure.

## Endpoints
- `POST /habits` `{ "name": ... }`
- `GET /habits`
- `POST /habits/{id}/checkin` `{ "day": "2026-09-22" }`
- `GET /habits/{id}/checkins`

## Files
- `main.py` — the app
- `test_main.py` — pytest suite
- `docs/TASKS.md` — the two features to implement
- `pyproject.toml` — tool configurations for Black, Ruff, and Pytest
- `requirements-dev.txt` — development dependencies (Black, Ruff)
