---
name: sdlc-execute
description: Use when an approved definition and required planning are ready for implementation, or interrupted execution needs reconciliation with current files and evidence.
---

# Execute

Implement within the approved definition and record progress in `execution.md`. Execution establishes `implemented`, not the `verified` workflow state. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md). Use the [execution template](references/execution-template.md) as a compact content guide.

## Steps

1. **Check prerequisites.** Read the current approved `definition.md` as the source of intent on every path, plus `assessment.md` and `strategy.md` unless their skips are recorded. [Definition-only execution](../../contracts/lifecycle.md#definition-only-execution) needs low-risk trivial work and both skips. Never infer a skip from an absent file or invent planning artifacts. A missing prerequisite, draft, provisional, stale, or unapproved artifact stops execution. Re-route if complexity or risk changed.
2. **Reconcile before any edit.** Inspect revision and dirty-worktree context. Preserve unrelated and overlapping user edits. On resume, compare recorded chunks with current files and evidence; do not trust complete marks or checkboxes. Reopen invalidated chunks and record the reconciliation.
3. **Record the baseline.** Run available checks discovered from configuration or approved planning; record [evidence](../../contracts/artifacts.md#evidence-record), including timestamps and required input fingerprints. Keep failures and unavailable checks visible as failed, unverified, or blocked; never simulate results.
4. **Implement bounded chunks.** Follow strategy order, or small checkable chunks when strategy is skipped. After each chunk, run its named check and record changes, requirement coverage, attempts, and evidence. Stop at a failing gate to diagnose and fix within scope; retry mechanics belong to the harness. A retry is not a pass without current evidence. Do not expand scope or weaken tests/gates; expectation changes need an approved requirement and recorded justification.
5. **Compare failures.** Record command, output, and suspected cause. Investigate changed causes or expanded impact; the same test name does not establish the same failure. A baseline failure is never passing evidence. Stop for user-edit conflicts or fixes needing new scope/authorization.
6. **Report.** State chunks completed, check outcomes, blockers/limitations, and next phase using [chat reports](../../contracts/lifecycle.md#chat-reports). Hand off to verify; never report the feature `verified` from execution.

## Tracking

Once the feature is selected unambiguously and its directory found, automatically record run start before step 1 and run end when control permits, including blocked, failed, and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Record the model of each attempt as attempt-scoped `usage` ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state. Record chunk attempt start and end at the actual gate-attempt boundaries; a retry is a new attempt with a new attempt ID, and a resume of the same observation reuses IDs. Link existing evidence in `execution.md` by reference: tracking is not evidence. Record an actual model or usage only when the harness exposes it; requested or assumed models are not observations. Baseline and verification checks are not execution-gate attempts.

## Stop and ask

Stop for invalid prerequisites, unresolved user-owned behavior/scope/authorization, user-edit conflicts, or a failure requiring scope expansion or an unauthorized action. Follow the safety contract for commits, installs, publishing, and destructive actions.
