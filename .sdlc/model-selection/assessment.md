# Assessment: Smart dynamic model selection

## Metadata

- Feature ID: model-selection
- Artifact version: 2
- Status: complete (the open items below are definition updates to confirm with the user, not blockers to strategy)
- Source revision: 1667bd8 (worktree dirty: modified `README.md`, `contracts/artifacts.md`, `skills/sdlc-define/SKILL.md`, `skills/sdlc-status/SKILL.md`, `tests/test_contracts.py`, none made by this feature; untracked `.sdlc/`, `scripts/__pycache__/`, `tests/__pycache__/`)
- Dependencies: definition.md v8
- Deliberate skips: none

## Observations

- O1: Read `contracts/lifecycle.md` in full (Routing, Unknown risk, State precedence, six phase contracts) | source: `contracts/lifecycle.md` | result: risk values are low/medium/high; `unknown` exists only in the Unknown risk section. Nothing in routing, states, or review level references a model or tier. A tier line is additive and needs no change to the Routing table or the state list.
- O2: Read `contracts/artifacts.md` Artifact metadata | source: `contracts/artifacts.md` | result: metadata is a fixed bullet list of seven fields shared by all five canonical artifacts. Adding `Model tier` is an additive bullet.
- O3: Read `skills/sdlc-execute/SKILL.md` steps 6-7 and Stop and ask | source: `skills/sdlc-execute/SKILL.md` | result: step 6 says "A gate failing is not passed; stop at the gate." Nothing defines a bounded retry. R6 adds retries at a gate, so the wording must say a retry within a gate does not pass it (definition v8 R6 and AC6 now require this).
- O4: Read `contracts/safety.md` | source: `contracts/safety.md` | result: delegation is optional with single-agent fallback, and Test changes forbids weakening a test to get a pass. A low-cost recommendation implies handing work to another model, which is delegation and needs authorization.
- O5: Enumerated templates | source: `skills/*/references/` | result: six templates, five artifact templates plus `status-template.md`, a report template (41 lines). `strategy-template.md` and `execution-template.md` already have a `### C<n>` chunk block. Definition v8 now includes `status-template.md` in scope.
- O6: Read `scripts/validate_kit.py` | source: `scripts/validate_kit.py:36` | result: `CONTRACTS = ("lifecycle", "artifacts", "safety")` is a fixed tuple, so the new contract is not required until the tuple is changed. The validator checks local links in distributed `.md` files and forbids terms such as `superpowers`, `speckit`, `bmad`.
- O7: Read test coupling | source: `tests/test_validate_kit.py:27,55`, `tests/test_contracts.py:33-39,94-98`, `tests/test_adapters.py:45,152-160` | result: `build_valid()` builds a minimal kit from `CONTRACTS = ["lifecycle","artifacts","safety"]`; once the validator requires the new contract, that fixture must add it or every valid-kit test fails. `METADATA` is checked by lowercase substring, so a new field breaks nothing and needs its own assertion. Adapter tests check fixed section names and `CHECK_DATE = "2026-10-31"` in Sources.
- O8: Ran `python3 scripts/validate_kit.py` and `python3 -m unittest discover -s tests` at 1667bd8 with the dirty worktree in O13 | source: both commands, cwd repo root | result: validator exit 0, no output; 181 tests, OK. The definition's baseline says 179: the 2 extra tests are in the uncommitted `tests/test_contracts.py` change (O13). One earlier run in this session showed 3 failures while that change was being edited; a rerun seconds later passed (O14).
- O9: Ran `grep -i -c` and `grep -i -w` for `sol|luna|astra|gpt|opus|haiku|sonnet` over `contracts/*.md` | source: `contracts/*.md` | result: unbounded matches come from "resolve" and "unresolved"; `-w` matches nothing. Definition v8 AC1 now uses the word-boundary form.
- O10: Compared repo and installed copies | source: `diff -rq` of `contracts/`, `adapters/`, and each `skills/sdlc-*` against `~/.claude/` (run before the changes in O13) | result: identical then; real directories, not symlinks. They do not follow repo changes automatically; not re-compared after O13.
- O11: Read all four adapters' Sources and Untested sections | source: `adapters/*.md` | result: the date `2026-10-31` means "documentation read". No adapter records anything model-related. No harness has been run.
- O12: No `.gitignore` | source: repo root | result: both `__pycache__` folders are untracked artifacts of running tests, not part of this change.
- O13: `git status` and `git diff` | source: `git diff` against 1667bd8 | result: another change, not made by this feature, is in the worktree and uncommitted: it moves the default feature directory from `specs/<feature-id>/` to `.sdlc/<feature-id>/` and adds "Local workflow files" and "Storage migration" sections to `contracts/artifacts.md`, a "Local workflow storage" section to `README.md`, path wording in `skills/sdlc-define/SKILL.md` step 2 and `skills/sdlc-status/SKILL.md` step 7, and two tests plus a changed assertion in `tests/test_contracts.py`. It says an existing `specs/` directory alone does not override the default, an explicit user choice does, and that existing artifacts are not moved without explicit authorization.
- O14: Reran checks twice | source: validator and `unittest` | result: first run after the edit began showed `FAILED (failures=3)` with the working tree changing between commands (`git status` listed 1, then 5 modified files); a rerun after a pause passed all 181. The failures were not captured, so their cause is unobserved. The worktree was being edited concurrently.

## Affected areas and impact

- `contracts/model-selection.md` (new): tiers, default map, router step, micro-task eligibility, risk override, escalation. No existing consumer. | supported by: O1, O6
- `contracts/artifacts.md`: one metadata bullet. The uncommitted storage change (O13) edits the same file, in the Feature directory area adjacent to Artifact metadata. | supported by: O2, O13
- Five artifact templates and the two chunk blocks: one metadata line each plus a per-chunk field; the execution template also gains attempt and escalation fields. | supported by: O5
- Six `SKILL.md` files and `status-template.md`: a contract link and a tier line in each report step; bounded-retry wording in the execute skill. `sdlc-define` and `sdlc-status` `SKILL.md` carry uncommitted edits from O13. | supported by: O3, O5, O13
- Four adapters: advisory statement, the router runs without model selection, example families with the v8 labels. | supported by: O11
- `scripts/validate_kit.py`, `tests/test_validate_kit.py`, `tests/test_contracts.py` (carries uncommitted edits from O13), `tests/test_adapters.py`, `tests/scenarios.md`, `README.md` (carries uncommitted edits from O13): updates needed to keep the kit consistent. | supported by: O6, O7, O13
- This feature's own artifacts: originally in `specs/model-selection/`; moved to `.sdlc/model-selection/` on the user's instruction (2026-10-31, "move to .sdlc/model-selection"). `definition.md` v8 and `assessment.md` v1 were already at the destination when I started; I kept v1 as a backup in the session scratchpad and replaced it with this v2. `definition.md` text still names `specs/` (lines 8, 28, 41). | supported by: O13
- `lifecycle.md` Routing table, states, and review levels: not affected (A2). | supported by: O1
- Installed copies in `~/.claude/`: unchanged by this work; they go stale after the change. Out of scope and outside the repo. | supported by: O10

## Risks

- Compatibility / consistency of authoritative contracts: a new metadata field and a new contract touch files that six skills, four adapters, and 181 tests depend on. The field is additive and the validator and tests cover structure. | affected: yes (medium)
- Concurrent overlapping edits: the uncommitted storage change touches five files that this feature also edits (`contracts/artifacts.md`, `README.md`, two `SKILL.md`, `tests/test_contracts.py`). Risk of overwriting another's edits or of an unrelated failure being attributed to this change. Safety.md requires preserving them. | affected: yes, supported by O13, O14
- Baseline instability: a failing run was seen and not reproduced, so a later failure may or may not belong to this change. | affected: yes, supported by O14
- Behavioral conflict: bounded retries versus "stop at the gate" in the execute skill. Addressed by definition v8 R6, to be implemented. | affected: yes, supported by O3
- Safety: recommending a cheaper model implies delegation, which safety.md makes optional and authorization-dependent. R7 (advisory, never switches or authorizes) covers it if the contract and adapters say so. | affected: yes, mitigated by R7, supported by O4
- Test integrity: retry and escalation must not weaken a test. The contract must tie escalation to the Test changes rule (v8 R6). | affected: yes, supported by O4
- Accuracy of claims: Codex family names are unverified; v8 R10 labels them "user-supplied, not checked". | affected: yes, mitigated by v8
- Verification-check reliability: the unbounded grep gave false positives; v8 AC1 uses `-w`. | affected: no longer, mitigated by v8, supported by O9
- Security, authentication, access control, data integrity, availability: no code path, data store, secret, or network call is touched; the change is Markdown plus a structural validator and tests. | affected: no

## Unknowns

- Cause of the 3 transient test failures in O14 | would be settled by: rerunning the suite on a stable worktree and, if it recurs, capturing the failing test names | limitation: until then, a failure during execution cannot be classed as new or baseline without comparing against this note.
- Who is making the storage change (O13) and whether it will be committed before or after this feature | would be settled by: the user | limitation: determines where the feature directory should live, how execution preserves overlapping edits, and the baseline revision.
- Whether one failure on frontier is a recorded `blocked` state or a stop-and-ask | would be settled by: a decision in the strategy | limitation: affects State precedence and the execution template's Blockers section.
- Behavior in a real harness (OpenCode, Claude Code, Codex): not observable here | would be settled by: a user running the kit | limitation: AC3 and AC4 stay specifications in `tests/scenarios.md`, not proof of behavior.

## Risk and complexity

- Definition said: risk medium, complexity moderate
- Observed: risk medium, complexity moderate, because the change is additive and Markdown-only (O1, O2, O5), but it edits authoritative contracts used by every skill and adapter and a fixed validator/test fixture (O6, O7), and now overlaps an uncommitted change to five of the same files (O13). The overlap raises the care needed but not the risk class: it is recoverable and covered by preserve-unrelated-edits rules, with a green 181-test run (O8).
- Change from definition: none.

## Required checks

- `python3 scripts/validate_kit.py` (expect exit 0, no output) | covers: R11, AC3 links, AC11 | availability: runnable
- `python3 -m unittest discover -s tests` (expect OK) | covers: R11, AC11 | availability: runnable; baseline is 181 tests OK (O8), with the instability in O14
- New tests asserting `Model tier` in the artifacts contract and in all five templates, the tier-line phrase in all six `SKILL.md` and `status-template.md`, the advisory statements in every adapter, and the new contract in the validator's required list | covers: R8, R9, AC7, AC8, AC9, R11 | availability: runnable once written
- `grep -i -w -E "opus|sonnet|haiku|astra|sol|luna|gpt" contracts/model-selection.md`, expect no match | covers: R1, AC1 | availability: runnable
- A test that no `skills/sdlc-route` directory exists | covers: R3, AC3 | availability: runnable once written
- Scenarios in `tests/scenarios.md` for a frontier, a standard, and a low-cost case; high-risk and unknown-risk overrides; a non-atomic task refused low-cost; define/assess signals | covers: R2-R5, AC3-AC5 | availability: unavailable as a run (no harness executes them), so unverified; contract text review is the only check
- A negative test that escalation text does not allow weakening a test or skipping a gate, and that a retry is not a pass | covers: test-integrity risk, R6, AC6 | availability: runnable once written
- `git diff` of the five overlapping files before and after each edit, to show only this feature's lines were added | covers: concurrent-edit risk | availability: runnable
- Read of the execution template for attempt and escalation fields | covers: R6, AC6 | availability: runnable

## Routing

- Routing status: final (risk medium, complexity moderate; no unknown risk remains)
- Skips still valid: none; invalidated: none
- Strategy: required
- Review: standard
- Definition revision needed: yes, to confirm with the user (this assessment does not edit it):
  1. Baseline statement: 181 tests, not 179, and the worktree is not "only `specs/`" (O8, O13).
  2. Location: replace `specs/model-selection/` with `.sdlc/model-selection/` in the Request, Discovered context, and Source revision lines (O13).
  3. Overlap: add a statement that the uncommitted storage change is unrelated and must be preserved (O13).
- Next phase: stop and ask the user the two questions below, then `/sdlc-strategize`.
