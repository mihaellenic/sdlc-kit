---
name: sdlc-define
description: Use when a change request needs requirements, measurable acceptance criteria, scope, complexity, risk, and routing recorded before assessment or implementation, especially when the request is vague or the repository is unfamiliar.
---

# Define

Turn a request into a `definition.md` that later phases can rely on. This phase writes only that file and never changes source or runs implementation. Policy lives in the shared contracts: states, routing, and skips in [lifecycle.md](../../contracts/lifecycle.md), artifact location and metadata in [artifacts.md](../../contracts/artifacts.md), authorization and capability limits in [safety.md](../../contracts/safety.md). Follow them; do not restate them here.

## Steps

1. **Discover.** Read local instructions, the README, configuration, and existing feature directories. Record only what you observed, with its source. Never invent a stack, command, file format, or convention; an unknown stays unknown.
2. **Choose the feature directory.** Use `.sdlc/<feature-id>/` at the project root unless the user explicitly chooses another location, following the [storage and migration rules](../../contracts/artifacts.md#feature-directory). Check for collisions first, including existing features stored elsewhere: if an existing feature could match, ask the user to choose rather than selecting one, and never overwrite an existing `definition.md` without saying so; revise it with an incremented version instead.
3. **Resolve ambiguity.** Ask about every consequential unknown: what is wanted, what success means, what is excluded, who is affected, and what any ambiguous action word such as "ship" authorizes. Batch related questions, with no fixed question cap, and offer a default the user can accept. Use the harness question tool if one exists, otherwise ask in chat. Delegating decisions to you does not make them known. If consequential answers are still missing, follow [unresolved definitions](../../contracts/lifecycle.md#unresolved-definitions): when writing is authorized, record a draft with the unresolved list and pending criteria, otherwise ask before writing. Then stop and wait for the user's answers; ask no further questions and start no later phase. Never mark a draft complete or the feature defined, and never start execution from it.
4. **Write requirements.** Give each requirement an ID. Give each acceptance criterion an ID, the requirement it supports, and an observable pass condition. If a criterion cannot yet be made measurable, mark it pending with the question that would settle it; do not fabricate a metric. Name how each could be checked, or state that no check is known.
5. **Fix scope and assumptions.** List in scope and out of scope. Record each assumption as confirmed or unresolved, with the consequence if wrong.
6. **Classify and route.** Choose complexity and risk with a one-line reason each, using the classification terms in [lifecycle.md](../../contracts/lifecycle.md). When risk is unknown, follow [unknown risk](../../contracts/lifecycle.md#unknown-risk): no shortcut, mark routing provisional, and name a provisional assessment as the next phase; do not choose a review level yet. Otherwise derive routing from the lifecycle table and record any skip in the metadata as the artifact contract requires. Re-route if either value changes later.
7. **Report.** State the path written, unresolved items, and the next phase. Do not claim anything is implemented or verified. Include a `Model tier` line: the recommended tier for this phase from the [model-selection router](../../contracts/model-selection.md#router), with its reason and `not applied` unless the harness applied it. It is advisory only.

## Template

Write `definition.md` using [definition-template.md](references/definition-template.md). Keep it as short as the request allows.

## Stop and ask

- The request has several plausible feature matches.
- A requirement, criterion, or risk depends on an unanswered question.
- A step would need authorization the user has not given.
