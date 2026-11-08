---
name: sdlc-verify
description: Use when implementation needs checking against every requirement with current evidence, including stale results, unavailable checks, or high-risk review.
---

# Verify

Writes only `verification.md` and automatic tracking; never change source to force passing checks. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md). Use the [verification template](references/verification-template.md) as a compact content guide.

## Steps

1. **Check inputs.** Read `definition.md`, `execution.md`, and applicable planning artifacts. Stop for missing, draft, stale, or ambiguous inputs. Require `implemented` first: every chunk complete. Do not require legacy `spec.md` or `tasks.md`.
2. **Set scope.** Cover every requirement and acceptance criterion by default. Record any narrowed scope and reason; excluded items stay `unverified` and cannot support overall verification.
3. **Check currency.** Compare candidate evidence with current inputs under [invalidation](../../contracts/artifacts.md#invalidation): recompute required fingerprints over their dependency scope. Stale, missing, or uncomputable evidence stays `unverified`. Checkboxes and file existence do not prove behavior or TDD chronology.
4. **Run fresh checks.** Use repository-configured or approved checks and record [evidence records](../../contracts/artifacts.md#evidence-record). Never simulate output; unavailable checks stay `unverified` or `blocked` with limitations. Observed behavior is required unless the requirement is about file content itself, where a recorded read can suffice. A baseline failure is not passing evidence.
5. **Map and review.** Map every requirement and criterion to evidence, outcome, and limitation. For high risk, apply the [risk-specific review gate](../../contracts/lifecycle.md#risk-specific-review-gate): one current review record per affected risk. A reviewer's claim without a record does not count.
6. **Decide and report.** Overall `verified` requires current passing evidence for all required criteria and reviews. Any `failed`, `blocked`, or `unverified` required item cannot support overall `verified`; report the worst outcome and limiting items. User waivers do not upgrade evidence. State scope, limits, and next action using [chat reports](../../contracts/lifecycle.md#chat-reports); fixes return to execute.

## Tracking

Automatically record phase run boundaries and usage, not chunk attempts, using the [tracking procedure](../sdlc-status/references/status-tracking.md#automatic-phase-recording) under the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception), including early exits. Tracking is not evidence and is excluded from input fingerprints. The [record contract](../../contracts/artifacts.md#feature-status-tracking) defines events and fields.

## Stop and ask

Stop for invalid prerequisites, unresolved scope/feature selection, or checks needing new authorization. Report failed checks without editing source or weakening tests.
