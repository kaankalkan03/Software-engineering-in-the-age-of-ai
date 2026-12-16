---
description: "Implementation tasks for Quote of the Day"
---

# Tasks: Quote of the Day

**Input**: Design documents from `specs/001-quote-of-the-day/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/ui.md`, `quickstart.md`

**Tests**: Focused browser tests are included because the project constitution requires automated tests for behavior changes. Write each story's tests first and confirm they fail before implementing that story's behavior.

**Organization**: Tasks are grouped by user story so each increment can be implemented and validated independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Tasks use different files and can proceed without incomplete dependencies.
- **[Story]**: User-story label maps to `spec.md`.
- Every task names its target file path.

## Phase 1: Setup

**Purpose**: Create the minimal static page and dependency-free test harness.

- [X] T001 [P] Create the semantic page shell, quote area, controls, favorites area, and status region in `index.html`.
- [X] T002 [P] Add the responsive page frame, typography, and shared layout styles in `styles.css`.
- [X] T003 [P] Create a browser test runner and result display in `tests/test.html` and `tests/test.js`.

---

## Phase 2: Foundational

**Purpose**: Establish shared browser application initialization before story behavior.

- [X] T004 Initialize the application bootstrap and accessible status-update function in `script.js`, using the elements defined in `index.html`.

**Checkpoint**: Setup and shared initialization are complete; user-story work can begin.

---

## Phase 3: User Story 1 - Read a Quote (Priority: P1)

**Goal**: Show exactly one randomly selected built-in quote and its attribution when available.

**Independent Test**: Open the page and verify that one quote from the built-in collection is visible, with no blank attribution when author data is absent.

### Tests for User Story 1

- [X] T005 [P] [US1] Add browser tests for initial quote display and optional attribution in `tests/test.js`; run them and confirm they fail before behavior implementation.

### Implementation for User Story 1

- [X] T006 [P] [US1] Style the quote card and optional attribution in `styles.css`.
- [X] T007 [US1] Define the built-in quote collection in `script.js`, following `data-model.md` `Quote.id` (stable and unique), `Quote.text` (non-empty), and `Quote.author` (optional and non-empty when present).
- [X] T008 [US1] Select and render exactly one random quote on page load in `script.js`, populating the quote and optional author elements in `index.html`.

**Checkpoint**: The initial quote experience passes its independent tests.

---

## Phase 4: User Story 2 - Get Another Quote (Priority: P1)

**Goal**: Let visitors display a different built-in quote without a feature network request.

**Independent Test**: Activate "New quote" and verify that a different built-in quote appears and the action creates no network request.

### Tests for User Story 2

- [X] T009 [P] [US2] Add browser tests for selecting a different quote and making no request in `tests/test.js`; run them and confirm they fail before behavior implementation.

### Implementation for User Story 2

- [X] T010 [P] [US2] Style the "New quote" control and no-alternative message in `styles.css`.
- [X] T011 [US2] Bind the "New quote" button already present in `index.html` to a handler in `script.js` that selects a different quote and reports when no alternative exists.

**Checkpoint**: Visitors can change the quote independently of favorite management.

---

## Phase 5: User Story 3 - Save a Favorite (Priority: P1)

**Goal**: Save the displayed quote as a favorite in `localStorage` and report storage failures accurately.

**Independent Test**: Save a quote, reload the page, and verify that the favorite remains available; verify a failed write is not shown as successful.

### Tests for User Story 3

- [X] T012 [P] [US3] Add browser tests for saving, reload persistence, and failed storage writes in `tests/test.js`; run them and confirm they fail before behavior implementation.

### Implementation for User Story 3

- [X] T013 [P] [US3] Style the favorite control and storage status messages in `styles.css`.
- [X] T014 [US3] Read, validate, and persist favorite IDs in `script.js` using the key and representation in `data-model.md`; enforce `data-model.md` `Favorite.quoteId` as a unique reference to a built-in quote.
- [X] T015 [US3] Add the displayed-quote favorite toggle and visible save-failure handling in `index.html` and `script.js`; update the saved state only after storage succeeds.

**Checkpoint**: A visitor can save the current quote and retain it across reloads without sign-in, a backend, or feature requests.

---

## Phase 6: User Story 4 - Review and Remove Favorites (Priority: P2)

**Goal**: Show saved quotes, explain the empty state, and remove a favorite persistently.

**Independent Test**: Save a quote, find it in the favorites area, remove it, reload the page, and verify it remains absent with no duplicate favorites.

### Tests for User Story 4

- [X] T016 [P] [US4] Add browser tests for the favorites list, empty state, duplicate prevention, and persistent removal in `tests/test.js`; run them and confirm they fail before behavior implementation.

### Implementation for User Story 4

- [X] T017 [P] [US4] Style saved quote entries, remove controls, and the empty state in `styles.css`.
- [X] T018 [US4] Render the saved favorites list and implement persistent removal in `index.html` and `script.js`, preserving the unique built-in-quote reference defined by `data-model.md` `Favorite.quoteId`.

**Checkpoint**: Visitors can review and manage their saved favorites after reloads.

---

## Phase 7: Polish and Cross-Cutting Concerns

**Purpose**: Verify the complete page against the UI contract and end-to-end scenarios.

- [X] T019 Check semantic controls, keyboard access, status announcements, and narrow-viewport layout in `index.html` and `styles.css`, following `contracts/ui.md`.
- [X] T020 Run the full browser test suite and every scenario in `specs/001-quote-of-the-day/quickstart.md`; verify zero requests for quote/favorite actions and fix failures in `index.html`, `styles.css`, `script.js`, or `tests/test.js`.

---

## Phase 8: Removal Failure Follow-up and Final Delivery

**Purpose**: Verify failed favorite removal is not shown as successful, capture the completed Spec Kit process, and prepare the repository for submission.

### User Story 4 Follow-up: Failed Favorite Removal

- [X] T021 [US4] Add a browser regression test in `tests/test.js` that simulates a failed `localStorage` write during favorite removal and asserts the quote remains listed and marked as saved, the persisted favorites remain unchanged, and an error is shown instead of success; confirm the test fails before the fix.
- [X] T022 [US4] Update removal handling in `script.js` and feedback in `index.html` so the UI changes only after the `localStorage` write succeeds and reports failure without showing removal as successful.

### Final Delivery

- [X] T023 Run `/speckit-converge` after implementation and create root `writeup.md` with the exact Spec Kit prompts, one specification before/after example, the actual final convergence outcome, and a 3-4 sentence reflection on SDD overhead and value.
  - Transcribe prompts from session history for `/speckit-constitution`, both `/speckit-specify` runs, `/speckit-plan`, both `/speckit-tasks` runs, and any later Spec Kit stages; note explicitly when a stage had no prompt.
  - Use the SC-005 usability target as the before example and the browser-only, built-in-data, zero-request, `localStorage` criterion as the after example.
  - State what convergence confirmed and any remaining gaps; do not report convergence as clean if unresolved work remains.
  - Make the reflection exactly 3-4 sentences and cover both where SDD felt like overhead and where it was useful.
- [X] T024 Ensure all required specification artifacts and application files are committed, push the completed work, verify the GitHub repository URL is accessible for submission, and record that URL in root `writeup.md`; include `specs/001-quote-of-the-day/`, `.specify/feature.json`, `.specify/memory/constitution.md`, `index.html`, `styles.css`, `script.js`, `tests/test.html`, and `tests/test.js`.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No prerequisites; T001, T002, and T003 can run in parallel.
- **Foundational (Phase 2)**: T004 depends on T001 and blocks all user stories.
- **User stories (Phases 3-6)**: Each starts after T004 and follows its dependencies below.
- **Polish (Phase 7)**: Depends on all four user stories.
- **Removal failure and delivery (Phase 8)**: T021 follows T018; T022 depends on T021; T023 depends on T020 and T022; T024 depends on T023 and all required application and specification artifacts.

### User Story Dependencies

- **US1 (P1)**: Starts after Phase 2; no dependency on another story.
- **US2 (P1)**: Depends on US1 because changing a quote requires the initial quote display.
- **US3 (P1)**: Depends on US1 because favorites act on the displayed quote. It does not depend on US2.
- **US4 (P2)**: Depends on US3 because the favorites list and removal operate on saved favorites.
- **US4 removal-failure follow-up**: T021 verifies the failure case after the original removal flow (T018); T022 fixes it. If T021 passes before T022, retain the test and confirm it continues to pass.

### Within Each User Story

- Write and run the story tests before implementing its behavior.
- Story-specific styling tasks may run in parallel with that story's test-authoring task.
- Data setup precedes rendering; storage operations precede favorite UI state changes.
- US2 and US3 are logically independent after US1, but their work shares `script.js`, `index.html`, and `tests/test.js`; serialize edits to those files.
- T021 must fail before T022 changes removal behavior; T023 and T024 are sequential final-delivery tasks.

## Parallel Execution Examples

Each pair below uses separate files; complete the tests and confirm failure before starting behavior implementation.

```text
US1: T005 (tests/test.js) || T006 (styles.css)
US2: T009 (tests/test.js) || T010 (styles.css)
US3: T012 (tests/test.js) || T013 (styles.css)
US4: T016 (tests/test.js) || T017 (styles.css)
Setup: T001 (index.html) || T002 (styles.css) || T003 (tests/test.html, tests/test.js)
```

There is no safe parallel execution among T021-T024: the regression test precedes its fix, convergence precedes the writeup's final record, and repository delivery depends on the completed writeup.

## Implementation Strategy

### MVP First

1. Complete Setup and Foundational phases.
2. Complete US1 and validate initial quote selection and attribution.
3. Stop for an independent MVP check: one built-in quote is visible without a backend.

### Incremental Delivery

1. Add US2 to change the quote and verify no feature request is made.
2. Add US3 to save the current quote and confirm reload persistence.
3. Add US4 to review, deduplicate, and remove saved favorites.
4. Complete cross-cutting accessibility, responsive, storage-failure, and quickstart checks.
5. Add failed-removal regression coverage, run final convergence, create `writeup.md`, and complete repository submission.

## Notes

- Every task follows `- [ ] Tnnn [P?] [US?] Description with file path`.
- `[P]` is used only when concurrent work targets different files without a dependency.
- `data-model.md` is the canonical source for constrained fields; implementing tasks cite each affected field explicitly.
- No backend, sign-in flow, package installation, or external data source is part of this feature.
