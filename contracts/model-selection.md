# Model Selection Contract

Recommends a model tier for each phase and chunk of work. It names tiers only; adapters give example model families. States, outcomes, and routing are defined only in [lifecycle.md](lifecycle.md), artifact fields in [artifacts.md](artifacts.md), and authorization in [safety.md](safety.md). This contract changes none of them: a tier never alters a workflow state, a route, or a review level.

## Tiers

- `frontier`: the most capable and most expensive models. For work where a wrong answer is costly or the task is open-ended.
- `standard`: capable mid-cost models. For review, simple orchestration, and simple reasoning.
- `low-cost`: the cheapest models. For straightforward, well-bounded work with a check that catches mistakes.

## Default task map

| Task | Tier |
| --- | --- |
| Complex planning: strategize, architecture-level design | `frontier` |
| Define, assess, final integration | `standard`, bumped to `frontier` when too complex (see Bump) |
| Reviews, simple orchestration, simple reasoning | `standard` |
| Verify, status | `standard` |
| Execute chunk that is a micro-task (see Micro-tasks) | `low-cost` |
| Coding, boilerplate, unit tests, syntax or lint fixes, other straightforward tasks | `low-cost`, only as a micro-task |
| Any task not listed | `frontier` |

## Bump

Define, assess, and final integration are bumped to `frontier` when the work is too complex: lifecycle complexity `complex`, or risk `high` or `unknown`. The bump fires for no other values.

## Risk override

High-risk and unknown-risk work always recommends `frontier`, for every phase and every execute chunk, including reviews and chunks that would otherwise be `low-cost`. Risk takes precedence over complexity, as in Routing in [lifecycle.md](lifecycle.md).

## Router

The router is a step, not a skill and not an agent. It spawns and runs no model. For a task it outputs:

- the tier,
- a one-line reason,
- the signals used (task type, risk, complexity, whether the task is a micro-task, and where each value came from).

Steps:

1. Find the task in the default task map. An unlisted task is `frontier`.
2. If risk is `high` or `unknown`, the tier is `frontier` (Risk override).
3. If the task is define, assess, or final integration and complexity is `complex`, the tier is `frontier` (Bump).
4. If the map says `low-cost`, apply Micro-tasks. A task that does not qualify is `standard`.

Signals by phase. Define has no assessment yet: it uses the request and any risk and complexity already recorded, otherwise risk `unknown`, which recommends `frontier`. Assess uses the definition's recorded risk and complexity as unverified claims; the values it records after observation apply to later phases. Later phases use the current recorded values.

## Micro-tasks

`low-cost` is recommended only for an atomic task that has a stated interface and a named validation gate. A task that is not atomic, or has no stated interface, or has no named gate, is not recommended for `low-cost`; it steps up to `standard`.

## Escalation

When a recommended tier fails a gate, the attempt counts toward a limit for that gate:

| Tier | Failed attempts at a gate | Then |
| --- | --- | --- |
| `low-cost` | 3 | escalate to `standard` |
| `standard` | 2 | escalate to `frontier` |
| `frontier` | 1 | stop and ask the user |

- Each attempt and each escalation is recorded in `execution.md`, in the chunk's attempts and escalation fields.
- Stopping on `frontier` is an active blocker, so the state is `blocked` under State precedence in [lifecycle.md](lifecycle.md) until the user answers.
- A retry within a gate does not pass the gate. The gate passes only on current evidence from its named check.
- Escalation never weakens, skips, or deletes a test or a gate. Test changes in [safety.md](safety.md) applies at every tier.

## Recording

The recommendation is recorded as a `Model tier` metadata field on every canonical artifact and a per-chunk `Model tier` field in `strategy.md` and `execution.md`. A recorded value has a tier, a one-line reason, and whether it was applied (`applied` or `not applied`).

Every phase report, including `status`, states the recommended tier for that phase.

## Execution mode

Before the first execute chunk, the user chooses how the chunks run: in-line, where this session does every chunk, or delegated, where sub-agents on cost-effective models do them. This section changes no tier, workflow state, route, or review level.

- Ask once, before the first chunk, after the plan is approved. Do not ask again when the choice is already recorded or the user already stated it. A resumed run reuses the recorded choice unless the user changes it.
- Show a recommendation with a one-line reason. Count the chunks in `strategy.md`; when the strategy skip is recorded, count one step. More than one step: recommend delegated. One step or none: recommend in-line. When every step is on the most capable tier because risk is high or unknown, recommend in-line, since delegating would not lower cost.
- Say that delegated aims to lower cost and never promises a saving, and that the tier of a chunk may not be applied.
- When the harness cannot delegate, or has no way to ask, work in-line and say why. When a harness can delegate but cannot choose a model for the delegate, delegation runs on the harness default model only after the user approves that fallback, and the tier is recorded `not applied`.
- The user's choice, not a tier recommendation, authorizes delegating this feature's implementation chunks. It does not authorize commit, push, install, or any destructive action, and a denied action or tool is never delegated.
- Run one delegate at a time in strategy order, each chunk at its recommended tier. Give the delegate the chunk's scope, requirement IDs, check, and gate.
- A delegate's claim is not evidence. The executing agent runs the check and records the evidence in `execution.md`. Delegation never weakens, skips, or deletes a test or a gate.
- A tier is `applied` only when the delegate really ran on a model for that tier; otherwise it is `not applied`, with the reason. Escalation starts a new delegate at the next tier under the limits in Escalation.
- Record the choice in an `Execution mode` field in the `execution.md` metadata: the mode, the recommendation, and whether the user chose it, had already stated it, or the harness could not delegate.

## Delegated selection

Applies only after the user chooses delegated execution. It adds a model preflight, model authorization, and an identity check. It changes no tier, workflow state, route, or review level. This contract names no model IDs: identities live only in the approved mapping, recorded in the `execution.md` metadata.

- Preflight: before asking for authorization, discover the exact available model IDs for each recommended tier the run expects to use, through the harness's model discovery. A tier with no available ID is unmapped. The discovered IDs, per tier, are the mapping to approve.
- Authorization: ask for mode and model authorization in one round, showing the discovered mapping with its tier reasons. A harness may allow a model override only on an explicit model request from the user. The mode choice, a tier recommendation, and generic delegation permission are not an explicit model request, so they authorize no model. Record the approved mapping with its authorization source and date. On a resumed run, or after the mapping or the feature changes, reuse a valid approved mapping and ask only the missing authorization.
- Dispatch: each attempt passes the approved mapping's exact ID through the harness's native model override. A tier named in a prompt, or an omitted override, selects nothing. Never get around a restriction through another interface.
- Escalation: the next tier's delegate runs only on that tier's approved mapping. When the next tier is unmapped or unauthorized, stop for authorization instead of choosing a model.
- Identity evidence: for each attempt, record the requested model (the approved ID), the observed model read from the completed assistant messages of the delegate session, and the delegate session ID. A match requires every completed assistant message to report the requested model. A delegate's own claim, a tier name, or the harness default is not evidence.
- Identity check separate from the chunk gate: the identity check is separate from the chunk gate. A passing gate does not show which model ran, and a matching model does not pass the gate. Record each result on its own.
- Missing or mismatched identity evidence keeps the tier `not applied`, with the reason. The attempt stops for an approved fallback before continuing. The only fallback is in-line execution or the harness default model, and it applies only after the user has been told and has approved it; never silently substitute a model.
- Report only observed usage. This contract makes no token cap or saving promise.

## Advisory only

- A recommendation never switches a model, never authorizes delegation, and never overrides the user's or the harness's model setting. Only the user's choice in Execution mode authorizes delegation, which stays optional and authorization-dependent under [safety.md](safety.md).
- The router runs even when the harness cannot select models. The recommendation is still reported and is labeled `not applied`.
- Cost and speed effects of tiering are not measured or claimed by this contract.
