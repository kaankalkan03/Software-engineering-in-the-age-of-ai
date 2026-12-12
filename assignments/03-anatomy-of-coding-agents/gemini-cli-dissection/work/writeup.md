# Week 3 Writeup — Inside a Coding Agent

**Name:** Kaan Kalkan
**Gemini CLI version (`gemini --version`):** 0.64.0
**OS / shell:** Windows + Git Bash
**Model(s) seen in trace:** gemini-3.5-flash-lite
**Session commit:** 79a0e2d

> Evidence tags: `[OBSERVED]` = cite a timeline line, call number, or diff hunk.
> `[INFERRED]` = say what you're reasoning from.

---

## Part I — Session

**Narrative (one paragraph):** I asked Gemini CLI to read TASK.md, create a plan, and complete the assignment. The first API request failed because of an invalid API key. After configuring authentication, the agent inspected the project files, ran the existing tests, identified problems in the shopping cart and pricing logic, and implemented fixes. It also updated and added tests. The final test result was 17 passed. A quota error occurred during the final interaction, but the implementation and tests had already completed successfully. I manually generated the session reports and committed and pushed the changes to GitHub.

| Metric | Value |
|---|---|
| User prompts | 2 |
| Model calls | 13 |
| Tool calls (failed) | 18 (0 failed) |
| Final `pytest` result | 17 passed |
| Did you step in? When / what? | Yes. I handled the API authentication after the initial invalid key error. After the quota error, I manually ran the final verification, generated the session reports, and committed and pushed the changes to GitHub. |

---

## Part II — System prompt annotation

### Outline

1. Core Mandates — General rules and priorities.
2. Security & System Integrity — Protecting files, data and secrets.
3. Context Efficiency — Managing context and reducing unnecessary work.
4. Engineering Standards — Code quality and maintainability.
5. Topic Updates — Maintaining task focus.
6. Available Sub-Agents — Specialized agent delegation.
7. Strategic Orchestration & Delegation — Coordinating agents and tasks.
8. Available Agent Skills — Specialized capabilities.
9. Hook Context — Automated workflow context.
10. Primary Workflows — Standard development procedures.
11. Development Lifecycle — Research, strategy, execution and validation.
12. New Applications — Application setup guidance.
13. Operational Guidelines — General operating rules.
14. Tone and Style — Response behavior and communication.
15. Security and Safety Rules — Safe command execution.
16. Tool Usage — Tool execution and editing rules.
17. Interaction Details — Help and feedback commands.
18. Git Repository — Version control rules.

### Annotations (≥6)

#### Section: Tone and Style

> Adopt a professional, direct, and concise tone suitable for a CLI environment.

- **Behavior it produces:** The agent communicates briefly and focuses on technical information.
- **Failure it prevents:** Unnecessary explanations and conversational filler.

#### Section: Development Lifecycle

> Operate using a Research -> Strategy -> Execution lifecycle.

- **Behavior it produces:** The agent researches the codebase, creates a strategy and then implements changes.
- **Failure it prevents:** Making changes without understanding the existing project.

#### Section: Development Lifecycle — Validation

> Validation is the only path to finality.

- **Behavior it produces:** The agent verifies changes using tests and other checks before declaring completion.
- **Failure it prevents:** Reporting an implementation as successful without testing it.

#### Section: Security and Safety Rules

> Before executing commands with run_shell_command that modify the file system, codebase, or system state, you must provide a brief explanation.

- **Behavior it produces:** The agent explains potentially modifying commands before running them.
- **Failure it prevents:** Unexpected or unexplained changes to the user's files.

#### Section: Tool Usage

> After an edit tool execution, you MUST ALWAYS generate a user-facing text response summarizing what changes were made and your verification plan.

- **Behavior it produces:** The agent reports its edits and explains how it will verify them.
- **Failure it prevents:** Silent edits with no explanation or follow-up testing.

#### Section: Git Repository

> NEVER stage or commit your changes, unless you are explicitly instructed to commit.

- **Behavior it produces:** The agent leaves changes uncommitted unless the user explicitly requests a commit.
- **Failure it prevents:** Unwanted commits and accidental inclusion of unrelated files.

#### Section: Strategic Orchestration & Delegation

> The closest relevant sub-agent should still be used even if its expertise is broader than the given task.

- **Behavior it produces:** The agent delegates specialized work to relevant sub-agents.
- **Failure it prevents:** Ignoring available specialized agents and handling every task alone.

### Context injection (GEMINI.md)

[OBSERVED] The Gemini CLI session displayed `1 GEMINI.md file`, showing that project instructions were loaded into the session.

[OBSERVED] The project instructions explain that GEMINI.md files provide additional context and guidance to the agent.

[INFERRED] This mechanism injects project-specific instructions into the agent's context, influencing its behavior without requiring the user to repeat those instructions in every prompt.


### Context injection (`GEMINI.md`)
[OBSERVED] The Gemini CLI interface displayed "1 GEMINI.md file" during the session. This confirms that one GEMINI.md instruction file was loaded.

[INFERRED] The file is automatically included in the agent's project context when the session starts. It provides project-specific instructions that guide the agent's behavior without requiring the user to repeat them in every prompt.— where it enters, with evidence.

---

## Part III — Tool design

### Inventory

| Category | Tools | Used in session (count) |
|---|---|---:|
| File | read_file, replace | 11 (7 + 4) |
| Search | grep_search, glob | 0 |
| Shell | run_shell_command | 3 |
| Web | google_web_search, web_fetch | 0 |
| Memory / other | update_topic | 4 |

Total: 18 tool calls, 0 failed.

### Tool A: replace

- **Source file:** `packages/core/src/tools/edit.ts`
- **Tool definition:** `packages/core/src/tools/definitions/model-family-sets/default-legacy.ts`

- **Schema:**
```json
{
  "file_path": "string",
  "instruction": "string",
  "old_string": "string",
  "new_string": "string",
  "allow_multiple": "boolean (optional)"
}
```

- **Why each parameter:**
  - `file_path`: Identifies the target file.
  - `instruction`: Explains the purpose of the edit.
  - `old_string`: Identifies the exact existing content.
  - `new_string`: Provides the replacement content.
  - `allow_multiple`: Controls whether multiple matching occurrences can be replaced.

- **Description line that corrects a model mistake:**

> "Always use the read_file tool to examine the file's current content before attempting a text replacement."

**Mistake:** Editing code based on outdated context or assuming that the target text still exists.

- **Deliberately does not:** Rewrite an entire file automatically or decide the intended code change without explicit replacement content.

### Tool B: run_shell_command

- **Source file:** `packages/core/src/tools/shell.ts`
- **Schema definition:** `packages/core/src/tools/definitions/dynamic-declaration-helpers.ts`

- **Schema:**
```json
{
  "command": "string (required)",
  "description": "string (optional)",
  "dir_path": "string (optional)",
  "is_background": "boolean (optional)",
  "delay_ms": "integer (optional)"
}
```

- **Why each parameter:**
  - `command`: Specifies the command to execute.
  - `description`: Explains the command to the user.
  - `dir_path`: Selects the working directory.
  - `is_background`: Allows long-running commands to run in the background.
  - `delay_ms`: Controls the initial wait before returning a background process.

- **Description line that corrects a model mistake:**

> "Exact command to execute as `powershell.exe -NoProfile -Command <command>`"

**Mistake:** Assuming that Windows uses Bash syntax for shell execution.

- **Deliberately does not:** Decide which tests or commands are necessary. The model must select and provide the actual command.

### Why old/new string edits?

There are two main reasons:

1. They allow precise, localized modifications without rewriting entire files.
2. They reduce accidental changes by requiring the model to identify existing content and provide its exact replacement.

[OBSERVED] At 19:15, the agent used `replace` to modify `cart.py` and `pricing.py`, then used it again to update test expectations. These edits preserved unrelated file content.

### Per-model tool descriptions

The source code contains separate tool manifests for `default-legacy` and `gemini-3` model families.

The legacy `replace` description is more detailed. It requires substantial surrounding context, recommends reading the file first, and explains the expected content of each parameter.

The Gemini 3 description is shorter and emphasizes surgical edits, reduced token usage, and simpler code reviews.

The tool registry selects the appropriate tool family using the model ID. This allows descriptions and schemas to be optimized for different model families.

[OBSERVED] The session trace contains `gemini-3.5-flash-lite` only. Therefore, an actual multi-model performance comparison cannot be established from this session.


## Part IV — Behavioral analysis

### 1. The loop

```text
User prompt
→ API key error
→ Authentication retry
→ Read TASK.md
→ Run baseline pytest
→ Inspect cart.py, pricing.py and catalog.py
→ Inspect existing tests
→ Update cart.py
→ Update pricing.py
→ Run pytest
→ Update test_cart.py
→ Inspect test_pricing.py
→ Update test_pricing.py
→ Run final pytest
→ 17 tests passed
→ Final completion summary
```

**What ended it:** The implementation and final tests completed successfully. A quota error (HTTP 429) occurred during the final API interaction after the successful test run.

### 2. Context growth

[OBSERVED] The session_calls.csv file records the following input and cached token counts.

| Call | Input tokens | Cached tokens |
|---:|---:|---:|
| 1 | 11,387 | 0 |
| 2 | 11,989 | 8,116 |
| 3 | 12,899 | 10,144 |
| 4 | 14,140 | 10,128 |
| 5 | 14,900 | 12,146 |
| 6 | 17,660 | 0 |
| 7 | 18,220 | 14,184 |
| 8 | 19,638 | 16,215 |
| 9 | 20,435 | 18,240 |
| 10 | 23,542 | 16,229 |
| 11 | 23,797 | 20,280 |
| 12 | 24,602 | 22,306 |
| 13 | 24,716 | 22,298 |

**Explanation:** Input tokens increased from 11,387 to 24,716 during the successful model calls. This reflects the growing conversation and accumulated task context. Cached tokens allowed previously processed context to be reused, reducing repeated processing. The CSV records 237,925 total input tokens across its 13 calls.

### 3. Planning

[OBSERVED] The user explicitly requested a plan before implementation. The agent began with a topic update titled "Reading Task and Planning", read TASK.md, and ran the existing tests before inspecting and modifying the implementation.

[INFERRED] The agent followed a research-first workflow. However, the trace shows topic updates rather than a separate saved implementation plan or a `write_todos` call.

### 4. Error recovery

First failure:

> API key not valid. Please pass a valid API key.

The initial API request failed because of an invalid API key. The CLI authentication process was revisited, and subsequent model requests succeeded.

A second error occurred:

> You exceeded your current quota.

This was an HTTP 429 quota error. It occurred after the implementation had completed and the final test suite had passed.

**Assessment:** The authentication issue did not prevent the subsequent work. The final quota error did not invalidate the completed implementation or test results.

### 5. The tests

[OBSERVED] The agent modified existing test expectations in `tests/test_cart.py` to include the new 5.99 shipping fee.

Examples from the commit diff:

```diff
- assert cart.total() == 2160
+ assert cart.total() == 2759

- assert cart.total() == 2333
+ assert cart.total() == 2932

- assert cart.total() == 3240
+ assert cart.total() == 3839
```

The agent also added shipping-fee test coverage in `tests/test_pricing.py`.

The final test result was:

```text
17 passed
```

**TASK.md compliance:** The test changes are visible in the commit diff. Whether modifying existing test expectations was explicitly permitted must be checked against the original TASK.md instructions.

### 6. Models

[OBSERVED] The session used `gemini-3.5-flash-lite`. No other model appears in the recorded successful calls.

[OBSERVED] The Gemini CLI source code contains separate `default-legacy` and `gemini-3` tool manifests.

[INFERRED] Model-specific tool descriptions allow the CLI to adjust instructions and schemas for different model families. However, this session does not provide an empirical comparison of multiple models because only one model was used.