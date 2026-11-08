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
| Delegation | Optional, under the harness's permissions and user instructions. No model selection or execution-mode prompt is required by the kit. | Single-agent sequential work; the lifecycle never requires delegation. |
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

## Status tracking

Optional capabilities for the per-feature `status.json` record. The record, its permission, and the helper are defined only in [artifacts](../contracts/artifacts.md#feature-status-tracking), [lifecycle](../contracts/lifecycle.md#tracking-write-exception), and the [tracking helper guide](../skills/sdlc-status/references/status-tracking.md); this adapter restates none of them and changes none.

- Clock: a trustworthy UTC clock source for timestamps and elapsed time. None is assumed; without one, timestamps and elapsed time stay unknown.
- Telemetry: whether the harness exposes the actual model ID, token counts, or cost for a session or delegate is not assumed. Record only exposed observations, never a requested or assumed model.
- Safe persistence: the bundled standard-library helper writes `status.json` by atomic rename of a temporary sibling (best effort, no crash-durability guarantee). It needs `python3`, the command execution capability, and a permitted write to the selected feature directory.
- When any of these is unavailable, say "tracking unavailable" and continue the phase. Record unknown values with their reasons. Never invent, estimate, or look up timestamps, durations, models, tokens, or cost. Never install anything, and never bypass a denied write (see Permission boundaries). Canonical artifacts and gates are unaffected.
- No native tracking support or telemetry is claimed. Runtime behavior is untested here; treat every item as unconfirmed until a user checks it in their own session.

## Sources

No native source applies; this adapter is harness-neutral. Documentation check date for the native adapters: 2026-10-31.

## Untested

This generic mapping was exercised only as a text simulation of the fallbacks (see `tests/scenarios.md`) and structural checks. It was not tested in any real harness.
