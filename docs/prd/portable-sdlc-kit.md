# Portable SDLC Kit — Product Requirements Document

- **Status:** Draft, derived from [the approved design](../designs/2026-10-31-portable-sdlc-kit.md)
- **Date:** 2026-10-31
- **Related:** [plan](../plans/2026-10-31-portable-sdlc-kit.md), [review](../reviews/2026-10-31-portable-sdlc-kit.md), [README](../../README.md)

Items marked **[Proposed]** are not in the approved design and need owner confirmation. Everything else is taken from the design or the current repository state.

## 1. Summary

The Portable SDLC Kit is a harness-neutral set of six lifecycle skills (define, assess, strategize, execute, verify, status). They are backed by shared contracts and thin per-harness adapters. It turns the lifecycle commands extracted from an earlier package into standalone skills that work in any agent harness and any repository. They carry no assumption about language, package manager, deployment, named specialist agents, or an external workflow framework.

## 2. Problem

The source material is a set of lifecycle commands tied to one workflow framework and one harness. Three problems follow:

1. **Not portable.** Tool names, specialist agents, and project conventions are baked into the prompts, so they break or mislead in other harnesses and repositories.
2. **Ambiguous completion.** File existence and checked boxes get treated as proof that work is done. Existing test failures, skipped phases, and unavailable checks are not handled explicitly.
3. **Unsafe defaults.** Agents can weaken tests to reach green, discard unrelated changes, or commit and roll back without authorization.

Generic prompts alone were rejected because tool mappings and safety behavior stay ambiguous. Per-harness implementations were rejected because duplicated lifecycle rules drift.

## 3. Users

The design names no personas. These are inferred from its goals. **[Proposed]**

| User | Need |
| --- | --- |
| Developer using an AI coding agent | A repeatable path from request to verified change, with honest status. |
| Team adopting several harnesses | One set of lifecycle rules that behaves the same in OpenCode, Claude Code, and Codex. |
| Kit maintainer | A single source of truth for policy, and automated checks that catch structural drift. |

## 4. Goals

| ID | Goal |
| --- | --- |
| G1 | Provide six skills: define, assess, strategize, execute, verify, status. |
| G2 | Separate lifecycle policy, repository facts, and harness tool mappings. |
| G3 | Make every phase's inputs, outputs, skip conditions, and recovery behavior explicit. |
| G4 | Route by complexity, and let risk set the minimum validation. |
| G5 | Report completion from evidence, not file existence or checked boxes. |
| G6 | Work with or without specialist delegation and advanced harness tools. |
| G7 | Recommend a model tier per phase and chunk, as advice only, without changing workflow state, routing, or review level. |
| G8 | Keep the user at the requirements and behavior level: the agent decides technical and architectural choices unless the user asks to decide them. |

## 5. Non-goals

- Depending on an external workflow framework.
- Bundling a project constitution, named specialist agents, or language, package-manager, or deployment assumptions.
- Automatic destructive recovery, unrequested scope expansion, or weakening tests to reach green.
- Unsupported efficiency claims or simulated tool execution.
- Modifying or installing the extracted source package. It stays as source material (`sdlc-commands-archive/`).
- A mutating installer in the first version. Packaging is documented, and setup is manual with explicit user permission.

## 6. Functional requirements

### 6.1 Skills and artifacts

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-1 | Ship six skills, each with a concise `SKILL.md` and selectively loaded `references/`. | G1 |
| FR-2 | Each feature has five canonical artifacts kept together: `definition.md`, `assessment.md`, `strategy.md`, `execution.md`, `verification.md`. | G1, G3 |
| FR-3 | A definition captures requirements, acceptance criteria, scope, complexity, and risk. | G3, G4 |
| FR-4 | An assessment records the observed impact of the change on the repository. | G3 |
| FR-5 | A strategy records ordered implementation chunks, dependencies, requirement IDs, validation gates, and recovery. | G3 |
| FR-6 | Execution records progress and command results, and can resume from an interrupted `execution.md`. | G3 |
| FR-7 | Verification maps each requirement to current evidence. | G5 |
| FR-8 | Status reports where a feature stands, what is blocked or stale, and the next step. It distinguishes implementation complete from independently verified complete. | G5 |

### 6.2 Routing and skipping

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-9 | Route work by complexity. A low-risk trivial feature can execute from its definition alone. | G4 |
| FR-10 | Risk overrides shortcuts. A "trivial" or "low-risk" label that has not been verified does not permit skipping. Changes touching authentication, access control, data, or shared code need an assessment. | G4 |
| FR-11 | A skipped phase is intentional and recorded. It is not treated as a missing prerequisite. | G3 |

### 6.3 Repository discovery

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-12 | Read applicable local instructions and inspect repository configuration to find structure, validation commands, and constraints. | G2 |
| FR-13 | Never treat command strings found in prose as trusted configuration. | G2 |
| FR-14 | Ask only about unresolved user-owned choices: behavior, scope, success criteria, and authorization. Decide technical and architectural choices and record them. Label unavailable checks `unverified`. | G2, G5 |
| FR-15 | Repository facts live in repository-owned artifacts, not in distributed skill text. | G2 |
| FR-16 | Default artifact location is `.sdlc/<feature-id>/`, with project-wide reports in `.sdlc/_reports/`. An existing project convention or an explicit user choice overrides it. Never silently pick a feature when several match. Existing `specs/` directories are not moved automatically. | G2 |

### 6.4 Harness boundary

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-17 | Adapters describe skill discovery, file operations, search, command execution, questions, task tracking, delegation, and result collection. The shared core refers to capabilities, not tool names. | G2, G6 |
| FR-18 | Document adapters for OpenCode, Claude Code, and Codex, plus a generic capability fallback. | G6 |
| FR-19 | Fallbacks: chat replaces missing question tools, artifact checklists replace task tracking, and single-agent execution replaces delegation. | G6 |
| FR-20 | Missing command execution has no fallback. Affected checks stay `unverified` or `blocked` and are never reported as passed. | G5, G6 |
| FR-21 | Adapters never change lifecycle policy. Local governing instructions and the harness's actual permissions still apply. | G2 |
| FR-22 | Native mappings are checked against current official documentation before support is claimed. Untested runtimes are labeled as such. | G6 |

### 6.5 Safety and quality

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-23 | Preserve unrelated uncommitted changes. | — |
| FR-24 | Do not commit, publish, install, or destructively roll back without authorization. | — |
| FR-25 | Changing test expectations needs justification from approved requirements. Removing or skipping tests, or weakening quality gates, is not a repair. | G5 |
| FR-26 | Existing failures stay visible and are checked for changed causes or expanded impact. | G5 |
| FR-27 | Validation outcomes are `verified`, `failed`, `blocked`, or `unverified`. | G5 |
| FR-28 | Evidence identifies the command or observation, working context, result, and relevant revision. | G5 |
| FR-29 | Higher-risk changes require explicit review and validation of the affected risks. Missing evidence blocks verified completion. | G4, G5 |

### 6.6 Model selection

Source: `contracts/model-selection.md`. The approved design doc does not cover this feature; the contract is its authority. The contract names tiers only, and adapters give example model families. Its Execution mode section adds the user's choice between in-line and delegated execution (FR-42 to FR-44).

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-30 | Define three tiers: `frontier` (most capable, most expensive), `standard` (capable, mid-cost), and `low-cost` (cheapest). | G7 |
| FR-31 | Provide a default task map. Complex planning is `frontier`. Define, assess, and final integration are `standard`. Reviews, verify, and status are `standard`. Micro-task execute chunks are `low-cost`. Any unlisted task is `frontier`. | G7 |
| FR-32 | Bump define, assess, and final integration to `frontier` when complexity is `complex` or risk is `high` or `unknown`, and for no other values. | G4, G7 |
| FR-33 | High-risk and unknown-risk work always recommends `frontier`, for every phase and chunk, including reviews. Risk takes precedence over complexity. | G4, G7 |
| FR-34 | Run a router step, not a skill or agent, that spawns no model. For each task it outputs the tier, a one-line reason, and the signals used with their sources. Define with no recorded risk uses `unknown`. | G7 |
| FR-35 | Recommend `low-cost` only for an atomic task with a stated interface and a named validation gate. Otherwise step up to `standard`. | G7 |
| FR-36 | Escalate on repeated gate failure: `low-cost` after 3 failed attempts goes to `standard`, `standard` after 2 goes to `frontier`, and `frontier` after 1 stops and asks the user. A stop is a `blocked` state. | G5, G7 |
| FR-37 | Record every attempt and escalation in `execution.md`. A retry never passes a gate. Only current evidence from its named check does. Escalation never weakens, skips, or deletes a test or gate. | G5, G7 |
| FR-38 | Record a `Model tier` field (tier, one-line reason, `applied` or `not applied`) on every canonical artifact and per chunk in `strategy.md` and `execution.md`. Every phase report, including status, states the recommended tier. | G7 |
| FR-39 | Recommendations are advisory only. A recommendation never switches a model, never authorizes delegation, and never overrides the user's or harness's model setting. Only the user's choice in the execution mode (FR-42) authorizes delegation. When the harness cannot select models, the router still runs and the result is labeled `not applied`. | G6, G7 |
| FR-40 | The contract makes no claim about cost or speed effects of tiering. | G7 |
| FR-42 | Execution mode: before the first execute chunk, ask the user once whether to run in-line in this session or delegated to sub-agents on cost-effective models, with a recommendation and a one-line reason. Count the chunks in `strategy.md`, or one step when the strategy skip is recorded. Recommend delegated when there is more than one step, and in-line for one step or none or when every step is on the most capable tier (high or unknown risk). Do not ask again when the choice is recorded or already stated, and a resumed run reuses it. | G6, G7 |
| FR-43 | The user's choice, not a tier recommendation, authorizes delegating only this feature's implementation chunks. It never authorizes commit, push, install, or a destructive action, and a denied action or tool is never delegated. Delegates run one at a time in strategy order. A delegate's claim is not evidence: the executing agent runs the check and records the evidence, and delegation never weakens, skips, or deletes a test or gate. | G5, G6 |
| FR-44 | A harness that cannot delegate, or cannot ask, works in-line and says so. A harness that can delegate but cannot choose a model for the delegate runs it on the harness default and records the tier `not applied`. A tier is `applied` only when the delegate ran on a model for that tier. Record the mode, the recommendation, and who decided in an `Execution mode` field of `execution.md`. The question says delegated aims to lower cost and promises no saving (FR-40). | G6, G7 |

Model selection defines no workflow states, routes, or review levels of its own. These stay defined in `lifecycle.md`, `artifacts.md`, and `safety.md`.

### 6.7 User interaction

Source: Decision ownership and Chat reports in `contracts/lifecycle.md`.

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-41 | Chat reports are short and in plain language: outcome, what the user must decide, next step. IDs and contract terms stay in the artifacts unless the user asks. | G8 |

### 6.8 Feature status tracking

Source: Feature status tracking in `contracts/artifacts.md` and the Tracking write exception in `contracts/lifecycle.md`.

| ID | Requirement | Goal |
| --- | --- | --- |
| FR-45 | A feature may carry a `status.json` beside its artifacts. It is a supporting file, not a sixth canonical artifact, and never proof of verification. Status never writes, repairs, or trusts it over canonical artifacts and evidence. | G3, G5 |
| FR-46 | Define, assess, strategize, execute, and verify record into it only after the feature is selected. Tracking is prospective only and never reconstructs history. Missing values stay unknown with a reason, never zero. Usage is recorded only when the harness exposes it, and is never invented. | G5 |
| FR-47 | Writes use a standard-library Python helper bundled with the status skill, single-writer, via a temporary sibling and rename. Concurrent writers are unsupported and there is no crash-durability guarantee. Without `python3` or a permitted write, report "tracking unavailable"; never install anything or bypass a denial. | G5, G6 |

## 7. Packaging and distribution

| ID | Requirement |
| --- | --- |
| PK-1 | Canonical content lives under `skills/`, `contracts/`, and `adapters/`. Shared policy has a single source of truth. |
| PK-2 | Distributed content is Markdown. Local validation uses the Python standard library, as development tooling only and not a requirement on consuming projects. |
| PK-3 | Skills reference shared contracts by relative path, so the bundle installs as a whole. Installing an isolated skill directory is unsupported. |
| PK-4 | There is no installer. Each adapter documents manual setup, collision checks (never overwrite), reload, invocation, and a manual-load fallback. |
| PK-5 | The status tracking helper and its guide live under `skills/sdlc-status/references/` and travel with the complete bundle. The helper is optional and runs only when explicitly invoked. |

## 8. Success criteria

The design defines validation but no product metrics. The criteria below are testable from it. **[Proposed]**

1. `scripts/validate_kit.py` exits 0 on the bundle and on a relocated copy. It checks metadata, references, dependencies, and package boundaries.
2. Behavioral scenarios in `tests/scenarios.md` cover phase shortcuts, high-risk changes, unavailable capabilities, baseline failures, and interrupted execution.
3. No skill or contract names a specific language, package manager, deployment target, or named specialist agent.
4. In scenario review, no run reports `verified` without cited evidence that meets FR-28.
5. Each adapter states what is documented versus actually run.
6. The model-selection router, applied to every row of the default task map, bump rule, risk override, and micro-task rule, yields the tier the contract specifies, and `tests/test_model_selection.py` passes. `tests/test_execution_mode.py` covers the execution-mode rules (FR-42 to FR-44).

## 9. Constraints and assumptions

- The kit runs in whatever permissions the harness grants. It cannot assume tools exist.
- Native harness behavior may change, so mappings need re-checking against official documentation (FR-22).
- No harness runtime has been run against the kit. Behavior in OpenCode, Claude Code, and Codex is documented expectation, and the scenarios are unrun specifications.
- Status tracking behavior in OpenCode, Claude Code, and Codex (clock, telemetry, permitted writes) is untested. Helper and distribution tests use isolated fixtures and are not installation or runtime evidence.
- That Claude Code, OpenCode, and Codex can choose a model for a delegate is user-supplied (2026-10-31) and not checked against their documentation. The adapters label it that way.

## 10. Open questions

1. **Design doc coverage.** The design doc now matches the `.sdlc/` location but still doesn't describe model selection. Should it gain a section?
2. **Metrics.** Is verification of behavioral scenarios against real harnesses a release gate or a later milestone?
3. **Personas.** Confirm the inferred users in section 3.
