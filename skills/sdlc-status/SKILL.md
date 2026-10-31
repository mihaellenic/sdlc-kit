---
name: sdlc-status
description: Use when asked where a feature stands, what state it is in, what is blocked or stale, or what to do next, including when checkboxes or an old passing verification are offered as proof, planning files are absent on purpose, or no feature is named.
---

# Status

Report workflow state, blockers, skips, stale evidence, limitations, and the next valid action. This skill is read-only: it never writes, creates, edits, or mutates any file unless the user explicitly requests a report file (step 7), and never changes source. Policy lives in the shared contracts: states, outcomes, and [state precedence](../../contracts/lifecycle.md#state-precedence) in [lifecycle.md](../../contracts/lifecycle.md), artifact metadata, skips, evidence, and invalidation in [artifacts.md](../../contracts/artifacts.md), and authorization and unavailable capabilities in [safety.md](../../contracts/safety.md). Follow them; do not restate them here.

## Steps

1. **Select the feature explicitly.** If the request names one feature, use it. If more than one feature could match, or none is named, ask the user to choose, or report an explicit aggregate over the features you list and say so. Never silently choose the most recent, newest, first, or best-matching feature.
2. **Read what exists.** Read artifact metadata and contents in the feature directory and the repository revision state. Report what is present and what is missing; no artifact is required.
3. **Separate skips from gaps.** A recorded skip in the definition metadata is a valid deliberate skip, never a missing artifact. An absent artifact without a recorded skip is a missing prerequisite. A draft artifact does not establish its state.
4. **Resolve the state by precedence.** Active blockers outrank progress, so an unresolved blocker means `blocked` even when chunks are complete. Existing execution outranks skipped or absent planning files, so recorded progress is at least `executing`. Partially complete chunks are `executing`. Completed execution with every chunk done is `implemented`, and stays `implemented` without current verification. Otherwise use `defined`, `assessed`, or `planned` from the artifacts present.
5. **Judge `verified` strictly.** `verified` requires current evidence with outcome `verified` for every required criterion, and for high risk a current review record with outcome `verified` per affected risk. Evidence with outcome `failed`, `blocked`, or `unverified` does not satisfy a criterion. Judge currency by recomputing each [input fingerprint](../../contracts/artifacts.md#invalidation) and comparing it with the recorded one; a missing or uncomputable required fingerprint is unverified, not guessed current. Evidence that predates a change to source, requirements, configuration, or recorded revision, or whose fingerprint differs, is stale, not current: list it and report `implemented`, with re-verification as the next action. A checkbox or an existing file is not evidence.
6. **Never generate evidence.** Do not run checks, simulate results, upgrade or re-label outcomes, or write a verification. Do not estimate or fabricate metrics, percentages, durations, or progress numbers; report only recorded counts and facts.
7. **Report in chat.** Follow [chat reports](../../contracts/lifecycle.md#chat-reports): give a short, plain-language report in the response, using [status-template.md](references/status-template.md). Write a report file only when the user explicitly requests one, and only that file. Honor an explicitly named path; otherwise use the [local workflow storage](../../contracts/artifacts.md#local-workflow-files) location (`.sdlc/<feature-id>/status-report.md` for one feature, `.sdlc/_reports/status-report.md` for an aggregate). Check for collisions before writing. Include a `Model tier` line: the recommended tier for this phase from the [model-selection router](../../contracts/model-selection.md#router), with its reason and `not applied` unless the harness applied it. It is advisory only.
8. **Name the next valid action.** One next phase per feature, following lifecycle routing: resolve the blocker, execute, verify, re-verify, or ask the user. State the limitations of the report: what was not run and how currency was judged.

## Stop and ask

- The feature is ambiguous and the user has not chosen a feature or approved an aggregate.
- Evidence about state conflicts in a way the precedence rules do not resolve.
