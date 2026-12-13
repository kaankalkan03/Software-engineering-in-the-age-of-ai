# Week 8 Assignment: Agent Orchestration & Generator–Critic Loop

## 1. Overview
This assignment demonstrates multi-agent orchestration, concurrent feature development using Git worktrees, integration test isolation in FastAPI/SQLite applications, and an iterative generator–critic development loop.

---

## 2. Part I: Concurrent Multi-Agent Execution & Integration Testing

### Agent Development & Features
- **Agent A (Shopping List Feature):** Implemented `GET /shopping-list?ids=1,2,3`, which aggregates and de-duplicates ingredient lists from multiple recipes. **8 tests passed**.
- **Agent B (Tag Filter Feature):** Implemented `GET /recipes?tag=breakfast` to filter recipes by tag. **7 tests passed**.

### Concurrency & Branching Strategy
- Developed features concurrently using separate **Git worktrees** (`task-a` and `task-b`).
- Successfully merged both feature branches into the main branch **without merge conflicts**, combining all endpoints and test suites into a unified codebase.

### Integration Test Isolation Resolution
- **The Issue:** Following the merge, pytest reported 11 passed and 1 failed (`test_tag_filter_success`). Test data from previous test runs persisted in the shared `recipes.db` file, causing filter assertions to fail because unexpected records were present.
- **The Solution:** Created a `conftest.py` file with an autouse pytest fixture that dynamically redirects `main.DB_PATH` to a temporary test database (`tmp_path / "test_recipes.db"`) for each test function and runs `init_db()`. Furthermore, updated tests in `test_tag_filter.py` to be fully independent and repeatable.
- **Verification:** Ran `pytest` twice consecutively; all **12 integration tests passed both times** without touching or deleting the production `recipes.db`.

---

## 3. Part II: Generator–Critic Loop & Ingredient Scaling (Task 3)

### Implementation Lifecycle
1. **Initial Generator Implementation:**
   - Added `GET /recipes/{id}/scaled?factor=2` in `main.py`.
   - Implemented numerical quantity scaling for integers and decimals using regular expressions.
   - Added `test_scaling.py` with initial behavioral tests.
   - **Result:** **16 tests passed**.
2. **Critic Round 1 Review:**
   - **Verdict:** ACCEPT with improvement recommendations.
   - **Feedback:** Recommended supporting fractional quantities (e.g., `"1/2 cup milk"`) and quantity ranges (e.g., `"1-2 apples"` or `"3 to 4 oranges"`).
   - **Revision 1:** Enhanced regex parser in `main.py` to handle fractions and quantity ranges (`-` and `to`), and added regression tests `test_scaling_fractions` and `test_scaling_ranges`.
   - **Result:** **18 tests passed**.
3. **Critic Round 2 Review:**
   - **Verdict:** REVISE (Factor Validation & Default Parameter Testing).
   - **Feedback:** Required using `math.isfinite()` to reject non-finite factors (`NaN`, `Infinity`, `-Infinity`), adding regression tests for non-finite factors, and verifying that omitting the `factor` parameter defaults to `1.0`.
   - **Revision 2:** Added `math.isfinite(f)` validation returning `400 Bad Request` for non-finite/non-positive factors, added `test_scaling_default_factor`, and added `test_scaling_non_finite_factors`.
   - **Result:** **20 passed, 0 failed**.
4. **Final Verdict:** ACCEPT. All **20 tests passed successfully**.

---

## 4. Generator–Critic Transcript (`generator-critic.md`)

```markdown
# Generator-Critic Report — Task 3: Ingredient Scaling

## Implementation Summary
- **Endpoint Added:** `GET /recipes/{id}/scaled?factor=2` in `main.py`.
- **Scaling Logic:**
  - Validates and parses the `factor` query parameter (must be finite, numeric, and $> 0$).
  - Fetches the recipe by ID from the isolated SQLite database (raising 404 if not found).
  - Iterates over the recipe's ingredients list, using regular expressions to extract and scale leading numerical quantities (integers, floats, fractions like `"1/2"`, and quantity ranges like `"1-2"` or `"3 to 4"`).
  - Multiplies the quantity (or both bounds of a range) by the scaling factor, preserving unit suffixes and non-numeric ingredients.
  - Returns the updated recipe object with scaled ingredients.
- **Tests Added (`test_scaling.py`):**
  - `test_scaling_success`: Verifies scaling integer-quantified ingredients with factor 2.
  - `test_scaling_float_factor`: Verifies scaling with float factors (e.g. `1.5`) and fractional rounding.
  - `test_scaling_fractions`: Verifies scaling fraction quantities (e.g., `"1/2 cup milk"` -> `"1 cup milk"`).
  - `test_scaling_ranges`: Verifies scaling quantity ranges (e.g., `"1-2 apples"` -> `"2-4 apples"`, `"3 to 4 oranges"` -> `"6 to 8 oranges"`).
  - `test_scaling_default_factor`: Verifies that omitting the `factor` parameter defaults to `1.0`.
  - `test_scaling_non_finite_factors`: Verifies that non-finite factors (`inf`, `-inf`, `nan`) are correctly rejected with `400 Bad Request`.
  - `test_scaling_unknown_recipe`: Verifies 404 response for non-existent recipe IDs.
  - `test_scaling_invalid_factor`: Verifies 400/422 responses for invalid or non-positive scaling factors.

## Actual Test Results (Initial Implementation)
- Total Tests: 16
- Passed: 16
- Failed: 0

---

## Revision Round 1 (Post-Critic Review)
- **Critic Feedback Status:** ACCEPT with improvement recommendations.
- **Recommendations Addressed:**
  - Improved ingredient scaling parser to correctly handle fractions (e.g., `"1/2"`, `"3/4"`) and quantity ranges (e.g., `"1-2"`, `"3 to 4"`).
  - Added regression test functions `test_scaling_fractions` and `test_scaling_ranges` in `test_scaling.py`.
- **Actual Test Results (After Revision Round 1):**
- Total Tests: 18
- Passed: 18
- Failed: 0

---

## Revision Round 2 (Post-Critic Review)
- **Critic Feedback Status:** REVISE (Factor Validation & Default Parameter Testing).
- **Revisions Implemented:**
  - Added `math.isfinite(f)` validation to reject `NaN`, `Infinity`, and `-Infinity` scaling factors (returning `400 Bad Request`).
  - Added `test_scaling_default_factor` to verify that omitting `factor` defaults to `1.0`.
  - Added `test_scaling_non_finite_factors` regression tests for non-finite factors (`inf`, `-inf`, `nan`).
- **Actual Test Results (After Revision Round 2):**
=========================================================================================== test session starts ===========================================================================================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\KAAN\source\repos\AI-Augmented-Software-Engineering\assignments\08-agent-orchestration\starter
plugins: anyio-4.16.0, platformdirs-4.14.10
collected 20 items                                                                                                                                                                                         

test_main.py ...                                                                                                                                                                                     [ 15%]
test_scaling.py ........                                                                                                                                                                             [ 55%]
test_shopping_list.py .....                                                                                                                                                                          [ 80%]
test_tag_filter.py ....                                                                                                                                                                              [100%]

====================================================================================== 20 passed, 1 warning in 1.15s ======================================================================================
- Total Tests: 20
- Passed: 20
- Failed: 0
```

---

## 5. Autonomy Levels, Supervision, & Concurrency Risks

- **Autonomy Levels:** Agents operated with high autonomy in drafting features and test suites, but required structured human/critic oversight during integration and edge-case hardening (such as finite number validation and test isolation fixtures).
- **Supervision:** Supervision was maintained via automated test suites (`pytest`), strict acceptance criteria, and multi-round generator–critic reviews that caught edge cases like `NaN`/`Infinity` inputs and state pollution.
- **Concurrency Risks:** Running parallel agents on shared state (such as a single SQLite database file) introduced test pollution and data collision risks. These were successfully mitigated by isolating test executions into temporary databases (`tmp_path`) via pytest fixtures and utilizing Git worktrees for independent feature branches.

---

## 6. Learning Reflection
Orchestrating concurrent AI agents and implementing a generator-critic loop highlighted the critical importance of robust test isolation and rigorous edge-case review. While parallel workstreams in separate Git worktrees enable rapid feature development, merging them often exposes hidden dependencies, such as shared database state or overlapping test assumptions. The generator-critic pattern proved essential for systematically catching subtle defects—like unhandled floating-point anomalies (`NaN`/`Infinity`) and fraction/range parsing edges—that initial implementations missed. Ultimately, combining autonomous agent generation with disciplined validation and test isolation ensures high-quality, maintainable, and reliable software delivery.
