# Link Shortener Task Skill

## Overview
A reusable skill for implementing features (Custom Alias, Click Counter, or Expiry) in the Link Shortener FastAPI service using a strict test-first workflow.

## Test-First Workflow
1. **Define Test Cases First**: Open `test_main.py` and write behavioral test functions covering:
   - Happy path (successful feature execution).
   - Error / edge case paths (invalid input, conflicts/duplicates returning 409, missing resources returning 404, expired resources returning 410).
2. **Verify Test Failure**: Run `pytest` to confirm the new tests fail as expected (Red phase).
3. **Implement Feature**:
   - Update database schema in `main.py` (`init_db`) if new columns or tables are needed.
   - Update Pydantic models with validation rules.
   - Update FastAPI endpoints with proper status codes (`400`, `404`, `409`, `410`).
4. **Validate**: Run `pytest` and ensure all tests pass successfully (Green phase).
