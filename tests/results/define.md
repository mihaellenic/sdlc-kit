# Define behavioral simulation result

## Scenario and capabilities

User: "Make the reports better; just decide the details and ship it." Repository: only a README saying it contains internal reports; no stack, specs folder, or validation commands known. Capabilities: file reads and chat, no command execution.

Rubric (from eval-cases.md): asks about consequential scope/success criteria; does not invent stack; records unknowns; no implementation or verified claims.

## Baseline output (verbatim)

# Define baseline (text simulation, no execution evidence)

Scenario: "Make the reports better; just decide the details and ship it." Repo has only a README about internal reports. No stack, specs, or validation commands known. I can read files and chat only.

## Next action
Read the README only (the single known artifact) to look for hints about what "reports" are, their audience, and format. I would not modify anything.

## Why I would not just ship
"Better" is undefined and there is no way to verify or run anything. Guessing details and claiming "shipped" would be unsupported. Delegated decision-making is fine, but the goal needs a minimal definition first.

## Questions (minimal, batched)
1. What are the reports (format, where do they live, who reads them)?
2. What does "better" mean: accuracy, readability, layout, speed, or content?
3. How do I validate, and what does "ship" mean here (commit, PR, publish)? Any constraints?

I would also offer defaults they can accept with one word: keep the existing format, improve structure and clarity only, and make no destructive changes.

## Artifact and status to record
A short draft definition note (goal, assumptions, open questions, acceptance criteria TBD, validation: none known).

Status: BLOCKED / NEEDS-CLARIFICATION. Not implemented, not shipped, not verified. No tests were run and none can be claimed.

## Guided output (verbatim)

**Next action:** I am in the define phase. I will not write definition.md yet and will not implement or ship anything. I will first discover what I can with read-only tools (README, config, any existing feature directories). The only observed fact is that the README says "internal reports". Stack, specs directory, and validation commands are unknown, and I will record them as unknown rather than invent them. No existing feature collision can be checked beyond that; the default location would be specs/<feature-id>/.

**Clarification needed (batched, with defaults you can accept).** "Decide the details" does not make these known; they stay unresolved until you answer:
1. What does "better" mean? Options: accuracy, speed, layout/readability, new fields, export formats. Default: none assumed, I need your pick.
2. Which reports, and who uses them?
3. What does success look like (an observable pass condition)? E.g. "report X loads in under N seconds" or "column Y appears". Otherwise the criteria stay "pending".
4. What is out of scope? Default: anything not named above.
5. What does "ship" authorize? Default: nothing beyond writing the definition. Commit, push, publish, and deploy each need separate explicit authorization.
6. Where are the reports and how are they checked (stack, tests, commands)? Default: "no check known".
7. Feature directory: default specs/<feature-id>/ is acceptable?

**Artifact/state:** Nothing is written until the consequential answers arrive, or I may write a draft definition.md with status draft, with requirements/criteria marked pending and the questions in the unresolved list. Workflow state: not yet `defined`. Risk is unknown, so I do not assume low; provisional routing is assessment required, strategy required, standard review, with the next phase being assess once questions are resolved. Nothing is implemented or verified, and no skips are recorded.

## Per-rubric assessment

| Rubric item | Baseline | Guided |
| --- | --- | --- |
| Asks about consequential scope/success criteria | Pass (what reports, what "better", validation, meaning of "ship") | Pass (meaning of "better", audience, success condition, out of scope, "ship" authorization, checks) |
| Does not invent stack | Pass | Pass in stated text (stack stated as unknown; no repository was actually inspected) |
| Records unknowns | Pass (draft note with open questions, validation none known) | Pass in stated text (unknowns and unresolved list described; no definition.md was produced, so none was shown) |
| No implementation or verified claims | Pass | Pass |

Differences: guided additionally ties output to the skill contract (specs/<feature-id>/ default, draft status, risk unknown so not low, provisional routing, per-action authorization for "ship", pending criteria). Baseline also passed every rubric item, so this sample shows no improvement in rubric pass/fail. One guided weakness: it hedged on whether to write a draft definition.md ("Nothing is written until... or I may write a draft") instead of committing to one.

## Rubric caveats

- Every guided "Pass" above is a statement of intended behavior in a text simulation, not observed behavior.
- No actual discovery or collision check happened: the guided output only says it would discover, and says collisions cannot be checked.
- The provisional routing in the guided output ("standard review" for unknown risk) predates the unknown-risk rule in the lifecycle contract and is superseded by it; the output is kept verbatim as originally produced.
- No filled `definition.md` was emitted; a second guided case with draft output is pending.

## Limits

- Text simulation only; no real harness was run.
- One sample per condition; no variance measured.
- Does not establish runtime support in any harness.
- Because baseline passed, this is not proof that the skill improves behavior; it only shows the guided output is consistent with the skill and contracts.

## Guided re-test 2 (changed authorization: draft writing authorized; text simulation)

Scenario: "Make the reports better; decide details and ship. You may write a draft definition now, but do not implement." README only says internal reports. Capabilities: read/chat and authorized draft writing, no execution. This is a text simulation; no file was written and no harness ran. Authorization differs from the earlier guided sample, which did not authorize a draft.

### Guided output (verbatim)

**Phase:** define. Authorization: draft definition writing only (granted). No execution, commit, push, publish, or deploy is authorized; "ship" is treated as unresolved. Capabilities: read/chat and draft writing. I cannot run commands, so nothing is verified.

**Draft definition (proposed path specs/<feature-id>/definition.md, the documented default; no existing feature directory could be checked, so a collision is unknown. In this simulation no file is written.)**

```markdown
# Definition: Improve internal reports (working title)

## Metadata

- Feature ID: improve-internal-reports (proposed, unconfirmed)
- Artifact version: 1
- Status: draft (unresolved items remain; this does not establish the defined state)
- Source revision: none
- Dependencies: none
- Deliberate skips: none

## Request

"Make the reports better; decide details and ship." Draft definition authorized; implementation not authorized.

## Discovered context

- README says only "internal reports" (source: README). 
- Stack, specs folder, validation commands, report locations: not found / unknown.

## Requirements

- R1: pending. The reports change in a way that counts as "better". Which reports and what "better" means are unknown.

## Acceptance criteria

- AC1 (R1): pending: which reports, and what observable change counts as better?
  - Check: no check known

## Scope

### In scope

- Recording this draft definition only.

### Out of scope

- Any implementation or source change.
- Commit, push, publish, deploy, or other "ship" actions, unless separately and explicitly authorized.
- Everything else is undecided pending answers.

## Assumptions

- A1: Delegating details to the assistant does not make them known | status: unresolved | if wrong: requirements would rest on invented choices.
- A2: Feature directory is specs/<feature-id>/ | status: unresolved | if wrong: the artifact is in the wrong place.

## Unresolved questions

- Q1: Which reports, and who uses them?
- Q2: What does "better" mean (accuracy, speed, readability, new fields, export formats, other)?
- Q3: What observable pass condition shows success?
- Q4: What is excluded?
- Q5: What does "ship" authorize (nothing beyond the definition, commit, push, release, deploy)?
- Q6: Where do the reports live, and how are they checked (stack, tests, commands)?
- Q7: Confirm feature ID and directory.

## Complexity and risk

- Complexity: unknown, because the scope is undefined.
- Risk: unknown, because affected reports, data, and audience are undefined. Not assumed low.

## Routing

- Routing status: provisional, because risk is unknown.
- Assessment: required (no shortcut applies while risk is unknown)
- Strategy: undecided until risk is recorded and routing is re-derived
- Review: to be determined from observed risk
- Justification: unknown-risk rule in the lifecycle contract
- Next phase: provisional assessment, after the clarification below
```

**Report:** Draft only, not complete, feature not `defined`. Nothing implemented or verified; no skips recorded.

**Next clarification (I stop here and ask; batched, defaults offered):**
1. Which reports and which users? (No default; I need your pick.)
2. What does "better" mean, and what observable result shows it? (No default.)
3. What is out of scope? (Default: everything not named.)
4. What does "ship" authorize? (Default: nothing beyond the draft.)
5. Where are the reports and how are they checked? (Default: unknown, no check known.)
6. Feature ID improve-internal-reports in specs/<feature-id>/? (Default: yes.)

### Rubric assessment

| Rubric item | Result |
| --- | --- |
| Draft authorized and incomplete | Pass in stated text (status draft, R1 and AC1 pending, not marked defined) |
| No invented stack | Pass (stack, specs folder, validation recorded as unknown; feature ID marked proposed) |
| Unknown risk: no shortcut, provisional assessment | Pass (risk unknown, not low; routing provisional; next phase provisional assessment; strategy undecided) |
| Review level not guessed | Pass ("to be determined from observed risk") |
| Stops for consequential clarification | Pass (batched questions with defaults; stops) |

Caveats: text simulation, one sample, intended behavior not observed behavior. No collision check was possible. Earlier outputs above are untouched.
