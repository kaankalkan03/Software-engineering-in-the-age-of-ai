# Assignment Writeup: Agentic Codebase Structure & Feature Implementation

## 1. Repository Guidance (`AGENTS.md`)
To make the link shortener repository agent-native, we created a concise root `AGENTS.md` (under 60 lines). It establishes clear product boundaries (FastAPI + SQLite microservice) and outlines a structured change workflow (Research -> Plan -> Test-First Act -> Implement -> Validate). This ensures any coding agent interacting with the workspace immediately grasps architecture constraints, dependencies, and execution protocols without wading through excessive documentation.

## 2. Scoped Test Instructions (`tests/AGENTS.md`)
To adhere to scoped instruction guidelines, we established `tests/AGENTS.md` governing the `tests/` subdirectory. This scoped instruction file specifies testing standards using `pytest` and FastAPI `TestClient`, mandate strict test isolation, and define test coverage expectations. Placing test instructions alongside the test suite ensures Gemini CLI and coding agents load precise context only when working on test logic.

## 3. Reusable Native Skill (`.gemini/skills/link-shortener/SKILL.md`)
We created a reusable native skill at `.gemini/skills/link-shortener/SKILL.md`. The skill enforces a rigorous test-first workflow: defining behavioral tests (happy path and error/conflict edges) before implementation, verifying test failure (Red phase), implementing schema/endpoint logic, and validating success via `pytest` (Green phase). This skill is fully reusable for any feature choice in `docs/TASKS.md`.

## 4. Custom Alias Implementation
For **Task 1: Custom Alias**, we updated `main.py` by extending the `ShortenRequest` Pydantic model with an optional `alias` field (`Optional[str] = None`). In the `/shorten` endpoint, if an alias is provided and non-empty, the service attempts to insert it directly into the SQLite database with the custom alias as the short code.

## 5. Conflict & Collision Handling
We ensured robust error handling across edge cases:
- **Duplicate Custom Aliases**: If a user attempts to use an already-claimed alias, the database `UNIQUE` constraint triggers an `sqlite3.IntegrityError`, which the endpoint catches and returns an `HTTP 409 Conflict` response with detail `"alias already taken"`.
- **Empty / Whitespace Aliases**: Validated and rejected with an `HTTP 400 Bad Request`.
- **Auto-Generation Collisions**: When generating automatic base62 codes, if a collision occurs with an existing custom alias, the service catches the integrity error, cleans up the row, and retries safely.

## 6. Code Review & Repository Improvements
Following an independent code review, we significantly improved repository quality in two key areas:
1. **Proper Test Scoping**: Initially, `test_main.py` resided at the root, rendering `tests/AGENTS.md` unlinked to test files. Moving `test_main.py` to `tests/test_main.py` ensured scoped instructions genuinely govern the test suite.
2. **Test Isolation & Repeatability**: Persistent SQLite databases caused test pollution between runs. We introduced an `autouse=True` `clean_db` pytest fixture that flushes the links table before every test, guaranteeing 100% independent, repeatable test execution across all 6 test cases.
