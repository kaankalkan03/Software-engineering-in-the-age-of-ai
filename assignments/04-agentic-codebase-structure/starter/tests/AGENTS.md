# Scoped Test Instructions

## Testing Standards & Execution
- **Framework**: `pytest` with FastAPI `TestClient`.
- **Execution**: Run `pytest` from the project root.
- **Independence & Repeatability**: Every test must set up its own state and clean up or use isolated database sessions/transactions so tests never interfere with each other.
- **Coverage Requirements**: Always test both successful behavior and failure/edge cases (e.g. invalid inputs, conflicts, 404s, 409s, 410s).
