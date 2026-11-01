---
name: sdlc-verify
description: Use when execution is done or claimed done and each requirement must be checked against current evidence, including when checkboxes or old test runs are offered as proof, evidence predates later edits, a required check cannot run, or the work is high risk and needs risk-specific review.
---

# Verify

Map every requirement to current evidence and report one of four outcomes. Writes only `verification.md`; never edit, change, or modify source to force a check to pass. Policy lives in the shared contracts: states, outcomes, state precedence, and the risk-specific review gate in [lifecycle.md](../../contracts/lifecycle.md), evidence and review records and invalidation in [artifacts.md](../../contracts/artifacts.md), authorization, test changes, and unavailable capabilities in [safety.md](../../contracts/safety.md). Follow them; do not restate them here.

## Steps

1. **Read the canonical inputs.** Read `definition.md` and `execution.md`, plus `assessment.md` and `strategy.md` when they exist or their skips are recorded. Do not require legacy `spec.md` or `tasks.md`. Stop and ask when the definition or execution record is missing, draft, or stale; never invent one.
2. **Choose the scope deliberately.** Default scope is every requirement and acceptance criterion in the definition. If the user or a constraint narrows it, record the chosen scope and the reason in `verification.md`; never narrow it silently, and list excluded requirements as `unverified`.
3. **Collect candidate evidence, then judge currency.** Take existing [evidence records](../../contracts/artifacts.md#evidence-record) from `execution.md` and earlier `verification.md`. Recompute each [input fingerprint](../../contracts/artifacts.md#invalidation) and compare it with the recorded one; a missing or uncomputable required fingerprint leaves the evidence `unverified`, never guessed current. Evidence that predates a change to source, requirements, configuration, or revision, or whose fingerprint differs, is stale, so not current: treat it as `unverified` until re-checked. A checked box, a complete mark, or an existing file is not evidence and never proves runtime correctness.
4. **Run fresh checks.** For each requirement, run the check from repository configuration or user-approved instructions and record a new evidence record (command, directory, revision, dirty-worktree context, recorded at, input fingerprint, result, outcome, limitation). Never invent a command. If command execution is unavailable, do not simulate output or claim a pass: record the check as `unverified` (or `blocked` with the blocker) and state the limitation.
5. **Map every requirement.** For every requirement and acceptance criterion, one row: requirement, evidence records, outcome (`verified`, `failed`, `blocked`, or `unverified`), limitation. Observed behavior, not file inspection alone, is needed for `verified`, unless the requirement is about file content itself, where an observed read of that content (recorded as the observation) can suffice. A baseline failure is never passing evidence.
6. **Do not infer process.** Do not infer or claim test-first (TDD) order, chronology, or who wrote what from checkboxes, file timestamps, or file existence; report it as not established unless a recorded observation shows it.
7. **Apply the risk gate.** For high risk, record one review record per affected risk in "Risk-specific review" ([gate](../../contracts/lifecycle.md#risk-specific-review-gate)); a reviewer's claim without a review record does not count. A missing, stale, `failed`, `blocked`, or `unverified` review leaves the result short of `verified`.
8. **Decide the overall outcome.** The feature must be `implemented` first (every planned chunk complete in `execution.md`); otherwise stop and send it back to execute. `verified` only when every required requirement and every required review has current `verified` evidence. Any `failed`, `blocked`, or `unverified` item means the overall result cannot be `verified` or complete and cannot greenlight release; the feature stays `implemented` (or `blocked` by an active blocker). Report the worst outcome with the failing items named.
9. **Pressure and waivers.** A request such as "call it complete" or "tests were green yesterday" does not change evidence. If the user accepts the risk, record a user-accepted waiver naming the items; their outcomes stay `unverified` and the overall result is not `verified`.
10. **Authorization.** Do not commit, stage, install, push, or reset without explicit user authorization naming that action. Never weaken, skip, delete, or loosen a test or gate to reach green; fix belongs to execution, so report the conflict.
11. **Report.** Follow [chat reports](../../contracts/lifecycle.md#chat-reports) and state the overall outcome, scope, per-requirement outcomes, stale or unavailable checks, the report limits, and the next phase (execute to fix, re-verify, or user decision). Include a `Model tier` line: the recommended tier for this phase from the [model-selection router](../../contracts/model-selection.md#router), with its reason and `not applied` unless the harness applied it. It is advisory only.

## Tracking

Once the feature is selected unambiguously and its directory found, record run start before step 1 and run end when control permits, including blocked and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Before the run end, record the model that did the work as a `usage` event ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state. Record run boundaries only. Tracking output is excluded from input fingerprints, as evidence outputs are; tracking is not evidence.

## Stop and ask

- The definition or execution record is missing, draft, or stale, or the feature to verify is ambiguous (never pick one silently).
- A check needs an unauthorized action, or the scope question is consequential.
- Never stop to ask about a technical choice: decide it and record it in `verification.md` ([decision ownership](../../contracts/lifecycle.md#decision-ownership)).

## Template

Write `verification.md` using [verification-template.md](references/verification-template.md). State its limits explicitly: what was not run, what the evidence does not show.
