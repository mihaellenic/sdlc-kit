# Definition: Smart dynamic model selection

## Metadata

- Feature ID: model-selection
- Artifact version: 8
- Status: complete (no unresolved question blocks strategy)
- Source revision: 1667bd8 (branch feature/portable-sdlc-kit; worktree held only the untracked `specs/` directory and `__pycache__` folders)
- Dependencies: none
- Approval: explicit user acceptance of the definition as written (version 6): 2026-10-31, chat message "I approve". Version 8 revisions 1-5 from `assessment.md` v1 accepted: 2026-10-31, chat message "yes I approve".
- Deliberate skips: none

## Request

In the SDLC workflow, add smart dynamic model selection. Planning and other complex tasks should recommend frontier models; straightforward tasks should recommend low-cost models. The user's rationale: delegating high-volume, repetitive work to cheaper models lowers cost (stated as 80% or more, unverified) and can speed execution. Planners and reviewers use expensive models; executors use cheap ones.

Stated strategies: strict micro-tasking, a router that sends known commodity tasks to a cheap model and escalates when a validation check fails, evaluation loops, and structured output enforcement.

User decisions (chat answers, 2026-10-31):

- The router is a shared contract step, not a skill.
- Tiers: frontier for complex planning; standard for reviews, simple orchestration, and simple reasoning; low-cost for coding, testing, and other straightforward tasks. Define, assess, and final integration are standard, bumped to frontier when assessed as too complex.
- Contracts name tiers only. Adapters give model families as examples. Claude gets the Anthropic families (opus frontier, sonnet standard, haiku low-cost) and Codex gets GPT; the other adapters are mixed. Astra, sol, and luna are the GPT-side names (confirmed 2026-10-31).
- In scope: micro-tasking, escalation, and the router. Sandbox loops and structured-output enforcement are out.
- High or unknown risk always recommends frontier, including for execute.
- The 80% cost figure is motivation only; no criterion depends on it.
- The recommendation is recorded in the artifact set, in a place I choose. It appears in every phase report. The router runs even when the harness cannot select models. I choose reasonable escalation defaults and the test command.
- Location is `specs/model-selection/`.

## Discovered context

- The kit is a harness-neutral bundle of six skills with shared contracts and adapters. Source: `README.md`.
- No file in `skills/`, `contracts/`, `adapters/`, or `README.md` names or recommends any model or model tier. Source: grep for model, delegat, subagent.
- Delegation is optional and capability-based, never required; the fallback is single-agent work. Source: `contracts/safety.md:31`, `adapters/*.md` capability tables, `skills/sdlc-strategize/SKILL.md:15,23`.
- Phase contracts and the five canonical artifacts are closed: "No other file name stands in for these." Source: `contracts/lifecycle.md` (Phase contracts), `contracts/artifacts.md` (Canonical artifacts).
- Artifact metadata is a fixed field list in `contracts/artifacts.md` (Artifact metadata), and each skill has a template under `skills/*/references/`. `execution.md` and `strategy.md` already have a `### C<n>` chunk block. Source: `contracts/artifacts.md`, `skills/sdlc-execute/references/execution-template.md`, `skills/sdlc-strategize/references/strategy-template.md`.
- `status` writes no artifact; its output is a report. Source: `contracts/lifecycle.md` (status phase contract).
- Routing is derived from risk and complexity; risk takes precedence over shortcuts. Source: `contracts/lifecycle.md` (Routing).
- The validator has a fixed six-skill list and checks only `README.md`, the six `sdlc-*` folders, `contracts/`, `adapters/`. Source: `scripts/validate_kit.py:31-45`.
- Baseline at 1667bd8: `python3 scripts/validate_kit.py` exits 0 with no output; `python3 -m unittest discover -s tests` runs 179 tests, OK (observed 2026-10-31). The README documents only the validator; the test command comes from the `unittest` imports in `tests/*.py`. No lint, format, or typecheck configuration exists (no `package.json`, `pyproject.toml`, or `Makefile`).
- No pre-existing `specs/` directory, so no collision.
- The families astra, sol, and luna are user-supplied; the repository does not mention them and they were not verified.

## Requirements

- R1: A shared contract, `contracts/model-selection.md`, defines three harness-neutral model tiers (frontier, standard, low-cost) and names no specific model.
- R2: The contract gives a default task-to-tier map. Frontier: complex planning (strategize and architecture-level design). Standard: reviews, simple orchestration, simple reasoning, and by default define, assess, and final integration. Low-cost: coding, testing, and other straightforward tasks, including boilerplate, unit tests, and syntax or lint fixes. Define, assess, and final integration recommend a bump to frontier when assessed as too complex, meaning lifecycle complexity `complex`, or risk `high` or `unknown`. Unlisted tasks default to frontier. The router uses the best available signals: for define it has no prior assessment, so it uses the request and any risk and complexity already recorded, else risk `unknown` (which recommends frontier under R4); for assess it uses the definition's recorded risk and complexity as unverified claims, and the adjusted values apply to later phases.
- R3: The router is a step in that contract. It classifies a task and outputs a tier, a one-line reason, and the signals used. No new skill is added; the six skills each reference the step.
- R4: High-risk and unknown-risk work always recommends frontier, including for execute chunks and reviews. Risk takes precedence over complexity, as in Routing.
- R5: Low-cost is recommended only for an atomic task with a stated interface and a named validation gate (micro-tasking). Anything else steps up to standard.
- R6: Escalation defaults: after 3 failed attempts at a gate on low-cost, escalate to standard; after 2 failed attempts on standard, escalate to frontier; after 1 failure on frontier, stop and ask the user. Each attempt and escalation is recorded in `execution.md`. A retry within a gate does not pass the gate; the gate passes only on current evidence. Escalation never weakens, skips, or deletes a test or gate (see Test changes in `safety.md`); the execute skill's gate wording says so.
- R7: Recommendations are advisory. They never switch models, authorize delegation, or override the user's or harness's model setting. The router runs even when the harness cannot select models; the recommendation is still reported, labeled as not applied.
- R8: The recommendation is recorded in the artifact set: a `Model tier` metadata field on every canonical artifact (added to the artifact contract) and a per-chunk `Model tier` field in `strategy.md` and `execution.md` chunks. The recorded value is a tier, a reason, and whether it was applied.
- R9: Every phase report, including `status`, states the recommended tier for that phase. The status report template carries the tier line.
- R10: Each adapter lists example families, labeled as examples that may go stale. Claude Code: opus frontier, sonnet standard, haiku low-cost, with the date checked. Codex: astra frontier, sol standard, luna low-cost, labeled "user-supplied, not checked", with the date supplied (2026-10-31); no date-checked claim is made for them. OpenCode and generic: a mixed list of both sets, each family labeled as above.
- R11: The kit stays structurally valid after the change, with the validator and tests updated for the new contract file and the new metadata field.

## Acceptance criteria

- AC1 (R1): The contract defines the three tiers and contains no model or family name.
  - Check: read the contract; `grep -i -w -E "opus|sonnet|haiku|astra|sol|luna|gpt" contracts/model-selection.md` expects no match (word-boundary, because `sol` is inside words such as "resolve").
- AC2 (R2): The map lists every lifecycle phase plus the three low-cost tasks with a tier each, the bump condition, and the frontier default.
  - Check: read the contract table against the six phases. The bump fires for complexity `complex` or risk `high` or `unknown`, and not otherwise.
- AC3 (R3): Given a task description, the router output names a tier, a reason, and the signals, for one frontier case, one standard case, and one low-cost case. No `skills/sdlc-route` directory exists, and each of the six `SKILL.md` files links the contract step.
  - Check: scenarios in `tests/scenarios.md` (behavioral specifications; no harness runs them); link check by the validator.
- AC4 (R4): For high-risk and for unknown-risk, an execute chunk that would otherwise be low-cost, and a review that would otherwise be standard, both yield frontier.
  - Check: scenarios; contract text reviewed against Routing.
- AC5 (R5): A non-atomic task, or one with no validation gate, is not recommended for low-cost.
  - Check: scenario; contract text.
- AC6 (R6): The contract states 3, 2, and 1 as the attempt limits and where they are recorded; the execution template has fields for attempts and escalation; the contract and the execute skill say a retry does not pass a gate and escalation never weakens a test or gate.
  - Check: read the contract, `skills/sdlc-execute/SKILL.md`, and `skills/sdlc-execute/references/execution-template.md`; a test asserts the wording.
- AC7 (R7): The contract and every adapter state that recommendations are advisory, that the router still runs without model selection, and that the output is labeled not applied.
  - Check: grep each adapter and the contract for those statements.
- AC8 (R8): The artifact contract lists `Model tier` in the metadata, all five templates carry it, and the strategy and execution chunk blocks carry a per-chunk field.
  - Check: read `contracts/artifacts.md` and the templates; the validator or a test asserts the field in each template.
- AC9 (R9): Each of the six skills' report step names the tier line, and the status template carries it.
  - Check: read each `SKILL.md` and `skills/sdlc-status/references/status-template.md`; a test asserts the phrase.
- AC10 (R10): Every adapter shows family examples labeled as examples; Anthropic families carry the date checked, and astra, sol, and luna are labeled "user-supplied, not checked" with the date supplied.
  - Check: read the adapters.
- AC11 (R11): The validator exits 0 on the repository and the test suite passes.
  - Check: `python3 scripts/validate_kit.py` (expect exit 0, no output) and `python3 -m unittest discover -s tests` (expect OK).

## Scope

### In scope

- `contracts/model-selection.md`: tiers, default map, router step, micro-task eligibility, risk override, escalation.
- The metadata field in `contracts/artifacts.md` and the five artifact templates, plus per-chunk fields.
- A tier line in each of the six skills' report step and a link to the contract, plus the tier line in `skills/sdlc-status/references/status-template.md`; bounded-retry gate wording in `skills/sdlc-execute/SKILL.md`.
- Advisory, fallback, and example-family text in each adapter.
- Validator, README, and test updates needed to keep the kit consistent. No new skill is added.

### Out of scope

- Switching or configuring a model in any harness.
- Sandboxed generate-test-fix loops and structured-output enforcement.
- Any cost or speed measurement, including the 80% figure.
- Verifying the astra, sol, and luna families.
- Running the kit in a real harness (the kit is documented as untested in all three).
- Adding lint, format, or typecheck tooling (none exists in the repository).

## Assumptions

- A1: The router is a classification and recommendation step in a shared contract, not an agent that spawns or runs other models. | status: confirmed (the user chose a contract step) | if wrong: scope grows to delegation, which safety.md makes optional and authorization-dependent.
- A2: Tier recommendations do not change lifecycle states, routing, or review level. | status: confirmed by observation (`assessment.md` v1, O1: routing, states, and review level do not reference tiers) | if wrong: `lifecycle.md` routing and state tables change, affecting all six skills.
- A3: The user's own harness or model setting always outranks a recommendation. | status: unresolved (my design decision) | if wrong: conflicts with safety.md limits on capability and authorization.
- A4: Low-cost applies to execute chunks (coding, testing, lint) and not to other phases. | status: unresolved | if wrong: other phases would need eligibility rules.
- A5: The escalation limits 3, 2, and 1 are acceptable defaults. | status: unresolved (chosen at the user's delegation, so not known) | if wrong: change R6 and AC6 only.
- A6: Chat answers on 2026-10-31 are the user's decisions but are not an approval of the definition. | status: confirmed | if wrong: none; approval is separate (see artifacts.md).

## Unresolved questions

- none

Resolved: U1 (router is a contract step), U2 (tier map), U3 (artifact field plus per-chunk field), U4 (3/2/1 defaults), U5 (Claude Anthropic, Codex GPT, others mixed), U6 (router runs without model selection), U7 (every phase report), U8 (`python3 -m unittest discover -s tests`), U9 (standard with bump), U10 (bump on complexity `complex` or risk `high` or `unknown`, confirmed 2026-10-31), U11 (astra/sol/luna are the GPT-side names, confirmed 2026-10-31).

## Complexity and risk

- Complexity: moderate, because it adds one contract, a field in the artifact contract and five templates, edits six skills and four adapters, and extends the validator and tests, with no new skill and no runtime behavior.
- Risk: medium, because it edits the authoritative contracts that all skills and adapters depend on (A2 is unresolved); it has no data, access-control, or runtime effect, and a 179-test suite and a validator cover the structure.

## Routing

- Routing status: final for complexity moderate and risk medium. `assessment.md` v1 confirmed both values and A2; re-route if either changes.
- Assessment: required (done, `assessment.md` v1)
- Strategy: required
- Review: standard
- Justification: Medium risk with moderate complexity has no shortcut in the lifecycle routing table; assessment and strategy are required and review is standard.
- Next phase: `/sdlc-strategize`. Strategy decides whether a stop after one failure on frontier is a recorded `blocked` state or a stop-and-ask (assessment unknown). Execution still needs a strategy.
