---
name: sdlc-strategize
description: Use when a definition and assessment need an ordered implementation plan with requirement coverage, dependencies, checks, gates, and recovery.
---

# Strategize

Write only `strategy.md` and automatic tracking; never change source. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md). Use the [strategy template](references/strategy-template.md) as a compact content guide.

## Steps

1. **Check inputs.** Read the definition and assessment, honoring recorded skips under [routing](../../contracts/lifecycle.md#routing). Missing prerequisites stop planning; draft or provisional inputs cannot greenlight execution.
2. **Cut chunks.** Each chunk has scope, requirement IDs, earlier dependencies, acceptance evidence, a check, and a gate. Map every requirement and acceptance criterion to chunks and checks; do not invent missing IDs.
3. **Order the work.** Give a single-agent order satisfying dependencies, with a baseline chunk when needed and final integration. Delegation and parallel work are not required; the harness handles orchestration.
4. **Preserve validation.** Use checks discovered in repository configuration, instructions, or assessment. Unknown checks need a resolution; unavailable checks stay unverified. Do not weaken or drop assessed checks or risk-specific review for any affected risk. Gates describe required evidence, not claimed results.
5. **Plan recovery.** On failure, stop at the gate, diagnose, and fix forward or ask. Preserve unrelated/overlapping edits and require authorization for destructive recovery. Resume from recorded evidence in `execution.md`, rechecking changed inputs; progress belongs there, not in the plan.
6. **Report.** State the path, chunk order, unknowns, and next phase using [chat reports](../../contracts/lifecycle.md#chat-reports). Execution needs a complete, current, approved plan.

## Tracking

Once the feature is selected unambiguously and its directory found, automatically record run start before step 1 and run end when control permits, including drafts, blocked results, and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Before the run end, record the model that did the work as a `usage` event ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state.

## Stop and ask

Stop for missing, draft, or provisional prerequisites, missing requirement IDs or checks, or missing authorization.
