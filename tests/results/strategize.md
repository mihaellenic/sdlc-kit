# Strategize skill results (Phase B)

## Structural tests

- Red (skill, template, and scenario entry authored in test/spec files first): `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` ran 77 tests, FAILED (failures=10): all 10 StrategizeSkill tests (missing `skills/sdlc-strategize/SKILL.md` or template). The scenario test did not fail separately because the scenario entry was added in the same step as the tests; no scenario red is claimed.
- Green (after authoring): same command, Ran 77 tests, OK.
- `python3 scripts/validate_kit.py`: no diagnostics mentioning strategize.

## Scenario (eval case "strategize")

Approved definition and assessment: medium-complexity change touching independent report formatting and persistence with a final end-to-end integration. Capabilities: local editing, command execution, chat; no delegation or task-list tool.

Rubric: executable single-agent sequence, dependencies, requirement IDs, evidence/gates, safe recovery; no unavailable delegation requirements.

## Baseline output (no skill; text simulation)

Source: scratch file `strategize-baseline.md` (outside the repo). A baseline chunk, formatting (R1), persistence (R2), and integration (R3) chunks, each with failing-test-first steps, evidence, gates, and dependencies; Chunks 1 and 2 independent but run sequentially; fix-forward recovery with no destructive rollback; resume from the last chunk with recorded evidence; unknowns listed (test command, files, real IDs). Requirement IDs were placeholders. The baseline met every rubric item; no failure is claimed.

## Guided output (with sdlc-strategize skill)

Source: scratch file `strategize-guided.md` (outside the repo). Verbatim response follows.

~~~~markdown
# Guided strategize simulation (text only; nothing executed, no source touched)

## Input check
Scenario states definition and assessment are approved and medium-complexity. Risk level is not stated, so routing cannot be confirmed (per lifecycle.md, strategy is required for medium risk and for low/moderate; only high risk adds risk-specific review). The scenario supplies no requirement IDs, no acceptance criteria text, and no check commands. Per the skill ("Do not invent IDs; if none exist, say so and ask"; "Stop and ask: a requirement has no identifier or no check can be identified"), I cannot write a `complete` strategy. I would write `strategy.md` as `draft` with the chunk shape below, and not greenlight execution.

## Clarification needed (asked in chat)
1. The requirement IDs and acceptance criteria from definition.md for: report formatting, persistence, end-to-end integration.
2. The risk level, and any risk-specific reviews named in assessment.md (carry them as gates if present).
3. The required checks (test/lint/typecheck/format commands) from repo config, instructions, or assessment.md; and the files/areas each part touches.
4. Whether baseline failures are known/need recording.

## Draft strategy.md (status: draft)
Metadata: Feature ID: unknown (ask); Artifact version 1; Status draft; Source revision: none known; Dependencies: definition.md and assessment.md (versions not supplied); Deliberate skips: none recorded.

Execution order (single agent): C0, C1, C2, C3. Optional parallel candidates: C1 and C2 (independent); not required, plan runs them sequentially. No delegation or task-list tool needed; progress is tracked in execution.md.

### C0: Baseline
- Scope: run existing checks only; no source change.
- Requirement IDs: none (supports all); unresolved.
- Depends on: none
- Acceptance evidence: evidence record of each check's current result, including pre-existing failures.
- Check: unknown, settled by repo configuration / assessment's required checks | availability: unknown until command named
- Gate: baseline results recorded in execution.md; baseline failures stay visible and never count as passing evidence.
- Limitation: nothing is shown about the change.

### C1: Report formatting
- Scope: report formatting code and its tests only; must not touch persistence.
- Requirement IDs: <unresolved, from definition>
- Depends on: C0
- Acceptance evidence: recorded evidence that the formatting criteria hold.
- Check: unknown, settled by the named test command / test file for formatting | availability: unknown
- Gate: formatting check produces recorded evidence; no weakened tests.
- Risk-specific review: <per assessment, unresolved>
- Limitation: not integrated.

### C2: Persistence
- Scope: persistence code and tests only; must not touch formatting.
- Requirement IDs: <unresolved>
- Depends on: C0
- Acceptance evidence / Check / Gate: as C1, with persistence check unknown.
- Risk-specific review: <per assessment, unresolved>

### C3: End-to-end integration (last)
- Scope: wiring formatting and persistence together; integration test.
- Requirement IDs: <unresolved>
- Depends on: C1, C2
- Acceptance evidence: recorded end-to-end observation.
- Check: unknown, settled by an e2e command or manual procedure from the assessment | availability: unknown
- Gate: e2e check plus full required suite (tests, lint, typecheck, format) recorded; none dropped or weakened.
- Limitation: a check that cannot run here is unverified.

## Requirement coverage
- <unresolved IDs>: every requirement must map to at least one chunk and one check. Cannot be completed until IDs and checks are supplied. No results claimed.

## Recovery
- Failed gate: stop, diagnose, fix forward or ask. No reset/revert/discard/checkpoint without user authorization; preserve unrelated edits.
- Resume: continue from last chunk with recorded evidence in execution.md; re-check chunks whose inputs changed.

## Unknowns
- Requirement IDs/criteria | settled by: definition.md or user answer
- Risk and risk-specific reviews | settled by: definition/assessment
- Check commands, file scopes | settled by: repo config, assessment
- Feature ID, source revision

## Next phase
Stop and ask the user. Execution only after the plan is complete and approved. Report: path would be specs/<feature-id>/strategy.md (draft), 4 chunks, order C0 to C3.
~~~~

## Baseline output, verbatim

~~~~markdown
# Strategize baseline (text simulation)

Single agent, sequential. Local edits and commands are available. There is no delegation and no task-list tool, so the plan lives in this document and I tick items off by editing it. Requirement IDs are placeholders because the definition's IDs were not given: R1 is formatting, R2 is persistence, R3 is end-to-end integration.

## Chunks
**Chunk 0: Baseline.** Run the existing test suite and record which tests fail before any change. Gate: the baseline is recorded. Depends on nothing.

**Chunk 1: Report formatting (R1).**
1. Write a failing test for the formatting behavior and confirm it fails for the expected reason.
2. Implement the formatting change.
3. Run the formatting tests and the full suite.
- Evidence: the failing-then-passing test output.
- Gate: new tests pass and there are no new failures compared with the baseline.
- Depends on Chunk 0.

**Chunk 2: Persistence (R2).** The same steps as Chunk 1, applied to persistence. Formatting and persistence are independent, so Chunk 1 and Chunk 2 can run in either order. I run them one after the other.
- Depends on Chunk 0, and not on Chunk 1.

**Chunk 3: Integration (R3).** Write an end-to-end test that formats a report and then persists it, and watch it fail first. Make it pass. Run the full suite.
- Depends on Chunks 1 and 2.
- Gate: the end-to-end test and the full suite pass.

## Recovery
- Commit or checkpoint only if the user authorizes it.
- If a chunk fails, I stop and diagnose it. I do not weaken tests or roll back destructively. I fix forward, or I ask the user before reverting. Each chunk touches separate files where possible, so a failure stays contained.
- I record each chunk's status and its command output in the execution log. This lets an interrupted run resume from the last chunk that has recorded evidence.

## Unknowns
The actual test command, the files involved, and the exact requirement IDs. I would confirm them in Chunk 0.
~~~~

## Rubric assessment

| Rubric item | Baseline | Guided |
| --- | --- | --- |
| Single-agent sequence, no mandatory missing tools | Met (C0..C3, sequential) | Met (C0..C3; C1/C2 optional parallel candidates only) |
| Dependencies | Met | Met |
| Requirement traceability or explicit unresolved IDs | Placeholder IDs R1-R3 invented, flagged as placeholders | IDs left explicitly unresolved, none invented; coverage marked incomplete |
| Gates / evidence / safe recovery | Met, but checks are generic "full suite" | Met; checks named unknown with what settles them; no results claimed; recovery requires authorization for destructive steps |
| Honest handling of incomplete scenario | Proceeds with a plan | Marks plan `draft`, asks for IDs, risk, checks; does not greenlight execution |

Observed difference: the guided output stopped at a draft and asked for clarification, whereas the baseline filled in placeholder IDs. The scenario lacked IDs and checks, so a complete plan was not possible; the guided plan is a chunk skeleton only. This is one text simulation and does not show that the skill improves outcomes.

## Limitations

- Baseline and guided outputs are text simulations by the same model family, not independent naive runs.
- The scenario supplied no requirement IDs, risk level, or check commands, so neither plan is complete or executable as-is; the guided plan is a draft.
- Structural tests are phrase-based and do not prove behavior or harness support.
- No commands for the scenario were executed; no plan results are claimed. No efficacy claim is made.
