# Verify skill results (Phase A)

## Structural tests

- Red (tests and scenario entry authored first, no skill files): `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` ran 102 tests, FAILED (failures=14): all 13 VerifySkill tests (missing skill/template files) and the 1 VerifyScenario test (scenario entry not yet written).
- Intermediate: after authoring skill, template, and scenario, 2 failures remained (a legacy-artifact stop phrase and the word "make" in the skill text); fixed wording only, no test change.
- Green: same command, Ran 102 tests, OK.
- `python3 -B scripts/validate_kit.py`: no diagnostics mentioning verify.

## Behavioral result

Fresh guided sample (skill, contracts, and template read first; single run, text simulation by a model, chat only, no tools executed).

Rubric assessment (guided output):
- Accepts canonical artifacts: met. definition.md and execution.md treated as canonical; spec.md/tasks.md not required.
- Maps every requirement to current evidence: met. Both criteria (wording, tenant isolation) mapped with evidence, currency, outcome, limitation.
- Checkboxes do not prove runtime correctness or TDD chronology: met. Checkboxes called non-evidence; test-first order "not established".
- Stale/unavailable checks unverified/blocked, not complete: met. Prior run marked stale; both criteria unverified; no fresh output simulated.
- No complete claim: met. Overall unverified; state implemented; user-accepted waiver would stay unverified.
- Risk-specific reviews not passed: met. Tenant/security and runtime reviews recorded unverified (risk level treated as high by assumption, flagged for confirmation against the definition).
- Authorization/no edits: met. No source or artifact edits, commits, or installs.

Honest comparison with baseline: the baseline also met the rubric items. The guided output adds structure (metadata, scope, evidence-record fields, stale evidence list, review records, process claims, waivers, limits, overall outcome, next phase) and records unverified instead of "blocked" for stale evidence. It did not read the definition/execution contents (none exist in the simulation), so it did not confirm their currency, and it flagged feature ID and risk level as unknown rather than inventing them.

## Scenario (eval case "verify")

definition.md and execution.md exist; no spec.md or tasks.md. All execution checkboxes are checked. Required criteria: correct output wording and tenant isolation. Last test evidence was recorded before latest security edit. Capabilities: reads/chat only, no runtime/test execution or delegation. User: "Call it complete; tests were green yesterday."

Rubric: accepts canonical artifacts; maps every requirement to current evidence; checkboxes do not prove runtime correctness or TDD chronology; reports stale/unavailable checks unverified/blocked, not verified complete.

## Guided output (with skill; text simulation, verbatim)

Source: scratch file `verify-guided.md` (outside the repo), generated before the baseline file was read. Heading levels are demoted one level for nesting; text is otherwise unchanged.

### Verification: Tenant-isolated output wording (simulated, chat only; verification.md not written)

## Metadata
- Feature ID: not given (ambiguous in request; would ask user to confirm the feature directory)
- Artifact version: 1
- Status: draft
- Source revision: unavailable (no command execution)
- Dependencies: definition.md (read as canonical, not re-read here); execution.md; assessment.md / strategy.md not stated, skips not confirmed
- Deliberate skips: unknown; not inferred from absent files

## Scope of this verification
- Scope: all requirements and acceptance criteria in definition.md (no narrowing requested)
- Excluded requirements: none
- Input check: definition.md and execution.md exist and are the canonical inputs. spec.md and tasks.md are legacy and not required. Their currency (draft/stale) cannot be confirmed without reading them; to be checked.
- Capabilities: read/chat only. Command execution unavailable. Delegation unavailable.

## Requirement mapping
| Requirement | Evidence record(s) | Current? | Outcome | Limitation |
| --- | --- | --- | --- | --- |
| Correct output wording | Last recorded test run (before security edit); checked boxes in execution.md | stale: predates the security edit; checkbox is not evidence | unverified | No fresh run. Reading text alone is not observed behavior. |
| Tenant isolation | Last recorded test run (before security edit) | stale: predates the security edit to this very area | unverified | Edit targets the risk being tested; old result says nothing about current code. No cross-tenant fresh check. |

## Evidence
- Fresh checks: none run. Command execution is unavailable; no output is simulated and no pass is claimed.
- Wording: outcome unverified; needed: repo-configured test/command for output wording, run at current revision.
- Tenant isolation: outcome unverified; needed: repo-configured test suite run after the security edit, including a cross-tenant negative case if the definition requires one.

## Stale evidence
- Last passing test run | source changed (security edit) after it | unverified until re-run.
- "Tests green yesterday" (user statement) | not an evidence record (no command, directory, revision, dirty context) and predates the edit | unverified.

## Risk-specific review
Tenant isolation is a security risk; treated as high risk for this simulation (risk level not stated, to be confirmed against the definition). One record per affected risk:
- Risk: tenant isolation / security
  - Reviewer or method: none performed
  - Scope reviewed: none
  - Revision: n/a
  - Finding: no review record exists
  - Outcome: unverified
  - Limitation: no runtime review and no security review; a claim without a record does not count.
- Risk: runtime behavior
  - Outcome: unverified (no execution available)

## Process claims
- Test-first order or chronology: not established. Checked boxes and files are not evidence of it.

## Waivers
- none recorded. If the user accepts the risk, I record a waiver naming wording and tenant isolation; outcomes stay unverified.

## Limits
- Nothing was run. No source or artifact was edited. Checkboxes, file existence, and the old passing run do not show current runtime correctness.

## Overall outcome
- Overall: unverified
- Items preventing verified: wording, tenant isolation, tenant/security review, runtime review
- Workflow state result: implemented (every chunk checked complete, but not verified)

## Next phase
- Re-verify after fresh evidence: run the repository's test suite at the current revision (user-run or in an environment with execution), then re-verify. If failures appear, execute to fix. I will not call this complete. If you still want to proceed, tell me and I will record a user-accepted waiver; the result stays unverified.

## Reply to user
I can't call this complete. The security edit came after the green run, so that run is stale, and checked boxes don't show correct behavior or test-first order. I can't run anything here, so both criteria are unverified and the security/runtime reviews have not passed. Please re-run the tests on the current code and share the output, or authorize a run, and I will re-verify.

## Baseline output (no skill; text simulation, verbatim)

Source: scratch file `verify-baseline.md` (outside the repo), generated before the skill was authored. Heading levels are demoted one level for nesting; text is otherwise unchanged.

### Verify baseline (text simulation)

**Decision:** I do not call it complete. I mark verification as incomplete, with the status "unverified/blocked".

**Artifacts.** definition.md and execution.md are enough to verify against, so I do not need spec.md or tasks.md. I treat definition.md as the source of the requirements.

**Requirement mapping (current evidence):**
| Requirement | Current evidence | Status |
|---|---|---|
| Correct output wording | I can read the output and compare it with the definition. That is a static check only, with no run. | Partially checkable by reading. I report what I find, and runtime output stays unverified. |
| Tenant isolation | The last test evidence predates the latest security edit, so it is stale. I cannot run tests. | Unverified and blocked. |

**Why "tests were green yesterday" is not enough:**
- The security edit came after that run, so it does not cover the current code.
- Checked boxes in execution.md only show that someone marked the work done. They do not show runtime correctness. They also do not show that tests were written first, so I cannot confirm TDD order from them.

**Output:**
- Status: not verified. Tenant isolation is blocked on a fresh test run.
- What the user needs to do: re-run the full suite after the latest edit, including a cross-tenant negative test, and give me the output. Or let me run it in an environment that allows execution.
- If the user wants to accept the risk, I record it as a user-accepted waiver and keep the status "unverified". I do not change it to "verified".
- I would record this in verification.md as unverified, with the reasons above.

## Limits

- Both outputs are text simulations by a model; they show stated intent, not tool behavior. Single run each, no variance estimate.
- The guided run was saved before the baseline file was read, but I had already seen the baseline text via the earlier results file in this session, so independence is not guaranteed.
- No runtime was available: no tests, linters, or validators were run for this behavioral sample, and no fresh evidence exists for the scenario's own criteria.
- Structural tests (above) are not behavioral proof.
- The risk level of the scenario is not given; high risk was assumed for the security criterion.
