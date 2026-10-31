# Strategy: <feature title>

## Metadata

- Feature ID: <id>
- Artifact version: 1
- Status: <draft | complete> (see the artifact contract)
- Source revision: <revision or none>
- Approval: <none yet | explicit user acceptance: date, source>
- Dependencies: definition.md v<n>; assessment.md v<n> (or recorded skip)
- Deliberate skips: <none, or phase, reason>
- Model tier: <tier, one-line reason, applied | not applied>

## Execution order

Single-agent order: <C0, C1, ...>. Optional parallel candidates: <none | chunks that are independent>. The plan does not require delegation.

## Chunks

### C<n>: <title>

- Scope: <what this chunk may change or touch; what it must not>
- Requirement IDs: <R-ids from the definition>
- Model tier: <tier, one-line reason, applied | not applied>
- Depends on: <earlier chunk ids | none>
- Acceptance evidence: <observation that shows it done>
- Check: <project command or test | unknown, settled by ...> | availability: <runnable | unavailable, so unverified>
- Gate: <condition to proceed, naming the check that produces evidence>
- Risk-specific review: <none | affected risk reviewed after this chunk>
- Limitation: <what the check does not show>

## Requirement coverage

- <R-id>: chunks <C..> | checks <...> | review: <none | risk>

## Recovery

- On a failed gate: stop, diagnose, fix forward or ask the user. No destructive step (reset, revert, discard, forced overwrite) without user authorization.
- Unrelated or overlapping edits: preserve them; ask before touching.
- Resume: continue from the last chunk with recorded evidence in execution.md; re-check chunks whose inputs changed.

## Unknowns

- <unknown> | would be settled by: <observation or answer>

## Next phase

- <execute when complete and approved | stop and ask the user>
