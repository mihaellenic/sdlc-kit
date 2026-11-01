# Claude Code adapter

Maps the shared SDLC kit onto Claude Code skills and built-in tools.

Lifecycle behavior is defined only by the authoritative shared contracts: [lifecycle](../contracts/lifecycle.md), [artifacts](../contracts/artifacts.md), and [safety](../contracts/safety.md). This adapter never changes them. Local governing instructions and Claude Code's actual permission rules and permission mode still apply and outrank any mapping here.

## Capability mapping

Tool names are those the tools reference lists; some are model-, platform-, or configuration-dependent.

| Capability | Native mapping | Fallback |
| --- | --- | --- |
| Discovery | A skill is `<location>/<skill-name>/SKILL.md`. Documented locations: personal `~/.claude/skills/`, project `.claude/skills/`, nested `.claude/skills/` in subdirectories, `.claude/skills/` in a `--add-dir` directory, and plugins. The user invokes a skill as `/sdlc-define`; the `Skill` tool lets Claude invoke it (permission rule form `Skill(name)`). | Manual load, only when the skill is not denied: give the agent the absolute bundle root and have it read `<bundle-root>/skills/<skill>/SKILL.md`. |
| File reading | `Read`. | Ask the user to paste content, labeled as user-supplied. |
| File editing | `Edit` and `Write`. | Propose exact changes in chat; do not report them as applied. |
| Search | `Grep` and `Glob`, which the reference says are absent by default on macOS, Linux, and WSL. | Search with commands through `Bash` if permitted, otherwise `Read` directly and state that search was partial. |
| Command execution | `Bash` (or `PowerShell` where available), subject to permission rules. | Mark affected checks `unverified` or `blocked` with the limitation; no fallback produces evidence. |
| Questions | `AskUserQuestion`. | Ask in chat, stop, and wait for the answer. |
| Task tracking | `TaskCreate`, `TaskGet`, `TaskList`, `TaskUpdate`, or `TodoWrite`, only on models and settings where the reference says they are provided. | Artifact checklist in the phase artifact. |
| Delegation | `Agent` (subagents) where offered and authorized. Optional, never required; used for delegated execution only when the user chooses it (Execution mode in Model selection). | Single-agent sequential work. |
| Evidence collection | Real outputs of `Bash` runs and real `Read` observations, recorded in the form [artifacts](../contracts/artifacts.md) defines. | Observations labeled as reading; unrun checks stay `unverified` or `blocked`. |

## Fallback rules

- Questions go to chat when `AskUserQuestion` is unavailable; wait for the answer.
- Task tracking uses an artifact checklist when task tools are not provided; single-agent work replaces delegation.
- If command execution is denied or absent, never simulate output and never fabricate evidence. Mark affected checks `unverified` or `blocked` with the limitation; the work cannot be reported as verified.
- Do not rely on a skill's `allowed-tools` to widen permissions silently; the kit does not set it. Follow permission prompts and the active permission mode.

## Permission boundaries

When a skill (`Skill(...)` deny rule) or any tool is denied, it stays denied. Never load or read the skill's `SKILL.md` or its references by an alternate route (direct reading, shell, pasted copy, a manual load from the bundle root), never delegate the denied action to a subagent or another session, and never use another tool to reach the same effect. Reading a denied skill by hand is the same bypass as invoking it.

The governing permission must be changed through an authorized mechanism: Claude Code's permission rules, settings, or permission mode, changed by the user or administrator. Chat consent alone is not sufficient, because a conversational "yes" does not alter the configured rule. After the change is made, retry the allowed route (the normal native route first). If it stays denied, report the phase as `blocked` and stop. A permission that asks (rather than denies) is resolved through its normal prompt, not around it.

## Manual setup

There is no installer and this adapter changes nothing by itself. All steps are performed by the user, or by an agent only after explicit approval.

1. Obtain explicit user permission for each filesystem change below.
2. Use the complete bundle, never an isolated skill directory. Relative references such as `../../contracts/lifecycle.md` point outside each skill folder, so `skills/`, `contracts/`, and `adapters/` must stay together.
3. Check for collisions before copying; every target must report that it does not exist: `test ! -e .claude/skills/sdlc-define` (repeat for each of the six `sdlc-*` names), `test ! -e .claude/contracts`, `test ! -e .claude/adapters`. Skill precedence is enterprise over personal over project, so a same-named skill elsewhere can shadow or be shadowed. Also check personal scope per name, as a check only and never a glob: `test ! -e ~/.claude/skills/sdlc-define` (repeat for each of the six names); a literal glob such as `sdlc-*` passes trivially when it matches nothing and is not a valid test. If anything exists, stop and ask; never overwrite.
4. Preferred, reference-safe layout: copy the bundle's contents so the relative paths still hold, giving `.claude/skills/sdlc-*/`, `.claude/contracts/`, and `.claude/adapters/` (project) or the same under `~/.claude/` (personal). For example `cp -R <bundle>/skills/. .claude/skills/` after creating that directory, `cp -R <bundle>/contracts .claude/contracts`, and `cp -R <bundle>/adapters .claude/adapters`. The docs do not say whether extra directories beside `skills/` are ignored; confirm in your session.
5. Validate the relocated bundle. The validator is in the source bundle's `scripts/`, not in `.claude/` unless you copied it; run it from the source, from any working directory, passing the absolute path of the root that holds `skills/`, `contracts/`, `adapters/`: `python3 <source-bundle>/scripts/validate_kit.py <absolute-path-to>/.claude`. Expect exit 0 and no output.
6. Reload: the docs say Claude Code watches existing skill directories for changes; if `.claude/skills/` did not exist when the session started, run `/reload-skills`. Then check `/skills` and invoke `/sdlc-define`.

Path base: the docs describe symlinks to skill folders (the target's `SKILL.md` is read) and a `${CLAUDE_SKILL_DIR}` variable for the directory containing `SKILL.md`, but they do not say how a relative reference inside a symlinked skill resolves. Do not assume a symlink fixes the base path; with a link, `../../contracts` could resolve next to the link instead of next to the bundle. If a reference fails, stop using the link and use the manual-load fallback with the actual absolute bundle root, only if the skill is not denied (see Permission boundaries). Plugin skills handle symlinks differently and are not covered here.

## Model selection

The tier recommendation is defined only in [model-selection](../contracts/model-selection.md); this adapter adds example model families and never changes the contract.

- The recommendation is advisory. It never switches a model, never authorizes delegation, and never overrides the user's or the harness's model setting. Only the user's choice in Execution mode authorizes delegation.
- The router runs even when this harness cannot select models. The tier is still reported, labeled `not applied`. Whether and how Claude Code lets a skill choose a model is not documented here.
- Execution mode: the user's choice between in-line and delegated execution is defined in [model-selection](../contracts/model-selection.md#execution-mode). Delegated execution uses this adapter's delegation capability. Claude Code can choose a model for a delegate: user-supplied, not checked against its documentation, supplied 2026-10-31. If that does not hold in your session, delegation runs on the harness default model and the tier is recorded `not applied`.
- The families below are examples that may go stale. They are not requirements, and the contract names none of them.

- Anthropic families (examples): opus is `frontier`, sonnet is `standard`, haiku is `low-cost`. Family names as known on 2026-10-31; not re-checked against model documentation in this change.

### Applying a tier to a delegate

This is Claude Code's procedure for the portable [delegated selection](../contracts/model-selection.md#delegated-selection) rules. Example three-tier mapping, to be confirmed in the approved mapping for each session:

- opus: `frontier`, expected ID `claude-opus-5-5`
- sonnet: `standard`, expected ID `claude-sonnet-5-5`
- haiku: `low-cost`, expected ID `claude-haiku-5-5`

1. After the user chooses delegated execution, resolve each tier to an exact model ID the session offers. The delegation call takes a family alias and the harness records the exact ID, so the approved mapping records both the alias and the expected exact ID. Treat the call as an override only on the user's explicit model request; generic delegation approval is not enough. Record the approved mapping once and reuse it.
2. Pass the alias in the delegation call's `model` argument. A tier named in the prompt or an omitted argument selects nothing: an omitted argument inherits the parent's model, so on a parent of the same family it cannot be told apart from an override. If explicit selection is unavailable or unauthorized, disclose the fallback before proceeding and record `not applied`.
3. Keep the delegate transcript (`subagents/agent-<id>.jsonl` under the session's project folder) and its hash. Read it in place; copying it into the repository may be refused and is not worked around. Compare `message.model` of every assistant turn with the expected ID, and compare the top-level `requestedModel` field and the `model` alias in the sibling `meta.json` with what was requested. The delegate's own report is not evidence.
4. Record the tier, requested alias and ID, observed model, transcript path with hash, and the result apart from the chunk gate, which has its own check. Mark selection `applied` only when explicit dispatch and matching runtime evidence establish it. Missing or mismatched evidence stays `not applied` with the reason; never silently substitute a model.

Evidence, 2026-11-01: in one session, one delegate each on haiku, sonnet and opus recorded the expected exact ID (`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`) on every assistant turn, with matching `requestedModel` and `meta.json` alias. The parent ran on sonnet, so the sonnet match alone cannot tell an override from the default; the alias and `requestedModel` support, but do not prove, that the override was passed. Each delegate ended on the harness hand-back call, so a strict normal-finish check failed. These are small scoped probes; they do not cover other prompts, tasks or configurations, and are not a guarantee.

## Status tracking

Optional capabilities for the per-feature `status.json` record. The record, its permission, and the helper are defined only in [artifacts](../contracts/artifacts.md#feature-status-tracking), [lifecycle](../contracts/lifecycle.md#tracking-write-exception), and the [tracking helper guide](../skills/sdlc-status/references/status-tracking.md); this adapter restates none of them and changes none.

- Clock: a trustworthy UTC clock source for timestamps and elapsed time. No clock tool is documented in the tools page used here; a `Bash` command may supply one if permitted. Without a clock, timestamps and elapsed time stay unknown.
- Telemetry: the Model selection evidence above read `message.model` from a delegate transcript. Token counts and cost were not examined there, so nothing is assumed about them. Record only what is actually exposed. A recommended tier is never an observed model; the two are recorded apart.
- Safe persistence: the bundled standard-library helper writes `status.json` by atomic rename of a temporary sibling (best effort, no crash-durability guarantee). It needs `python3`, `Bash` under the active permission mode (including any prompt), and a permitted write to the selected feature directory.
- When any of these is unavailable, say "tracking unavailable" and continue the phase. Record unknown values with their reasons. Never invent, estimate, or look up timestamps, durations, models, tokens, or cost. Never install anything, and never bypass a denied write (see Permission boundaries). Canonical artifacts and gates are unaffected.
- No native tracking support or telemetry is claimed. Runtime behavior is untested here; treat every item as unconfirmed until a user checks it in their own session.

## Sources

Documentation checked on 2026-10-31:

- https://code.claude.com/docs/en/skills.md
- https://code.claude.com/docs/en/tools-reference.md

## Untested

The mappings above come from reading those pages. The kit has not been loaded or run in Claude Code: discovery, invocation names, symlink base-path behavior, tolerance of sibling `contracts/` and `adapters/` directories, and tool availability on a given model are not tested here. Treat each as unconfirmed until a user checks it in their own session.
