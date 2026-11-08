# Lifecycle Contract

This file is the single authoritative source for lifecycle policy: workflow states, validation outcomes, routing, state precedence, and the six phase contracts. Artifact formats are in [artifacts.md](artifacts.md). Safety and authorization rules are in [safety.md](safety.md). Skills and adapters refer to this file instead of restating policy.

## Workflow states

A feature is in exactly one workflow state:

- `defined`: a definition exists with requirements, acceptance criteria, scope, complexity, and risk.
- `assessed`: observed impact is recorded, or the assessment was deliberately skipped.
- `planned`: implementation chunks and gates are recorded, or the strategy was deliberately skipped. A complete definition with both skips recorded and no execution yet is `planned`.
- `executing`: execution has started and at least one chunk is incomplete.
- `implemented`: every planned chunk is complete. This does not mean independently verified.
- `verified`: the feature is `implemented` and current evidence with outcome `verified` exists for every required criterion; for high risk, the risk-specific review gate is also met.
- `blocked`: an active blocker prevents progress.

## Validation outcomes

Validation outcomes describe a single check or a whole verification. There are exactly four:

- `verified`: the check ran in a recorded context and its result satisfies the requirement.
- `failed`: the check ran and its result does not satisfy the requirement.
- `blocked`: the check could not run because of an active blocker.
- `unverified`: the check was not run or no evidence exists. A required check that is unavailable is `unverified`, never `verified`.

## Separate fields

Phase completion, skips, and validation outcomes are separate fields and must not be inferred from one another. A phase may be complete with a failed validation outcome. A skipped phase is a recorded skip, not a completed phase and not a missing prerequisite. A checked box or an existing file is never a validation outcome. An evidence outcome of `verified` applies to one check and does not by itself make the workflow state `verified`; the workflow state is `verified` only under the conditions in State precedence.

## Routing

Complexity is one of trivial, simple, moderate, or complex. Risk is one of low, medium, or high. Risk takes precedence over complexity shortcuts. Only low-risk work has shortcuts.

| Risk | Complexity | Assessment | Strategy | Review |
| --- | --- | --- | --- | --- |
| low | trivial | skip | skip | standard |
| low | simple | required | skip | standard |
| low | moderate | required | required | standard |
| low | complex | required | required | standard |
| medium | any | required | required | standard |
| high | any | required | required | risk-specific review |

- Skip means allowed, not mandatory. A skip is valid only when recorded in the definition (see [artifacts.md](artifacts.md)).
- Medium risk defaults to assessment and strategy. No medium-risk shortcut is defined.
- High risk always requires assessment, strategy, and risk-specific review of the affected risks, regardless of complexity. Unavailable evidence for those risks blocks `verified`.
- If risk or complexity changes after routing, re-route from this table and record any skip that no longer applies as invalid.

## Unknown risk

When risk cannot yet be determined, no shortcut applies: it is not low. Assessment is required and the next phase is a provisional assessment, whose observed risk is then recorded in the definition. Routing stays provisional until risk is recorded as low, medium, or high; the review level is determined from that observed risk, not assumed beforehand. Strategy and any skip are decided only after re-routing from the Routing table.

## Standard review

Standard review applies to low-risk and medium-risk work. The verify phase maps every requirement to current evidence with an outcome and applies State precedence; there is no risk-specific review record and no separate reviewer is required. It never lowers the evidence bar: `verified` still needs current evidence with outcome `verified` for every required criterion.

## Decision ownership

The user decides what is wanted: requirements, user stories and expected behavior, what success looks like, and scope. The user also decides what the agent may do. Technical and architectural choices belong to the agent: decide them, record each in the phase artifact with a one-line reason so the user can overrule it, and do not ask about them. Present architectural choices to the user only when the user asks, or says they want to decide them.

Ask only when the answer is the user's and cannot be reasonably decided for them. These asks are always mandatory:

- authorization to commit, publish, install, or take any destructive action
- an ambiguous action word such as "ship", which authorizes nothing until the user says what it covers
- several features that could match the request
- scope, expected behavior, or success criteria that the request leaves open

Do not repeat answered questions. If the user delegates a technical choice, decide it and record it. If the user delegates a user-owned choice, offer a recommended default to accept; it stays unresolved until accepted. Let the harness manage how questions are presented.

## Harness boundary

Model choice, delegation, retry mechanics, tools, and task tracking belong to the harness under its permissions and the user's instructions. No execution-mode question or model recommendation is required. The plan must work single-agent; delegation is optional and never authorizes a denied action. A delegate's claim is not evidence: the executing agent checks the result against the named gate. Retries do not pass a gate without current evidence, and may not weaken a check, bypass approval, or expand scope. Automatic feature tracking remains required under the Tracking write exception.

## Chat reports

Every phase reports in chat in short, plain language: the outcome first, what is needed from the user (if anything), then the next step. Requirement and criterion IDs, file-level detail, and contract terms stay in the artifact unless the user asks.

## Unresolved definitions

When user-owned questions (see Decision ownership) remain unanswered, ask before writing unless writing a draft is authorized. If authorized, record a draft `definition.md` with the unresolved items listed and affected criteria marked pending, then stop and wait for the user's answers; ask no further questions and start no later phase. In a draft, risk may be recorded as `unknown` and complexity as `undecided`; neither enables a shortcut, and routing stays provisional (see Unknown risk). A draft definition does not make the feature `defined`, and execution does not start from it. The feature becomes `defined` only after the unresolved items are answered or recorded as accepted and the artifact status is `complete`.

## Risk-specific review gate

For high-risk work, risk-specific review is recorded in `verification.md` as review records (see [artifacts.md](artifacts.md)), one per affected risk named in the definition or assessment. The verify phase checks the gate: every affected risk needs a current review record with outcome `verified`. A missing, stale, `failed`, `blocked`, or `unverified` review record keeps the feature short of `verified` and the verification outcome `unverified` or `failed` as recorded, never `verified`. The feature stays `implemented`, unless an active blocker is recorded, which makes it `blocked` by State precedence. Review is performed by the verify phase or by a reviewer it records; a reviewer's claim without a review record does not count.

## Definition-only execution

Execution may proceed from `definition.md` alone only when the work is low-risk and trivial and both skips are recorded in the definition metadata. Any other missing planning artifact is a missing prerequisite, not a skip. Execution never infers a skip from an absent file.

## State precedence

When evidence about a feature's state conflicts, resolve it in this order:

1. Active blockers outrank progress. If a blocker is recorded and unresolved, the state is `blocked` regardless of completed chunks.
2. Existing execution state outranks intentionally absent planning files. If `execution.md` records progress, the state is at least `executing`, even if assessment or strategy was skipped.
3. `implemented` requires every planned chunk to be complete. Partially complete chunks are `executing`.
4. `verified` requires `implemented` first, and current evidence with outcome `verified` for every required criterion and, for high risk, the review gate met. Current evidence with outcome `failed`, `blocked`, or `unverified` does not satisfy a criterion and never supports the `verified` state. Evidence that predates a change to its inputs, or whose input fingerprint differs from the inputs now, is not current.
5. Changed inputs invalidate dependent evidence and require re-evaluation of the dependent phases. A feature that was `verified` returns to `implemented` until evidence is refreshed.

## Tracking write exception

After unambiguous feature selection and permitted path discovery, define, assess, strategize, execute, and verify automatically maintain only the selected feature's `status.json`, under the field/event contract in [artifacts.md](artifacts.md). This is an explicit exception to their artifact-only write limits, not a source-write permission. It permits only that JSON and uniquely named writer-owned temporary siblings in the same feature directory; no arbitrary supporting files, other feature records, installed files, or parent-directory discovery by mutation. Creation of the selected feature directory is allowed only when the phase is already authorized to create its canonical artifact there. Existing features without JSON remain valid and initialize prospectively on their next mutating phase, never by reconstructing missing history.

Record phase start before phase work and phase end when control permits, including draft definitions and blocked/failed early exits. Record execution chunk-attempt start/end at actual gate-attempt boundaries, keeping retries distinct and linking canonical evidence references. Capture a snapshot when canonical facts change and at phase end. A start is not phase completion; a draft is not `defined`. On hard interruption, leave open runs/attempts incomplete; do not fabricate end observations. When a blocker or denial occurs before a writer is usable, disclose unavailable tracking rather than claim an event was persisted. Recording failure never erases canonical progress, satisfies a gate, or upgrades state.

Safe persistence is single-writer and capability-based, not a command/tool requirement. Validate existing and candidate records, feature identity, version, event references, and derived fields before replacement. Refuse symlinks (including unsafe feature-directory path components), nonregular destinations, malformed records, unsupported versions, and identity mismatch without overwrite or automatic repair. Serialize valid JSON to a uniquely created temporary sibling, then use atomic replacement only when permitted and supported. On serialization/write/replacement failure preserve previous bytes and report the limitation; remove only temporary files created by this write. Never truncate the destination in place or delete unrelated temporary files. Lack of commands, safe replacement, or permission means tracking unavailable, not installation, bypassing denial, unsafe fallback, or a false persistence claim. A manual fallback must provide the same validation and safe persistence guarantees or not write. Concurrent writers and recovery/migration of rejected records require separately authorized work.

Status reads canonical artifacts first, resolves current lifecycle state and blockers using State precedence, and checks evidence fingerprints before consulting the JSON snapshot. Missing/malformed/unsupported JSON is a tracking limitation, not a missing prerequisite. Mark stale, conflicting, or uncheckable snapshots explicitly and report the canonical-supported state and next action instead; cached `verified` cannot override changed inputs. Neither status nor a separately requested status report creates, updates, or repairs tracking. Tracking and writer temporary files are excluded from dependent evidence fingerprints, like evidence outputs, unless a check intentionally tests fixed tracking fixtures; automatic recording must not self-invalidate unrelated evidence.

## Phase contracts

Every phase contract uses the same seven fields. Values in these contracts must agree with Routing and State precedence above.

### define

- Inputs: user request, applicable local instructions, existing feature directories.
- Outputs: `definition.md` with requirements, acceptance criteria, scope, complexity, risk, and any recorded skips.
- Allowed skips: none.
- Required artifacts: none.
- Evidence: none produced; unresolved user-owned choices are asked rather than assumed, and technical choices are decided and recorded (see Decision ownership).
- Read-only: no. Writes only `definition.md`, except the Tracking write exception; never changes source files or runs implementation.
- State precedence: follow the State precedence section of this contract.

### assess

- Inputs: `definition.md`, repository files and configuration.
- Outputs: `assessment.md` recording observed impact, affected areas, and risks.
- Allowed skips: low-risk trivial only, recorded in the definition.
- Required artifacts: `definition.md`.
- Evidence: observations with file or command references; no claims without an observation.
- Read-only: source. Writes only `assessment.md`, except the Tracking write exception.
- State precedence: follow the State precedence section of this contract.

### strategize

- Inputs: `definition.md`, `assessment.md` unless its skip is recorded.
- Outputs: `strategy.md` recording implementation chunks, gates, and the validation planned per requirement.
- Allowed skips: low-risk trivial, low-risk simple; each recorded in the definition.
- Required artifacts: `definition.md`; `assessment.md` unless skipped.
- Evidence: gates name the check that will produce evidence; no results are claimed.
- Read-only: source. Writes only `strategy.md`, except the Tracking write exception.
- State precedence: follow the State precedence section of this contract.

### execute

- Inputs: `definition.md`, and `assessment.md` and `strategy.md` unless their skips are recorded.
- Outputs: source changes within scope and `execution.md` recording chunk progress, command results, and blockers.
- Allowed skips: none.
- Required artifacts: `definition.md`; `assessment.md` and `strategy.md` unless skipped under Routing.
- Evidence: command results are recorded with the fields in the evidence record; they support `implemented`, not `verified`.
- Read-only: no. Changes source within the approved scope, writes `execution.md`, and applies only the Tracking write exception for automatic tracking.
- State precedence: follow the State precedence section of this contract.

### verify

- Inputs: `definition.md`, `execution.md`, and the planning artifacts that exist.
- Outputs: `verification.md` mapping every requirement to evidence records and outcomes, plus review records for risk-specific review when risk is high.
- Allowed skips: none.
- Required artifacts: `definition.md`, `execution.md`.
- Evidence: fresh evidence records for every required criterion; stale or missing evidence is `unverified`. For high risk, a current risk-specific review record per affected risk is required (see Risk-specific review gate).
- Read-only: source. Writes only `verification.md`, except the Tracking write exception; never edits source to make a check pass.
- State precedence: follow the State precedence section of this contract.

### status

- Inputs: all existing artifacts in the feature directory and repository revision state.
- Outputs: no artifact; a report of state, blockers, skips, stale evidence, and the next phase.
- Allowed skips: none.
- Required artifacts: none; reports what is present and what is missing.
- Evidence: reads recorded evidence and checks currency; never generates or upgrades evidence.
- Read-only: yes. Modifies nothing, unless the user explicitly requests a report file, in which case it writes only that named file; never writes or repairs `status.json`, even when a report is requested.
- State precedence: follow the State precedence section of this contract.
