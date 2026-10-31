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

## Advisory only

- A recommendation never switches a model, authorizes delegation, or overrides the user's or the harness's model setting. Delegation stays optional and authorization-dependent under [safety.md](safety.md).
- The router runs even when the harness cannot select models. The recommendation is still reported and is labeled `not applied`.
- Cost and speed effects of tiering are not measured or claimed by this contract.
