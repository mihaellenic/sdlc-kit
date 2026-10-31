# Verification: <feature title>

## Metadata

- Feature ID: <id>
- Artifact version: 1
- Status: <draft | complete> (see the artifact contract)
- Source revision: <revision or none>
- Dependencies: definition.md v<n>; execution.md v<n>; assessment.md / strategy.md v<n> (or recorded skip)
- Deliberate skips: <none, or phase, reason, as recorded in the definition>
- Model tier: <tier, one-line reason, applied | not applied>

## Scope of this verification

- Scope: <all requirements | chosen subset> | reason for the choice: <reason>
- Excluded requirements (reported unverified): <none | R-ids>
- Input check: <definition and execution present, current | what is missing or stale>
- Capabilities: <command execution available | unavailable>

## Requirement mapping

One row per requirement and acceptance criterion in scope.

| Requirement ID | Evidence record(s) | Current? | Outcome (verified / failed / blocked / unverified) | Limitation |
| --- | --- | --- | --- | --- |
| <R-id> | <evidence ref> | <current (fingerprint matches) | stale: reason | unverified: fingerprint absent or uncomputable> | <outcome> | <what this does not show> |

## Evidence

- Requirement ID: <R-id>
  - Command or observation: <from repository configuration or user-approved instructions>
  - Working directory: <path>
  - Revision: <revision>
  - Dirty-worktree context: <clean | files>
  - Recorded at: <timestamp>
  - Input fingerprint: <content hashes or diff digest of the inputs, plus dependency scope (required when dirty or revision unavailable; excludes this artifact)>
  - Result: <output summary or exit status>
  - Outcome: <verified | failed | blocked | unverified>
  - Limitation: <what this does not show>

## Stale evidence

- <evidence record | input changed after it | treated as unverified until re-run> or <none>

## Risk-specific review

Required for high risk; one record per affected risk. Write "not required (risk: <low | medium>)" otherwise.

- Risk: <risk named in the definition or assessment>
  - Reviewer or method: <who or what>
  - Scope reviewed: <files, behaviors, artifacts>
  - Revision: <revision, dirty-worktree context>
  - Recorded at: <timestamp>
  - Input fingerprint: <as in the evidence record>
  - Finding: <what the review found>
  - Outcome: <verified | failed | blocked | unverified>
  - Limitation: <what the review did not cover>

## Process claims

- Test-first order or chronology: <not established | recorded observation>. Checkboxes and files are not evidence of it.

## Waivers

- <none | item, user-accepted risk, outcome stays unverified>

## Limits

- <what was not run, unavailable checks, what the evidence does not show>

## Overall outcome

- Overall: <verified | failed | blocked | unverified>. verified only when every required item has current verified evidence and every required review is verified; otherwise the worst outcome.
- Items preventing verified: <none | R-ids and review risks>
- Workflow state result: <verified | implemented | blocked>. verified requires implemented first (every planned chunk complete).

## Next phase

- <execute to fix | re-verify after fresh evidence | stop and ask the user>
