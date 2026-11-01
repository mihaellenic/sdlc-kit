---
name: sdlc-strategize
description: Use when a definition and assessment exist and the work must be broken into an ordered, executable chunk plan with dependencies, requirement IDs, validation gates, and recovery before any source is changed.
---

# Strategize

Turn the definition and assessment into an ordered plan that one agent can execute alone. Writes only `strategy.md`; never change, edit, or modify source. Policy lives in the shared contracts: routing, skips, and drafts in [lifecycle.md](../../contracts/lifecycle.md), artifact metadata and evidence fields in [artifacts.md](../../contracts/artifacts.md), authorization and capability limits in [safety.md](../../contracts/safety.md). Follow them; do not restate them here.

## Steps

1. **Check inputs.** Read `definition.md` and `assessment.md`. A missing input without a recorded skip is a missing prerequisite: stop and ask. If either is `draft` or the routing is provisional, record the plan as `draft` and do not start or greenlight execution; re-check [routing](../../contracts/lifecycle.md#routing) and ask the user.
2. **List requirements.** Take each requirement ID and acceptance criterion from the definition. Do not invent IDs; if none exist, say so and ask.
3. **Cut chunks.** Each chunk is a small, separately checkable unit with: scope (what it may touch), requirement IDs, depends on (earlier chunks only), acceptance evidence (what observation will show it done, as an [evidence record](../../contracts/artifacts.md#evidence-record) later in `execution.md` and `verification.md`), a check, and a gate. Include a baseline chunk first when pre-existing failures must be recorded. Put integration last.
4. **Order for one agent.** Give a total order that satisfies every dependency and works single-agent. Independent chunks may be marked as optional parallel candidates; the plan must never require delegation, parallel work, or a task-list tool. Progress is tracked in `execution.md`, not in this plan.
5. **Name checks.** Take each check from repository configuration, instructions, or the assessment's required checks; never invent a command, path, or stack. If unknown, write the check as unknown and what would settle it. Gates name the check that will produce evidence; never claim or simulate results. A check that cannot run here is unverified, with the limitation stated. Do not weaken, drop, or remove an assessed check to make the plan easier.
6. **Preserve reviews.** Carry every risk-specific review named in the assessment as a gate for each affected risk, and place it after the chunks it covers. Do not replace it with a standard review.
7. **Cover and recover.** Map every requirement to at least one chunk and one check. Write a recovery procedure: on a failed gate stop, diagnose, and fix forward or ask; checkpoint, revert, reset, or discard only when the user authorizes it ([safety.md](../../contracts/safety.md)); never use destructive recovery or touch unrelated edits. Say how an interrupted run resumes from the last chunk with recorded evidence.
8. **Report.** Follow [chat reports](../../contracts/lifecycle.md#chat-reports) and state the path written, chunk count and order, unknowns, and the next phase: execution only when the plan is complete and approved. Include a `Model tier` line: the recommended tier for this phase from the [model-selection router](../../contracts/model-selection.md#router), with its reason and `not applied` unless the harness applied it. It is advisory only.

## Tracking

Once the feature is selected unambiguously and its directory found, record run start before step 1 and run end when control permits, including drafts, blocked results, and early exits, through the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception); fields and events are in [artifacts.md](../../contracts/artifacts.md#feature-status-tracking) and usage handling in [status-tracking.md](../sdlc-status/references/status-tracking.md). Read each boundary clock at that moment; never estimate, round, or backfill a timestamp ([guide](../sdlc-status/references/status-tracking.md#boundary-clocks-and-phase-outcomes)). Before the run end, record the model that did the work as a `usage` event ([recording the model](../sdlc-status/references/status-tracking.md#recording-the-model)). A start is not completion. A hard-interrupted run stays open: never fabricate an end. If the writer is denied, unavailable, or not usable before the feature is selected, say tracking unavailable; never claim it persisted, bypass the denial, or install anything. Tracking never satisfies a gate or upgrades state.

## Roles

Delegation is optional and capability-based: use it only if the harness offers it, naming the capability needed (such as security reading) and not a specific agent. Without delegation, the plan stays single-agent and the limitation is recorded.

## Template

Write `strategy.md` using [strategy-template.md](references/strategy-template.md). Keep it as short as the change allows.

## Stop and ask

- The definition or assessment is missing, draft, or provisional.
- A requirement has no identifier or no check can be identified.
- The plan would need authorization the user has not given.
- Never stop to ask about a technical choice: decide it and record it in `strategy.md` ([decision ownership](../../contracts/lifecycle.md#decision-ownership)).
