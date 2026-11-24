---
name: sdlc-assess
description: Use when a definition needs repository impact assessment, especially for unverified risk labels, unknown risk, authentication, access control, data, or shared code.
---

# Assess

Write only `assessment.md` and automatic tracking; never change source or the definition. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md). Use the [assessment template](references/assessment-template.md) as a compact content guide.

## Steps

1. **Check the definition.** Read requirements and scope. Treat complexity and risk labels as claims to verify, not facts.
2. **Discover impact.** Search affected code, callers, consumers, configuration, tests, and docs. Record observations with file or command references; never invent facts or validation commands.
3. **Estimate again.** Record affected areas, risks, unknowns, and observed complexity/risk with reasons. Observed impact overrides the original label. Re-route using [routing](../../contracts/lifecycle.md#routing); identify invalidated skips and risk-specific review for each affected risk.
4. **Name validation.** Name the checks that will later produce evidence, from observed project commands and tests, plus checks the impact demands (for example a negative test for each affected risk). Do not run them to claim results. If a check cannot run here (command execution unavailable), mark it unverified, state the limitation, and never simulate output or claim it passed.
5. **Resolve uncertainty.** Follow [unknown risk](../../contracts/lifecycle.md#unknown-risk) and [unresolved definitions](../../contracts/lifecycle.md#unresolved-definitions). Keep provisional or unresolved assessments draft; do not greenlight execution. If scope or routing contradicts the definition, request its revision rather than editing it.
6. **Report.** State the artifact path, changed estimates/routing, unresolved items, and next phase using [chat reports](../../contracts/lifecycle.md#chat-reports).

## Tracking

Once the feature is selected unambiguously and its directory found, automatically record run start before step 1 and run end when control permits, including drafts, blocked results, and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Before the run end, record the model that did the work as a `usage` event ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state.

## Stop and ask

Stop for a missing definition, ambiguous feature, unresolved user-owned question or risk, conflicting scope/routing, or missing authorization.
