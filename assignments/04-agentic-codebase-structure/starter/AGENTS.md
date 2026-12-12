# Link Shortener Agent Instructions

## Product Boundaries
- A minimal FastAPI + SQLite microservice for URL shortening and redirection.
- Features: Shortening URLs (auto-generated Base62 codes or optional custom aliases), redirecting valid codes, and tracking/validating links.
- Constraints: Maintain strict input validation, database integrity, and FastAPI idioms. Do not introduce bloated frameworks or external databases.

## Change Workflow
1. **Research**: Inspect `main.py`, `test_main.py`, and database schema.
2. **Plan**: Define data model changes, database constraints, and test scenarios.
3. **Test-First Act**: Write/update behavioral tests in `test_main.py` before or alongside implementation.
4. **Implement**: Apply surgical changes to `main.py`.
5. **Validate**: Run `pytest` to confirm all success and failure cases pass.
