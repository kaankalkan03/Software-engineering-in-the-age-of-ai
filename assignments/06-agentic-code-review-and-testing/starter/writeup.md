# Week 6: Agentic Code Review and Testing — Writeup

## 1. Guardrails Configuration & Validation
- **Black & Ruff:** Configured successfully in `pyproject.toml` to enforce consistent code formatting and linting rules.
- **Pytest:** The original 3 test cases passed successfully. A temporary failing test was introduced to verify that pytest correctly catches failures (exiting with exit code `1`) and was subsequently removed before feature implementation.

---

## 2. Feature 1 — Input Validation
- **Description:** Added robust validation to reject empty or whitespace-only habit names on `POST /habits` and malformed `day` string values on check-in requests with clear error messages and 422 Unprocessable Entity status codes.
- **Commit:** [c3fb322](https://github.com/kaankalkan03/Software-engineering-in-the-age-of-ai/commit/c3fb322)
- **Pull Request:** [PR #1](https://github.com/kaankalkan03/Software-engineering-in-the-age-of-ai/pull/1)
- **Pre-PR Review Findings:**
  - Strict date formatting requirements (ensuring valid calendar dates like rejecting `2026-13-45`).
  - Elimination of redundant type checking.
  - Adding comprehensive boundary cases and explicit error message assertions in tests.
  - *Note:* These findings were addressed proactively before opening the PR.
- **CodeRabbit Review vs. Pre-PR Review:**
  - CodeRabbit reported **no actionable comments** and assessed **minimal merge risk**.
  - *Honest Comparison:* CodeRabbit reviewed the code *after* pre-PR review findings had already been incorporated. The pre-PR AI-assisted review acted as an effective first line of defense catching logical gaps and test edge cases early, while CodeRabbit served as a final automated gatekeeper confirming code health and cleanliness.

---

## 3. Feature 2 — Weekly Summary
- **Description:** Implemented `GET /habits/{id}/summary` to return the count of check-ins within the last 7 days (including today) for a specified habit.
- **Commit:** [a4c9511](https://github.com/kaankalkan03/Software-engineering-in-the-age-of-ai/commit/a4c9511)
- **Pull Request:** [PR #2](https://github.com/kaankalkan03/Software-engineering-in-the-age-of-ai/pull/2)
- **Pre-PR Review Findings:**
  - Identified and removed an unnecessary `today` query parameter to simplify the API design.
  - Removed redundant response fields.
  - Added missing current-date tests using `monkeypatch` for robust date mocking.
  - *Note:* These findings were addressed before opening the PR.
- **CodeRabbit Review vs. Pre-PR Review:**
  - CodeRabbit reported **no actionable comments**, **minimal merge risk**, and **low architecture risk**.
  - *Honest Comparison:* Similar to Feature 1, because pre-PR review findings (such as parameter cleanup and date mocking tests) were resolved prior to merging/submitting, CodeRabbit found the implementation clean and robust upon its automated review.

---

## 4. Integration & Verification
Both features (Input Validation and Weekly Summary) were integrated, and the full test suite, formatter, and linter were executed:
- **Pytest:** All 9 unit and integration tests passed successfully.
- **Black:** Formatting check passed cleanly (`All done! ✨ 🍰 ✨`).
- **Ruff:** Linting check passed cleanly (`All checks passed!`).

---

## 5. Learning Reflection
Combining AI-assisted pre-PR self-reviews with automated code reviewers like CodeRabbit transforms the software development lifecycle by establishing a multi-layered quality gate. Pre-PR reviews allow developers to catch logical edge cases, architectural smells, and missing tests before code even reaches version control or CI. Meanwhile, automated platform reviewers provide an objective final check, ensuring that standards remain high across all branches and pull requests. Ultimately, this workflow fosters higher confidence, cleaner code, and fewer regressions in rapid development cycles.
