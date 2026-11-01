# Codex adapter

Maps the shared SDLC kit onto Codex agent skills. Tool names are not guaranteed by the skills documentation, so tools are mapped by capability from what the session actually offers, not by fixed names.

Lifecycle behavior is defined only by the authoritative shared contracts: [lifecycle](../contracts/lifecycle.md), [artifacts](../contracts/artifacts.md), and [safety](../contracts/safety.md). This adapter never changes them. Local governing instructions and Codex's actual approval and sandbox permissions still apply and outrank any mapping here.

## Capability mapping

Every row is resolved at run time: use whichever offered capability serves the purpose; do not assume a named tool exists.

| Capability | Native mapping | Fallback |
| --- | --- | --- |
| Discovery | Skills are directories with `SKILL.md`, scanned from `.agents/skills` in the working directory and each parent up to the repository root, `$HOME/.agents/skills`, `/etc/codex/skills`, and bundled system skills. Invoke with `$sdlc-define` or via `/skills`; implicit matching uses the description. Same-named skills are not merged. | Manual load, only when the skill is not denied: give the agent the absolute bundle root and have it read `<bundle-root>/skills/<skill>/SKILL.md`. |
| File reading | The offered capability that reads files, discovered at run time. | Ask the user to paste content, labeled as user-supplied. |
| File editing | The offered capability that edits or writes files, discovered at run time. | Propose exact changes in chat; do not report them as applied. |
| Search | The offered capability that lists or searches files or content, discovered at run time. | Read files directly; state that search was partial. |
| Command execution | The offered capability that runs commands, discovered at run time and subject to the session's approval and sandbox settings. | Mark affected checks `unverified` or `blocked` with the limitation; no fallback produces evidence. |
| Questions | An offered capability for asking the user, if any. | Ask in chat, stop, and wait for the answer. |
| Task tracking | An offered task or plan capability, if any. | Artifact checklist in the phase artifact. |
| Delegation | An offered delegation capability, if any and authorized. Optional, never required; used for delegated execution only when the user chooses it (Execution mode in Model selection). | Single-agent sequential work. |
| Evidence collection | Real outputs of real runs and real read observations, recorded in the form [artifacts](../contracts/artifacts.md) defines. | Observations labeled as reading; unrun checks stay `unverified` or `blocked`. |

## Fallback rules

- Questions go to chat when no question capability is offered; wait for the answer.
- Task tracking uses an artifact checklist; single-agent work replaces delegation.
- If no command capability is offered or approvals are denied, never simulate output and never fabricate evidence. Mark affected checks `unverified` or `blocked` with the limitation; the work cannot be reported as verified.
- If a capability is uncertain, check what the session offers instead of guessing a name.

## Permission boundaries

When a skill (for example disabled in configuration) or any capability is denied, it stays denied. Never load or read the skill's `SKILL.md` or its references by an alternate route (direct reading, shell, pasted copy, a manual load from the bundle root), never delegate the denied action to a subagent or another session, and never use another tool to reach the same effect. Reading a denied skill by hand is the same bypass as invoking it.

The governing permission must be changed through an authorized mechanism: Codex's approval, sandbox, or skill configuration, changed by the user or administrator. Chat consent alone is not sufficient, because a conversational "yes" does not alter the configured rule. After the change is made, retry the allowed route (the normal native route first). If it stays denied, report the phase as `blocked` and stop. A permission that asks (rather than denies) is resolved through its normal prompt, not around it.

## Manual setup

There is no installer and this adapter changes nothing by itself. All steps are performed by the user, or by an agent only after explicit approval.

1. Obtain explicit user permission for each filesystem change below.
2. Use the complete bundle, never an isolated skill directory. Relative references such as `../../contracts/lifecycle.md` point outside each skill folder, so `skills/`, `contracts/`, and `adapters/` must stay together.
3. Check for collisions before copying; every target must report that it does not exist: `test ! -e .agents/skills/sdlc-define` (repeat for each of the six `sdlc-*` names), `test ! -e .agents/contracts`, `test ! -e .agents/adapters`. The docs say same-named skills from different locations both appear in selectors rather than merging, which would be confusing. If anything exists, stop and ask; never overwrite. Do not edit `~/.codex/config.toml`.
4. Preferred, reference-safe layout: copy the bundle's contents so the relative paths still hold, giving `.agents/skills/sdlc-*/`, `.agents/contracts/`, and `.agents/adapters/` in the repository (or the same under `$HOME/.agents/`).
5. Validate the relocated bundle. The validator is in the source bundle's `scripts/`, not in `.agents/` unless you copied it; run it from the source, from any working directory, passing the absolute path of the root that holds `skills/`, `contracts/`, `adapters/`: `python3 <source-bundle>/scripts/validate_kit.py <absolute-path-to>/.agents`. Expect exit 0 and no output.
6. Reload: the docs say Codex detects skill changes automatically; if a skill does not appear, restart Codex. Then run `/skills` or type `$sdlc-define`.

Path base: the docs say Codex supports symlinked skill folders and follows the target when scanning, but they do not say how a relative reference inside such a skill resolves. Do not assume a symlink fixes the base path; with a link, `../../contracts` could resolve next to the link instead of next to the bundle. If a reference fails, stop using the link and use the manual-load fallback with the actual absolute bundle root, only if the skill is not denied (see Permission boundaries). For distribution beyond a local setup the docs point to plugins, which this adapter does not cover.

## Model selection

The tier recommendation is defined only in [model-selection](../contracts/model-selection.md); this adapter adds example model families and never changes the contract.

- The recommendation is advisory. It never switches a model, never authorizes delegation, and never overrides the user's or the harness's model setting. Only the user's choice in Execution mode authorizes delegation.
- The router runs even when this harness cannot select models. The tier is still reported, labeled `not applied`. Whether and how Codex lets a skill choose a model is not documented here.
- Execution mode: the user's choice between in-line and delegated execution is defined in [model-selection](../contracts/model-selection.md#execution-mode). Delegated execution uses this adapter's delegation capability. Codex can choose a model for a delegate: user-supplied, not checked against its documentation, supplied 2026-10-31. If that does not hold in your session, delegation runs on the harness default model and the tier is recorded `not applied`.
- The families below are examples that may go stale. They are not requirements, and the contract names none of them.

- GPT-side families (examples): astra is `frontier`, sol is `standard`, luna is `low-cost`. User-supplied, not checked; supplied 2026-10-31. No date-checked claim is made for them.

## Status tracking

Optional capabilities for the per-feature `status.json` record. The record, its permission, and the helper are defined only in [artifacts](../contracts/artifacts.md#feature-status-tracking), [lifecycle](../contracts/lifecycle.md#tracking-write-exception), and the [tracking helper guide](../skills/sdlc-status/references/status-tracking.md); this adapter restates none of them and changes none.

- Clock: a trustworthy UTC clock source for timestamps and elapsed time. None is documented and tools are resolved at run time; a command capability may supply one if offered. Without a clock, timestamps and elapsed time stay unknown.
- Telemetry: whether Codex exposes the actual model ID, token counts, or cost for a session or delegate is not documented here and not assumed. Record only what is actually exposed. A recommended tier is never an observed model; the two are recorded apart.
- Safe persistence: the bundled standard-library helper writes `status.json` by atomic rename of a temporary sibling (best effort, no crash-durability guarantee). It needs `python3`, an offered command capability under the session's approval and sandbox settings, and a permitted write to the selected feature directory.
- When any of these is unavailable, say "tracking unavailable" and continue the phase. Record unknown values with their reasons. Never invent, estimate, or look up timestamps, durations, models, tokens, or cost. Never install anything, and never bypass a denied write (see Permission boundaries). Canonical artifacts and gates are unaffected.
- No native tracking support or telemetry is claimed. Runtime behavior is untested here; treat every item as unconfirmed until a user checks it in their own session.

## Sources

Documentation checked on 2026-10-31:

- https://developers.openai.com/codex/build-skills.md (the fetch redirected to https://learn.chatgpt.com/docs/build-skills.md, which served the content used)

## Untested

The mappings above come from reading that page. The kit has not been loaded or run in Codex: discovery, invocation, symlink base-path behavior, tolerance of sibling `contracts/` and `adapters/` directories, and which tools a session offers are not tested here. Treat each as unconfirmed until a user checks it in their own session.
