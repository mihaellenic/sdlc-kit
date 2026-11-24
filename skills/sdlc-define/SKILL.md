---
name: sdlc-define
description: Use when a change request needs requirements, acceptance criteria, scope, complexity, risk, and lifecycle routing before implementation.
---

# Define

Write only `definition.md` and automatic tracking; never change source. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md). Use the [definition template](references/definition-template.md) as a compact content guide, not mandatory boilerplate.

## Steps

1. **Discover.** Read local instructions, repository configuration, and relevant context. Record observed facts with sources; never invent a stack, command, or convention.
2. **Select the feature.** Use `.sdlc/<feature-id>/` unless the user chose otherwise. Check for collisions and existing matches before writing; ask if ambiguous. Revise an existing definition with an incremented version rather than overwriting silently.
3. **Clarify intent.** Ask about unresolved behavior, success criteria, scope, and authorization, following [decision ownership](../../contracts/lifecycle.md#decision-ownership). For unresolved answers, follow [unresolved definitions](../../contracts/lifecycle.md#unresolved-definitions): write an authorized draft with pending criteria, then stop and wait for the user. A draft is not `defined` and cannot start execution.
4. **Decide technical details.** Decide technical and architectural choices within scope and record material choices with a one-line reason under “Decisions made for you.”
5. **Specify behavior.** Assign requirement and acceptance-criterion IDs, linking each criterion to a requirement. State measurable pass conditions and how to check them; unknown checks or metrics stay explicit, not invented.
6. **Bound the change.** Record in scope, out of scope, assumptions, and unresolved items with their consequences.
7. **Estimate and route.** Record complexity and risk with a reason for each. Derive routing and deliberate skips from the lifecycle table. Follow [unknown risk](../../contracts/lifecycle.md#unknown-risk): assessment next, routing provisional, no shortcut or assumed review level.
8. **Report.** Give the artifact path, unresolved decisions, and next phase using [chat reports](../../contracts/lifecycle.md#chat-reports). Do not claim implementation or verification.

## Tracking

Once step 2 selects the feature directory unambiguously, automatically record run start before the remaining steps and run end when control permits, including drafts and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Before the run end, record the model that did the work as a `usage` event ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion, and a draft is not `defined`. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state.

## Stop and ask

Stop for an ambiguous feature, unresolved user-owned intent, or missing authorization. Technical choices alone do not require an ask.
