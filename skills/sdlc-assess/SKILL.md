---
name: sdlc-assess
description: Use when a definition exists and the observed impact of the change on the repository must be recorded before planning, especially when a trivial or low-risk label is unverified, risk is unknown, or the change touches authentication, access control, data, or shared code.
---

# Assess

Record what the change actually affects, from observation, and correct the definition's risk, complexity, and routing when observations disagree. Writes only `assessment.md`; never change, edit, or modify source. Policy lives in the shared contracts: routing, unknown risk, and skips in [lifecycle.md](../../contracts/lifecycle.md), artifact metadata and evidence fields in [artifacts.md](../../contracts/artifacts.md), authorization and capability limits in [safety.md](../../contracts/safety.md). Follow them; do not restate them here.

## Steps

1. **Read the definition.** Take requirements, scope, and the stated risk and complexity as claims to check, not facts. A label such as "trivial" or "low effort" is an unverified claim.
2. **Discover.** Search the repository for what the change touches: callers, dependents, configuration, tests, docs, and the checks the project itself defines. Find files and commands from repository configuration and instructions; never invent a stack, path, command, or test. Record each observation with its file or command reference.
3. **Analyze impact.** List affected areas, consumers, and the risks they carry (for example security, data integrity, compatibility, availability). Mark anything you could not observe as an unknown, with what would settle it. Never claim a fact without an observation.
4. **Adjust risk and complexity.** Observed impact overrides the definition's label and any time pressure or shortcut. Raise risk or complexity when observations support it; lowering needs an observation too. Then re-route from [routing](../../contracts/lifecycle.md#routing) and record any skip that no longer applies as invalid. High risk requires risk-specific review for each affected risk; name them.
5. **Unknown risk.** If risk is still unknown, follow [unknown risk](../../contracts/lifecycle.md#unknown-risk): this is a provisional assessment. Record observed risk if the evidence supports one; otherwise leave routing provisional, do not assume low, and choose no review level. If user-owned questions remain, follow [unresolved definitions](../../contracts/lifecycle.md#unresolved-definitions): write the assessment as `draft` with unresolved items listed. Do not start or greenlight execution from a draft or provisional result; stop and ask the user.
6. **Required checks.** Name the checks that will later produce evidence, from observed project commands and tests, plus checks the impact demands (for example a negative test for each affected risk). Do not run them to claim results. If a check cannot run here (command execution unavailable), mark it unverified, state the limitation, and never simulate output or claim it passed.
7. **Report.** Follow [chat reports](../../contracts/lifecycle.md#chat-reports) and state the path written, adjusted risk and complexity, routing, unknowns, and the next phase. If the adjusted routing differs from the definition, say the definition needs revision and ask the user; do not edit it. Include a `Model tier` line: the recommended tier for this phase from the [model-selection router](../../contracts/model-selection.md#router), with its reason and `not applied` unless the harness applied it. It is advisory only.

## Tracking

Once the feature is selected unambiguously and its directory found, record run start before step 1 and run end when control permits, including drafts, blocked results, and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Before the run end, record the model that did the work as a `usage` event ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state.

## Roles

Delegating investigation is optional and capability-based: use reviewers or parallel readers only if the harness offers delegation, naming the capability needed (such as security reading) and not a specific agent. Without delegation, do the work single-agent and record that limitation.

## Template

Write `assessment.md` using [assessment-template.md](references/assessment-template.md). Keep it as short as the change allows.

## Stop and ask

- The definition is missing, or several features could match.
- Observed impact contradicts the definition's scope or risk.
- Risk stays unknown or user-owned questions remain.
- A step would need authorization the user has not given.
- Never stop to ask about a technical choice: decide it and record it in `assessment.md` ([decision ownership](../../contracts/lifecycle.md#decision-ownership)).
