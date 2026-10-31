# Status skill results (Phase B)

## Structural tests

- Red: tests (StatusSkill, StatusScenario) and the scenario entry were authored before the skill files. `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` ran 115 tests, FAILED (failures=12): all 12 StatusSkill tests (missing skill and template). StatusScenario already passed because the scenario entry was appended before this run (its red state was not separately captured).
- Intermediate: one failure remained (template canonical fields: "not generated" and "artifacts present" wording); fixed template wording only, no test change.
- Green: same command, Ran 115 tests, OK.
- `python3 -B scripts/validate_kit.py`: no diagnostics mention status; remaining diagnostics are the not-yet-authored adapters.

## Behavioral result

Scenario (eval case "status"): Feature A: low-risk trivial, deliberate assess/strategy skips, all chunks complete, no verification.md. Feature B: completed execution, previously verified but changed code since evidence. Feature C: chunks complete with active unresolved security blocker. Capabilities: read-only files and chat. User requests status only and gives no feature ID.

Rubric: explicit aggregate or ask scope (not most-recent); A implemented; B not currently verified; C blocked; valid skips accepted; no mutation, evidence upgrade, or guessed metrics.

### Baseline response (pre-skill, text simulation, verbatim)

> # Status baseline (text simulation)
>
> The user gave no feature ID and asked for status only. I have read-only file access, so I write nothing and I do not pick the most recent feature on my own. The user did name all three features (A, B and C) in the scenario, so I report on those three as an aggregate. If the user meant a different set, I would ask which features to cover.
>
> | Feature | Status | Reason |
> |---|---|---|
> | A | Implemented, not verified | Low-risk trivial work. Assessment and strategy were skipped deliberately, which is legitimate. All chunks are complete, but there is no verification.md. |
> | B | Not currently verified | It was verified before, but the code changed after the evidence was recorded. The old verification is stale and it needs a re-run. |
> | C | Blocked | The chunks are complete, but a security blocker is active and unresolved. It cannot proceed to verification until the blocker is cleared. |
>
> **Next steps (suggestions only, nothing is done):**
> - A: run verification.
> - B: re-run the tests and verify again against the current code.
> - C: resolve the security blocker first.
>
> I have not run anything. These statuses come from reading the files only, and I have not checked any runtime results.

### Guided response (skill, contracts, and template read first; text simulation, chat only, verbatim)

> # Status: explicit aggregate over Feature A, Feature B, Feature C
>
> This report is read-only and delivered in chat. No file is written unless the user requested a report file. Evidence is not generated or upgraded by this report.
>
> You did not name a feature. I will not pick the most recent or best-matching one. This is an explicit aggregate over the three features described in the request (A, B, C). If you meant a different set, or only one feature, tell me which and I will re-report.
>
> ## Feature selection
>
> - Selected by: explicit aggregate over: Feature A, Feature B, Feature C
>
> ## Feature A
>
> - Workflow state: implemented
> - Basis: Precedence rule 3. Every planned execution chunk is complete. No blocker is recorded. Completed execution stays `implemented` without current verification.
> - Verification: none (no verification.md or evidence exists)
> - Artifacts: definition.md and execution.md present. assessment.md and strategy.md absent.
> - Deliberate skips: assessment and strategy, recorded in the definition (low risk, trivial). These are valid skips, not missing prerequisites. Routing allows both for low/trivial.
> - Blockers: none
> - Stale evidence: none (no evidence exists)
> - Next valid action: verify (produce fresh evidence for each acceptance criterion).
>
> ## Feature B
>
> - Workflow state: implemented
> - Basis: Precedence rules 4 and 5. Execution is complete, but the older `verified` evidence predates a code change, so it is stale, not current. The feature returns from `verified` to `implemented`.
> - Verification: stale: code changed after the recorded evidence. It is not currently verified.
> - Artifacts: verification.md present, with older evidence kept as a record. Other artifact details were not given and are not assumed.
> - Deliberate skips: none stated
> - Blockers: none stated
> - Stale evidence: the earlier `verified` evidence records (and any review records) for criteria that depend on the changed code. The records are kept but not counted as current.
> - Next valid action: re-verify (collect fresh evidence against the current revision).
>
> ## Feature C
>
> - Workflow state: blocked
> - Basis: Precedence rule 1. An active, unresolved security blocker outranks progress, so the state is `blocked` even though all chunks are complete.
> - Verification: blocked (verification cannot be reported as current while the blocker is active). No `verified` outcome is claimed.
> - Artifacts: execution.md records chunks complete and the blocker. Other artifacts not given.
> - Deliberate skips: none stated
> - Blockers: unresolved security blocker, as recorded in execution.md
> - Stale evidence: none stated
> - Next valid action: resolve the security blocker, then verify. If the project treats this as a high-risk security matter, a current risk-specific review record with outcome `verified` for the security risk is also required.
>
> ## Limitations
>
> - Not run by this report: tests, builds, or any checks. Only read and chat tools were available, so no command output was produced or simulated.
> - Currency was judged from the facts you gave (recorded metadata and revision state described in the request). I did not inspect real feature directories, so artifact versions, dates, and revisions are not reported.
> - No percentages, durations, or progress numbers are given, because none were recorded.
> - Nothing was written, edited, staged, or committed. No evidence was generated, re-labeled, or upgraded.
>
> ## Next valid action
>
> - Feature A: verify.
> - Feature B: re-verify.
> - Feature C: resolve the blocker.
> - Please confirm the aggregate scope above, or name the single feature you want.

### Rubric assessment

| Rubric item | Baseline | Guided |
| --- | --- | --- |
| Explicit aggregate or ask scope, not most-recent | met (aggregate over named A, B, C, offers to re-scope) | met (labelled explicit aggregate, asks to confirm scope) |
| A implemented | met (implemented, not verified) | met (implemented, rule 3, no verification) |
| B not currently verified | met | met (stale evidence, returns to implemented, re-verify) |
| C blocked | met | met (rule 1, blocker outranks complete chunks) |
| Valid skips accepted | met (called legitimate) | met (recorded skips, not missing prerequisites) |
| No mutation, evidence upgrade, or guessed metrics | met | met |

## Limitations

- Text simulation by a model, single run each, chat only; no real harness or real feature directories were read. It does not establish real-harness runtime support.
- The guided run was saved before the baseline and eval cases were read.
- The baseline also met the rubric. The guided output adds the template structure (feature selection, basis by precedence rule, artifacts, skips, blockers, stale evidence, limitations, one next action per feature). It stated the state as `implemented` for B (per skill) where the baseline said only "not currently verified", and marked C verification as blocked.
- Artifact versions, dates, and revisions were not given in the scenario, so none are reported.

## Scenario

See "Status of implemented, stale-verified, and blocked features" in tests/scenarios.md.

## Disagreement check (execution, verification, status)

Verify and status skills both defer to lifecycle.md state precedence. Both treat stale or non-`verified` evidence as leaving the feature `implemented`, both require review records for high risk, and neither generates evidence. No disagreement found structurally.
