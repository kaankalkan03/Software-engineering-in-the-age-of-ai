<!--
Sync Impact Report
Version change: uninitialized template → 1.0.0
Modified principles:
- Principle 1 placeholder → I. Correctness Before Change
- Principle 2 placeholder → II. Readable, Consistent Code
- Principle 3 placeholder → III. Tests for Changed Behavior
- Principle 4 placeholder → IV. Relevant Verification
- Principle 5 placeholder → V. Maintainable Evolution
Added sections: Engineering Standards; Development Workflow
Removed sections: None
Follow-up TODOs: Confirm the original ratification date.
-->
# Spec Kit Week 2 Constitution

## Core Principles

### I. Correctness Before Change
Changes MUST satisfy stated requirements and preserve existing behavior unless a behavior
change is explicitly requested. Validate inputs at system boundaries and report failures
clearly; do not hide errors behind silent catches or success-shaped fallbacks. This keeps
the system predictable and makes failures diagnosable.

### II. Readable, Consistent Code
Code MUST follow established project conventions and use names and structure that make
intent clear. Prefer focused units and the simplest design that meets the requirement;
avoid duplication and abstractions without a demonstrated need. Comments MUST explain
non-obvious reasoning rather than restate code. These practices lower the cost of review
and future changes.

### III. Tests for Changed Behavior
Behavior changes MUST have focused automated tests for their expected outcomes. Bug fixes
MUST include a regression test when the behavior can be tested automatically. Tests MUST
cover relevant boundary and failure cases, not only the success path. Tests provide
repeatable evidence that behavior is correct and remains correct.

### IV. Relevant Verification
Before considering a code change complete, run the narrowest applicable tests and any
required build, type-check, or lint command for the affected code. Changes to component
boundaries or shared contracts MUST be verified at those boundaries. Report commands
that could not be run and their blockers; do not present unverified work as verified.

### V. Maintainable Evolution
Changes MUST stay within the requested scope and update directly related documentation
when behavior, interfaces, or workflows change. Preserve compatibility unless a breaking
change is requested and its impact is addressed. Keep changes small enough to review
and avoid unrelated cleanup so their purpose and risk remain clear.

## Engineering Standards

Existing project patterns, type checks, and dependency choices MUST be respected.
New dependencies require a concrete need that cannot be met reasonably by existing
facilities. Interfaces and shared data contracts MUST be changed consistently at their
definition and use sites. Errors MUST remain visible to callers or operators through
the project's established error-reporting mechanisms.

## Development Workflow

Before implementation, inspect the affected code and reuse existing helpers and patterns.
During implementation, add or update focused tests alongside behavior changes. Before
completion, review the diff for scope, compatibility, readability, and documentation,
then run and report the applicable verification commands. Documentation-only changes
do not require code tests unless the project defines documentation tests.

## Governance

This constitution governs project engineering practices. Amendments MUST be proposed
with their rationale and impact, reviewed and approved by the project maintainers, and
recorded in this file. Changes that alter existing requirements or remove a principle
require an explicit compatibility and migration assessment.

The constitution uses semantic versioning: MAJOR for incompatible governance changes,
MINOR for new principles or materially expanded requirements, and PATCH for clarifying
wording that does not change obligations. Project plans and code reviews MUST assess
relevant work against these principles; deviations require documented rationale and
maintainer approval. Compliance review does not replace applicable tests or other
verification.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): original date unknown | **Last Amended**: 2026-12-12
