---
name: sdlc-status
description: Use when asked for feature state, blockers, stale evidence, recorded tracking, or the next valid action.
---

# Status

This phase is read-only unless the user explicitly requests a report file; never change source or create, update, or repair `status.json`, even for a requested report. The Tracking write exception does not apply. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md).

## Steps

1. **Select explicitly.** Use the named feature. For ambiguous or unnamed features, ask or report an explicit aggregate over listed features; never silently pick the newest, first, or best match.
2. **Read canonical records.** Inspect existing artifacts, metadata, revision, blockers, and skips. No artifact is required for a status report. An absent artifact with a valid recorded skip is not missing; otherwise report the missing prerequisite. Drafts do not establish completed phases.
3. **Resolve state.** Apply [state precedence](../../contracts/lifecycle.md#state-precedence): active blockers win; existing execution outranks absent planning; partially complete chunks are `executing`; all chunks complete is `implemented` without current verification. Earlier progress follows complete definition, assessment, or strategy records and valid skips.
4. **Check verification currency.** Recompute required input fingerprints against recorded dependency scopes. Missing or uncomputable fingerprints leave evidence unverified. Stale evidence returns a completed implementation to `implemented`; `verified` requires every criterion and required risk review to have current passing evidence. Never run checks or generate/upgrade evidence here.
5. **Read tracking last.** Then read `status.json` using the helper's [read mode](references/status-tracking.md) or directly. Missing, malformed, or unsupported JSON is a tracking limitation, not a prerequisite. Mark stale/conflicting snapshots and report canonical-supported state instead. Report recorded models, usage, and counts only; never estimate missing metrics or reconstruct history.
6. **Report.** Use [chat reports](../../contracts/lifecycle.md#chat-reports) and the compact [status guide](references/status-template.md): state, basis, blockers/skips/staleness, tracking limitations, and one next valid action per feature. Write only a requested report file, honoring the user's path or [default storage](../../contracts/artifacts.md#local-workflow-files), after collision checks.

## Stop and ask

Stop for ambiguous feature selection unless reporting an explicit aggregate, or state conflicts the precedence rules cannot resolve.
