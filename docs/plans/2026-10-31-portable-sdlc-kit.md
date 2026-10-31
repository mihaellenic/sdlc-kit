# Portable SDLC Kit Implementation Plan

> For implementers: execute tasks in order, track the checkboxes, and verify each deliverable before proceeding. Do not commit or publish without user authorization.

**Goal:** Produce six standalone SDLC skills with project-neutral contracts and thin multi-harness adapters.

**Architecture:** Lifecycle rules live in shared contracts; each skill defines one phase and loads only relevant references. Adapters map capabilities to native tools without changing lifecycle policy. The extracted package remains an untouched reference.

**Tech stack:** Markdown with YAML frontmatter; Python 3 standard-library validation and unittest. Consuming projects need neither Python nor a prescribed application stack.

**Spec:** `docs/designs/2026-10-31-portable-sdlc-kit.md` (approved design; planner calls explicitly marked).

## Global constraints

- No external workflow-framework dependency or references in distributed content.
- No project-specific constitutions, deployment assumptions, named specialist agents, or unsupported efficiency claims.
- Preserve `sdlc-commands-export/`, the original archive, and export summary unchanged.
- Never silently weaken verification when a harness capability is unavailable.
- No implementation of a mutating installer in this version.
- No commits, publication, destructive recovery, or user configuration changes without authorization.

## File map

- `README.md`: purpose, lifecycle overview, supported adapters, setup, and validation.
- `contracts/lifecycle.md`: feature selection, phase contracts, routing, state precedence, and resume rules.
- `contracts/artifacts.md`: artifact fields and evidence schema.
- `contracts/safety.md`: authorization, scope, test integrity, and baseline treatment.
- `skills/sdlc-{define,assess,strategize,execute,verify,status}/SKILL.md`: six independently discoverable entry points.
- `skills/sdlc-<phase>/references/`: phase-specific templates and examples, added only where used.
- `adapters/{generic,opencode,claude-code,codex}.md`: capability mappings and installation/discovery guidance.
- `tests/test_validate_kit.py`: validator unit tests using temporary fixtures.
- `tests/test_contracts.py`: structural lifecycle/package checks.
- `tests/scenarios.md`: behavioral inputs and observable pass/fail rubrics.
- `tests/results/`: actual behavioral evidence, not fabricated expected transcripts.
- `scripts/validate_kit.py`: read-only package validator.

## Review focus

1. Multiple matching features: ask for selection rather than modifying the latest feature accidentally (Task 2).
2. A previously failing test now fails for a different reason: do not classify it as harmless solely by test name (Task 5).
3. Missing execution or delegation tools: preserve the verification bar and accurately disclose limitations (Tasks 5–7).
4. Interrupted execution with user edits: reconcile state without overwriting artifacts or resetting the workspace (Task 5).
5. Distribution relocates a skill: detect broken shared-reference paths and document complete bundle placement (Tasks 1 and 7).

## Task 1: Establish package validation

**Files:** Create `scripts/validate_kit.py`, `tests/test_validate_kit.py`.

**Interface:** `validate(root: Path) -> list[str]` returns deterministic relative-path diagnostics. CLI `python3 scripts/validate_kit.py [root]` exits 0 when valid, 1 on validation errors; omitted root resolves to the repository containing the script, not the caller's working directory. Validate only the new kit, excluding historical source and planning documents.

- [ ] Write temporary-fixture tests: `test_missing_skill_is_reported`, `test_frontmatter_requires_matching_name_and_description`, `test_missing_local_reference_is_reported`, `test_reference_cannot_escape_bundle`, `test_valid_bundle_passes`, `test_cli_root_is_independent_of_cwd`.
- [ ] Run `python3 -m unittest discover -s tests -p test_validate_kit.py -v`; confirm failure before implementation.
- [ ] Implement checks for all six skill directories, simple scalar `name` and `description` frontmatter, matching directory/name, descriptions starting `Use when`, required contract and adapter files, and local Markdown references. Allow HTTP links and fragment-only links; reject unresolved local files and paths escaping the kit. Do not follow symlinks outside the bundle.
- [ ] Add fixture assertions rejecting archived project identifiers, hardcoded specialist names, and prohibited framework references in distributed files. Generate the prohibited-token inputs in test code; do not scan the archive, plans, or test fixtures as distributed content.
- [ ] Re-run unit tests; require all PASS. The validator on the actual root should still report missing deliverables until later tasks complete.

## Task 2: Define shared contracts

**Files:** Create `contracts/lifecycle.md`, `contracts/artifacts.md`, `contracts/safety.md`, `tests/test_contracts.py`, `tests/scenarios.md`.

**Interface:** All skills use one feature directory with the five canonical artifacts. Validation outcomes are exactly `verified`, `failed`, `blocked`, `unverified`; workflow states are `defined`, `assessed`, `planned`, `executing`, `implemented`, `verified`, `blocked`. Phase completion, skips, and validation outcomes are separate fields.

- [ ] Write failing structural tests for canonical artifact names, all six phase input/output contracts, explicit definition-only execution, risk precedence, four validation outcomes, and authorization rules. Assert presence of contract sections; do not present keyword checks as behavioral proof.
- [ ] Run `python3 -m unittest discover -s tests -p test_contracts.py -v`; confirm missing-contract failures.
- [ ] Specify artifact metadata: feature ID, artifact version, status, source revision, dependencies, and deliberate skips. Define evidence fields: requirement ID, command/observation, working directory, revision and dirty-worktree context, result, outcome, and limitation.
- [ ] Define routing: low-risk trivial changes may skip assessment and strategy; low-risk simple changes may skip strategy after assessment; moderate/complex changes use both. High risk always requires assessment, strategy, and risk-specific review regardless of complexity.
- [ ] Define state precedence: active blockers outrank progress; existing execution state outranks intentionally absent planning files; `implemented` requires completed chunks, while `verified` requires current evidence for every required criterion. Changed inputs invalidate dependent evidence and require re-evaluation.
- [ ] Add scenarios for ambiguous feature selection, high-risk trivial requests, unavailable required checks, and stale verification after edits. Add safety rules for test changes, baseline failures, scope, and authorization.
- [ ] Re-run structural tests; require PASS and manually review contradictions across the three contracts.

## Task 3: Implement the define skill

**Files:** Create `skills/sdlc-define/SKILL.md`, `skills/sdlc-define/references/definition-template.md`; extend `tests/scenarios.md` and `tests/test_contracts.py`.

**Interface:** Consumes user intent and discovered repository constraints; produces `definition.md` with identified requirements, measurable acceptance criteria, in/out scope, assumptions, complexity, risk, and routing.

- [ ] Add a baseline scenario: a repository without an existing specs directory, an unclear request, and no recognized application stack. Record what an agent does without the new skill before authoring guidance.
- [ ] Add a failing structural test for the entry point's frontmatter, required local links, and template fields.
- [ ] Write the concise skill and template. Discover rather than assume project facts; resolve consequential ambiguity; never impose an arbitrary question cap. Follow existing artifact conventions or the documented default after checking for collisions.
- [ ] Run the structural tests and repeat the scenario with the skill. Require explicit unresolved assumptions, no invented stack, and correctly justified routing. Save actual inputs, outputs, and rubric results under `tests/results/define.md`.

## Task 4: Implement assess and strategize skills

**Files:** Create the assess and strategize `SKILL.md` files and their `references/assessment-template.md` and `references/strategy-template.md`; extend tests and scenarios.

**Interfaces:** Assess consumes definition and repository evidence, produces impact analysis, adjusted risk/complexity, required checks, and routing. Strategize consumes definition and assessment, produces ordered chunks with dependencies, requirement IDs, validation gates, and non-destructive recovery procedures.

- [ ] Baseline the assessment scenario: a low-effort authentication change initially labeled trivial. Require observed impact to override the shortcut; record the unassisted result before writing the assess skill.
- [ ] Write assess structural tests, observe failure, author the skill/template, and repeat the behavioral scenario. Require no named specialists and no invented repository facts.
- [ ] Baseline the strategy scenario: a cross-component change with optional parallel work and no delegation capability. Require an executable single-agent plan before writing the strategize skill.
- [ ] Write strategy structural tests, observe failure, author the skill/template, and repeat the scenario. Every chunk must identify scope, dependencies, acceptance evidence, and an appropriate check; preserve required risk reviews.
- [ ] Run both skills' tests and save separate results under `tests/results/assess.md` and `tests/results/strategize.md`. Finish verifying each skill before moving to the next.

## Task 5: Implement safe execution

**Files:** Create `skills/sdlc-execute/SKILL.md`, `skills/sdlc-execute/references/execution-template.md`; extend tests and scenarios.

**Interface:** Consumes strategy, or assessment when strategy was legitimately skipped, or definition for a legitimate trivial path. Produces/resumes `execution.md`; does not silently create a new feature or mark it verified.

- [ ] Baseline scenarios for definition-only execution, interrupted execution with unrelated dirty files, and a baseline failure whose cause changes. Record actual behavior before authoring the skill.
- [ ] Add failing structural assertions for all supported input paths, resume reconciliation, evidence recording, and explicit authorization boundaries.
- [ ] Write the skill/template: inspect workspace state; record the validation baseline and unavailable checks; implement bounded chunks; verify against requirements; retain failures with diagnostic context. Stop for unresolved consequential decisions. Never reinterpret a changed failure as harmless solely because its test ID existed in the baseline.
- [ ] Require justification tied to approved requirements before changing test expectations; prohibit skipped/deleted tests or lowered thresholds as a route to green. Do not commit or roll back automatically.
- [ ] Run structural tests and repeat scenarios. Require preserved user work, no missing-assessment error on the valid trivial route, no hidden changed failures, and accurate blocked/unverified outcomes when commands cannot run. Save `tests/results/execute.md`.

## Task 6: Implement verification and status

**Files:** Create verify/status `SKILL.md` files and `references/verification-template.md` and `references/status-template.md`; extend tests and scenarios.

**Interfaces:** Verify consumes definition plus available lifecycle artifacts and current runtime evidence; produces `verification.md`. Status reads artifact metadata and evidence freshness, reports workflow state, limitations, and next valid action; no mutation by default.

- [ ] Baseline verification with definition/execution but no legacy `spec.md` or `tasks.md`, checked-off requirements without runtime evidence, and missing test execution capability.
- [ ] Write failing verify structural tests; author the skill/template; repeat scenarios. Require requirement-to-evidence mapping, all four outcomes, no false TDD chronology claims from checkboxes, and no verified-complete label with required checks missing. Save `tests/results/verify.md`.
- [ ] Baseline status with an implemented trivial feature that intentionally lacks assessment/strategy and an older passing verification invalidated by new changes.
- [ ] Write failing status structural tests; author the skill/template; repeat scenarios. Require `implemented` for completed execution without current verification, proper blocked-state precedence, no accidental feature selection, and no report-file writes unless requested. Save `tests/results/status.md`.
- [ ] Run all structural tests and inspect results for disagreement between execution, verification, and status.

## Task 7: Add adapters and distribution guidance

**Files:** Create `adapters/generic.md`, `adapters/opencode.md`, `adapters/claude-code.md`, `adapters/codex.md`, `README.md`; extend validator tests and behavioral scenarios.

**Interface:** Each adapter maps discovery, file reading/editing, search, command execution, questions, task tracking, delegation, and evidence collection. Shared contracts remain authoritative for lifecycle behavior; local governing instructions and actual tool permissions still apply.

- [ ] Add failing tests requiring every adapter's capability table, fallback rules, official-source references, and verification date. Add whole-bundle relocation fixtures to test references outside individual skill folders.
- [ ] Read current official harness documentation before defining native discovery paths or tool mappings. Record source URLs and verification date in each named adapter; mark untested runtime behavior explicitly instead of claiming verified support.
- [ ] Write adapters and README. Explain complete bundle placement and how shared references resolve; installing only an isolated skill directory is unsupported unless its references are included and validated. Do not add a mutating installer.
- [ ] Exercise generic fallbacks: chat questions, artifact checklists, single-agent work, and no command execution. Missing command execution must yield unverified/blocked evidence, never a fabricated pass.
- [ ] Run `python3 -m unittest discover -s tests -v` and `python3 scripts/validate_kit.py`; require all tests PASS and validator exit 0.

## Task 8: Review the complete lifecycle

**Files:** Update only defects found in new kit files; record final evidence in `tests/results/integration.md`.

- [ ] Run a complete low-risk trivial scenario and a high-risk scenario against the assembled kit, not isolated skill excerpts. Require the expected skipped/full paths and consistent final state.
- [ ] Check each design goal against its owning task and evidence. Behavioral scenarios must record tool availability and actual outputs; structural checks alone do not establish behavioral compliance.
- [ ] Review all distributed text for project coupling, duplicated policy, unsafe authority claims, unavailable dependencies, and exaggerated support claims.
- [ ] Re-run the entire test suite and package validator; report exact results and any scenarios or harnesses not exercised.
- [ ] Confirm the archived source is unchanged and review the final diff. Present changes for user review; leave committing and publication to explicit authorization.

## Execution handoff

Review the planner's implementation calls in the design before execution. Choose either task-by-task implementation with independent agent reviews, or implementation directly in this session followed by a final independent review. No implementation is authorized merely by the presence of this plan.
