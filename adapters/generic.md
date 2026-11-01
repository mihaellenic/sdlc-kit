# Generic adapter

Use this adapter when the harness has no native adapter in this kit, or when a native adapter's mapping does not hold in your session. It makes no native discovery or tool-name claims. It maps capabilities, not tool names, and defines the fallbacks every other adapter inherits.

Lifecycle behavior is defined only by the authoritative shared contracts: [lifecycle](../contracts/lifecycle.md), [artifacts](../contracts/artifacts.md), and [safety](../contracts/safety.md). This adapter never changes them. Local governing instructions and the harness's actual tool permissions still apply and outrank any mapping here.

## Capability mapping

| Capability | Mapping | Fallback |
| --- | --- | --- |
| Discovery | Any mechanism that lets the agent read a skill's `SKILL.md`. Nothing is assumed about automatic discovery or invocation names. | The user or agent opens `<bundle-root>/skills/<skill>/SKILL.md` by absolute path, and resolves each relative reference against the directory of that physical file (for example `../../contracts/lifecycle.md` is `<bundle-root>/contracts/lifecycle.md`). |
| File reading | Whatever read or view capability the harness offers. | Ask the user to paste file contents; record that content as user-supplied and unchecked. |
| File editing | Whatever edit, write, or patch capability the harness offers. | Propose exact changes in chat for the user to apply; do not report them as applied. |
| Search | Whatever file-listing or content-search capability the harness offers. | Read directories and files directly, or ask the user for search results; state that the search was partial. |
| Command execution | Whatever capability runs commands in the user's environment, under its permissions. | Record every check that needs a command as `unverified` or `blocked` with the limitation. There is no fallback that produces evidence. |
| Questions | An interactive question capability if offered. | Ask in chat, stop, and wait for the answer; never assume one. |
| Task tracking | A task-list capability if offered. | A checklist inside the phase artifact, updated as work proceeds. |
| Delegation | Optional. Use a delegation capability only when offered and authorized; used for delegated execution only when the user chooses it (Execution mode in Model selection). | Single-agent sequential work; the lifecycle never requires delegation. |
| Evidence collection | Evidence records from real runs and real observations, in the form [artifacts](../contracts/artifacts.md) defines. | Observations from reading, labeled as reading; checks that could not run stay `unverified` or `blocked`. |

## Fallback rules

- Questions go to chat when no question capability exists; wait for the answer.
- Task tracking falls back to an artifact checklist; single-agent work replaces delegation, in order.
- Without command execution, never simulate output, never infer a pass from earlier runs, and never fabricate evidence. Mark each affected check `unverified` or `blocked` with its limitation. The affected work cannot be reported as verified.
- A fallback may reduce convenience; it may not reduce a check, a review, or an authorization. If a mapping is unclear, stop and ask rather than assume.

## Permission boundaries

When a skill, file, or capability is denied, it stays denied. Never load or read the skill's `SKILL.md` or its references by an alternate route (direct reading, shell, pasted copy, a manual load from the bundle root), never delegate the denied action to a subagent or another session, and never use another tool to reach the same effect. Reading a denied skill by hand is the same bypass as invoking it.

The governing permission must be changed through an authorized mechanism: the harness's own permission mechanism. Chat consent alone is not sufficient, because a conversational "yes" does not alter the configured rule. After the change is made, retry the allowed route (the normal native route first). If it stays denied, report the phase as `blocked` and stop. A permission that asks (rather than denies) is resolved through its normal prompt, not around it.

## Manual setup

There is no installer. Place the complete bundle (`skills/`, `contracts/`, `adapters/`, `README.md`) in one directory, then:

1. Obtain explicit user permission before creating, copying, or editing anything.
2. Confirm the destination does not exist (or that no `sdlc-*` skill name or `contracts` directory is already there); never overwrite.
3. Run `python3 <bundle-root>/scripts/validate_kit.py <bundle-root>` if the script is available, or compare the directory listing with the README.
4. Give the harness the absolute bundle root and ask it to read skills from there. Symlinks and wrappers are not assumed to change the base path that relative references resolve against; use physical absolute paths.

## Model selection

The tier recommendation is defined only in [model-selection](../contracts/model-selection.md); this adapter adds example model families and never changes the contract.

- The recommendation is advisory. It never switches a model, never authorizes delegation, and never overrides the user's or the harness's model setting. Only the user's choice in Execution mode authorizes delegation.
- The router runs even when this harness cannot select models. The tier is still reported, labeled `not applied`. Whether and how a generic harness lets a skill choose a model is not documented here.
- Execution mode: the user's choice between in-line and delegated execution is defined in [model-selection](../contracts/model-selection.md#execution-mode). Delegated execution uses this adapter's delegation capability. A generic harness may or may not let you choose a model for a delegate; nothing is assumed about it. Where it does not, delegation runs on the harness default model and the tier is recorded `not applied`.
- The families below are examples that may go stale. They are not requirements, and the contract names none of them.

- Anthropic families (examples): opus is `frontier`, sonnet is `standard`, haiku is `low-cost`. Family names as known on 2026-10-31; not re-checked against model documentation in this change.
- GPT-side families (examples): astra is `frontier`, sol is `standard`, luna is `low-cost`. User-supplied, not checked; supplied 2026-10-31. No date-checked claim is made for them.
- A generic harness may offer other families; map the three tiers to what it offers.

## Status tracking

Optional capabilities for the per-feature `status.json` record. The record, its permission, and the helper are defined only in [artifacts](../contracts/artifacts.md#feature-status-tracking), [lifecycle](../contracts/lifecycle.md#tracking-write-exception), and the [tracking helper guide](../skills/sdlc-status/references/status-tracking.md); this adapter restates none of them and changes none.

- Clock: a trustworthy UTC clock source for timestamps and elapsed time. None is assumed; without one, timestamps and elapsed time stay unknown.
- Telemetry: whether the harness exposes the actual model ID, token counts, or cost for a session or delegate is not assumed. Record only what is actually exposed. A recommended tier is never an observed model; the two are recorded apart.
- Safe persistence: the bundled standard-library helper writes `status.json` by atomic rename of a temporary sibling (best effort, no crash-durability guarantee). It needs `python3`, the command execution capability, and a permitted write to the selected feature directory.
- When any of these is unavailable, say "tracking unavailable" and continue the phase. Record unknown values with their reasons. Never invent, estimate, or look up timestamps, durations, models, tokens, or cost. Never install anything, and never bypass a denied write (see Permission boundaries). Canonical artifacts and gates are unaffected.
- No native tracking support or telemetry is claimed. Runtime behavior is untested here; treat every item as unconfirmed until a user checks it in their own session.

## Sources

No native source applies; this adapter is harness-neutral. Documentation check date for the native adapters: 2026-10-31.

## Untested

This generic mapping was exercised only as a text simulation of the fallbacks (see `tests/scenarios.md`) and structural checks. It was not tested in any real harness.
