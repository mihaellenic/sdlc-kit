# OpenCode adapter

Maps the shared SDLC kit onto OpenCode V2. Only the V2 documentation is used; the legacy documentation is not authoritative for this adapter.

Lifecycle behavior is defined only by the authoritative shared contracts: [lifecycle](../contracts/lifecycle.md), [artifacts](../contracts/artifacts.md), and [safety](../contracts/safety.md). This adapter never changes them. Local governing instructions and OpenCode's actual permission rules still apply and outrank any mapping here.

## Capability mapping

Tool names below are those the V2 tools page lists; availability depends on the configured provider, agent, and permissions in the session.

| Capability | Native mapping | Fallback |
| --- | --- | --- |
| Discovery | Skills are directories containing `SKILL.md` under a discovered source. Documented sources: global `~/.config/opencode/skills`, plus compatible global `~/.claude/skills` and `~/.agents/skills`; project `.opencode/skills`, `.claude/skills`, `.agents/skills`, searched from the current directory up to the project root at every level; and entries in the `skills` array of any `opencode.json` or `opencode.jsonc`. Later sources override earlier ones with the same ID. The skill ID comes from the directory path, so `skills/sdlc-define/SKILL.md` is `sdlc-define`. The model loads a skill with the `skill` tool by exact ID; a user can mention `@sdlc-define`. | Manual load, only when the skill is not denied: give the agent the absolute bundle root and have it read `<bundle-root>/skills/<skill>/SKILL.md`. |
| File reading | `read` (and `glob`/`grep` for locating files). Permission action `read`. | Ask the user to paste content, labeled as user-supplied. |
| File editing | `edit`, `write`, and `patch` where offered; all use the `edit` permission. | Propose exact changes in chat; do not report them as applied. |
| Search | `glob` for paths and `grep` for contents. | Read files directly; state that search was partial. |
| Command execution | `shell`, under the `shell` permission; honor denials and approval prompts. | Mark affected checks `unverified` or `blocked` with the limitation; no fallback produces evidence. |
| Questions | `question` tool, where the client supports the interactive form; dismissal cancels the question. | Ask in chat, stop, and wait for the answer. |
| Task tracking | The V2 tools page lists no task-list tool. | Artifact checklist in the phase artifact. |
| Delegation | `subagent` tool (permission `subagent`; default nesting depth one) when a subagent is configured and authorized. Optional, never required; used for delegated execution only when the user chooses it (Execution mode in Model selection). | Single-agent sequential work. |
| Evidence collection | Real outputs of `shell` runs and real `read` observations, recorded in the form [artifacts](../contracts/artifacts.md) defines. | Observations labeled as reading; unrun checks stay `unverified` or `blocked`. |

## Fallback rules

- Questions go to chat when `question` is unavailable or dismissed; wait for the answer.
- Task tracking uses an artifact checklist; single-agent work replaces delegation.
- If `shell` is denied or absent, never simulate output and never fabricate evidence. Mark affected checks `unverified` or `blocked` with the limitation; the work cannot be reported as verified.
- An `ask` skill permission is answered through OpenCode's prompt; a `deny` is never worked around (see Permission boundaries).

## Permission boundaries

When a skill (permission `skill` effect `deny`) or any tool is denied, it stays denied. Never load or read the skill's `SKILL.md` or its references by an alternate route (direct reading, shell, pasted copy, a manual load from the bundle root), never delegate the denied action to a subagent or another session, and never use another tool to reach the same effect. Reading a denied skill by hand is the same bypass as invoking it.

The governing permission must be changed through an authorized mechanism: an OpenCode permission rule edited by the user or administrator (the `permissions` array in config). Chat consent alone is not sufficient, because a conversational "yes" does not alter the configured rule. After the change is made, retry the allowed route (the normal native route first). If it stays denied, report the phase as `blocked` and stop. A permission that asks (rather than denies) is resolved through its normal prompt, not around it.

## Manual setup

There is no installer and this adapter changes nothing by itself. All steps are performed by the user, or by an agent only after explicit approval.

1. Obtain explicit user permission for each filesystem or configuration change below.
2. Place the complete bundle, never an isolated skill directory. Relative references such as `../../contracts/lifecycle.md` point outside each skill folder, so `skills/`, `contracts/`, and `adapters/` must stay together.
3. Check every destination before copying, and confirm each reports that it does not exist: for the co-located layout `test ! -e .opencode/skills/sdlc-define` (repeat for all six `sdlc-*` names), `test ! -e .opencode/contracts`, `test ! -e .opencode/adapters`; for the anywhere layout `test ! -e <dest>`. Also look for an existing skill with the same `sdlc-*` ID in every discovered source (`~/.config/opencode/skills`, `~/.claude/skills`, `~/.agents/skills`, and `.opencode/skills`, `.claude/skills`, `.agents/skills` in the current directory and each ancestor up to the project root) and in the `skills` arrays of existing configs. Later sources override earlier ones with the same ID, so a collision silently changes what loads. If anything exists, stop and ask; never overwrite.
4. Copy the bundle into a new path: `cp -R <source-bundle> <dest>` for the anywhere layout, or for the co-located layout create `.opencode/skills`, then `cp -R <source-bundle>/skills/. .opencode/skills/`, `cp -R <source-bundle>/contracts .opencode/contracts`, and `cp -R <source-bundle>/adapters .opencode/adapters`.
5. Configuration (anywhere layout only; the co-located layout needs no config edit). The `skills` arrays from all discovered config files are combined, so the safest route is a new separate config file that holds only the new entry. If you must edit an existing `opencode.json` or `opencode.jsonc`, ask for permission first, make a backup copy (for example `cp opencode.jsonc opencode.jsonc.bak`, checking the backup name does not exist), then append the absolute path to the existing `skills` array or add the key if absent. Do not replace the array or rewrite the file, and leave unrelated settings, comments, and permission rules untouched. Show the diff (`diff opencode.jsonc.bak opencode.jsonc`) to the user and keep the backup. Relative entries resolve from the active working directory, not the config file, so use an absolute path, for example `"skills": ["/absolute/path/to/bundle/skills"]` (merged with existing entries). Config files merge from the farthest directory to the closest and then `.opencode` directories, so check which file you are editing.
6. Validate the relocated bundle. The validator is a script in the source bundle, not in `.opencode/`; run it from the source (it is copied only if you copied `scripts/`), from any working directory, passing the absolute path of the root that holds `skills/`, `contracts/`, `adapters/`: `python3 <source-bundle>/scripts/validate_kit.py <absolute-dest-root>`. Expect exit 0 and no output.
7. Reload by starting a new session (neither the skills nor the config page describes a reload command; whether a running session picks up changes is not documented). Check the skill is advertised, then invoke `@sdlc-define` or let the model load it with the `skill` tool.

Path base: the docs say paths inside a skill are relative to the directory containing `SKILL.md`, and that OpenCode provides the skill's base directory when loading. They do not say whether a symlinked skill directory resolves against the link or the target, and they say nothing about wrappers. Do not assume a symlink fixes the base path. If a reference fails to resolve, stop using that link and use the manual-load fallback with the actual absolute bundle root, only if the skill is not denied (see Permission boundaries).

## Model selection

The tier recommendation is defined only in [model-selection](../contracts/model-selection.md); this adapter adds example model families and never changes the contract.

- The recommendation is advisory. It never switches a model, never authorizes delegation, and never overrides the user's or the harness's model setting. Only the user's choice in Execution mode authorizes delegation.
- The router runs even when this harness cannot select models. The tier is still reported, labeled `not applied`. For sessions that offer a per-delegate model override, use the procedure below; a recommendation alone never selects it.
- Execution mode: the user's choice between in-line and delegated execution is defined in [model-selection](../contracts/model-selection.md#execution-mode). Delegated execution uses this adapter's delegation capability. OpenCode can choose a model for a delegate: user-supplied, not checked against its documentation, supplied 2026-10-31. If that does not hold in your session, delegation runs on the harness default model only after the user approves that fallback, and the tier is recorded `not applied`.
- The families below are examples that may go stale. They are not requirements, and the contract names none of them.

- Anthropic families (examples): opus is `frontier`, sonnet is `standard`, haiku is `low-cost`. Family names as known on 2026-10-31; not re-checked against model documentation in this change.
- GPT-side families (examples): astra is `frontier`, sol is `standard`, luna is `low-cost`. User-supplied, not checked; supplied 2026-10-31. No date-checked claim is made for them.
- Both lists are examples; map the three tiers to the families your configuration offers.

### Applying a tier to a delegate

The [delegated selection](../contracts/model-selection.md#delegated-selection) contract is authoritative. This section only maps its steps onto this harness and changes none of them.

1. After the user chooses delegated execution, resolve each recommended tier to an exact available model ID using model discovery, before asking for mode and model authorization. Respect the active tool schema: in the tested session, an override is allowed only when the user explicitly requests that model. Generic delegation approval alone is insufficient. Reuse a valid approved mapping, ask only for the missing authorization on a resumed run or a change, and record the mapping once. Do not bypass a restriction through another API.
2. Pass the approved exact ID in the subagent tool's `model` argument on every attempt; this is the native model override. A tier in the prompt or an omitted argument selects nothing. If explicit selection is unavailable or unauthorized, stop for an approved fallback: disclose the default-model fallback to the user, continue only after approval, and record `not applied` until then; never silently substitute a model.
3. Retain the delegate session ID. Where available, read the completed assistant messages with `opencode api get /api/session/<sessionID>/message`, following pagination, and compare each one's model `providerID` and `id` with the requested ID. Check completion and errors separately, and check the chunk's own gate separately from this identity check. A model's identity claim or session default alone is not runtime evidence.
4. Record tier, requested model, observed model, session ID, and selection evidence apart from the chunk gate. Mark selection `applied` only when explicit dispatch and matching runtime evidence establish it. Missing evidence or a mismatch stays `not applied`, with the reason; the attempt stops for an approved fallback before the next attempt. Escalation to the next tier uses that tier's approved mapping or stops for authorization.

A small OpenCode 2.2.5 probe on 2026-11-01 observed a default delegate use `openai/gpt-6.1-sol` despite a low-cost recommendation; explicit overrides successfully used `openai/gpt-6-luna` and `openai/gpt-6.1-sol`. This is dispatch evidence, not a full SDLC execution test, a frontier-tier test, or a guarantee for other configurations. The three probes used a fixed one-line reply and no delegate tools; inherited context still costs tokens, and the tool offers no hard token cap. The original user-supplied capability note above is historical, not the sole evidence for these two tested IDs.

## Status tracking

Optional capabilities for the per-feature `status.json` record. The record, its permission, and the helper are defined only in [artifacts](../contracts/artifacts.md#feature-status-tracking), [lifecycle](../contracts/lifecycle.md#tracking-write-exception), and the [tracking helper guide](../skills/sdlc-status/references/status-tracking.md); this adapter restates none of them and changes none.

- Clock: a trustworthy UTC clock source for timestamps and elapsed time. The V2 tools page lists no clock tool; a `shell` command may supply one if permitted. Without a clock, timestamps and elapsed time stay unknown.
- Telemetry: the Model selection probe above read model `providerID` and `id` from completed assistant messages of a delegate session through the server API. Token counts and cost were not examined there, so nothing is assumed about them. Record only what is actually exposed. A recommended tier is never an observed model; the two are recorded apart.
- Safe persistence: the bundled standard-library helper writes `status.json` by atomic rename of a temporary sibling (best effort, no crash-durability guarantee). It needs `python3`, `shell` under its permission (including any approval prompt), and a permitted write to the selected feature directory under the `edit` permission rules.
- When any of these is unavailable, say "tracking unavailable" and continue the phase. Record unknown values with their reasons. Never invent, estimate, or look up timestamps, durations, models, tokens, or cost. Never install anything, and never bypass a denied write (see Permission boundaries). Canonical artifacts and gates are unaffected.
- No native tracking support or telemetry is claimed. Runtime behavior is untested here; treat every item as unconfirmed until a user checks it in their own session.

## Sources

Documentation checked on 2026-10-31 (V2 only):

- https://opencode.ai/v2/docs/skills
- https://opencode.ai/v2/docs/tools
- https://opencode.ai/v2/docs/config (config locations, merge order, and the `skills` key)
- https://opencode.ai/v2/docs/api and the running server's `/openapi.json` (assistant model/completion metadata, checked 2026-11-01)

## Untested

Except for the scoped dispatch probe above, the mappings come from reading those pages. Full-kit discovery, skill ID derivation, base-directory behavior with symlinks, whether `.opencode/` tolerates sibling `contracts/` and `adapters/` directories, and other tool availability are not tested here. Treat each as unconfirmed until a user checks it in their own session.
