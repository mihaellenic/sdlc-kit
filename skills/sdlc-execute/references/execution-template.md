# Execution: <feature title>

## Metadata

- Feature ID: <id>
- Artifact version: 1
- Status: <draft | complete> (see the artifact contract)
- Source revision: <revision or none>
- Dependencies: definition.md v<n>; assessment.md v<n> (or recorded skip); strategy.md v<n> (or recorded skip)
- Deliberate skips: <none, or phase, reason, as recorded in the definition>
- Input path: <all three | definition + assessment | definition-only (low-risk trivial)>
- Execution mode: <in-line | delegated>; recommended <in-line | delegated> because <one-line reason>; <user chose | user had already stated it | harness could not delegate>
- Model mapping: <tier to exact model ID, with the model authorization source and date, and any approved fallback | not applicable (in-line)>
- Model tier: <tier, one-line reason, applied | not applied>
- Tracking: <recorded | unavailable, with reason>; tracking is not evidence of any gate

## Workflow state

- Workflow state: <executing | blocked | implemented>
- Execution never records the `verified` state; only the verify phase can establish it.
- Chunks complete: <n of m>

## Workspace state

- Revision and dirty-worktree context: <revision; files with uncommitted changes>
- Unrelated changes (preserved): <files | none>
- Overlapping changes (preserved, reconciled): <files | none>

## Resume reconciliation

- Prior execution.md: <none | version>
- Complete marks not trusted until compared with current files and evidence: <chunks and finding>
- My changes vs user changes: <summary>
- Chunks re-opened: <none | chunk, reason>

## Validation baseline

- <check> | availability: <runnable | unavailable> | result before change: <pass | fail with cause | not run>
- Unavailable checks: <check, outcome unverified or blocked, limitation>
- Baseline failures: <test, recorded cause, current cause, changed? yes or no>

## Chunks

### C<n>: <title>

- Status: <not started | in progress | complete | blocked>
- Requirement IDs: <R-ids>
- Model tier: <tier, one-line reason, applied | not applied>
- Run by: <this session | delegate at tier, model it ran on or `not selectable`; a delegate's claim is not evidence>
- Requested model: <per attempt: approved mapped ID passed as the native model override | none (in-line)>
- Observed model: <per attempt: provider and exact ID from every completed assistant message of the delegate session | not observed>
- Delegate session: <per attempt: session ID | none>
- Selection evidence: <per attempt: match | mismatch | missing; if not match, `not applied` with the reason and the approved fallback; kept apart from the chunk gate>
- Attempts: <per gate and tier: attempt number, failed or passed, current evidence reference>
- Escalations: <none | from tier to tier after n failed attempts; a retry does not pass a gate and escalation never weakens a test or gate>
- Changes: <files touched within scope>
- Check and result: <see Evidence>
- Test changes: <none | test, justification from approved requirement>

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

## Failures and diagnostic context

- <failure> | command, output, suspected cause | relation to baseline: <new | same cause | changed cause>

## Blockers

- <none | blocker, what it prevents, what would resolve it>

## Authorization

- Actions requested but not authorized (commit, reset, install, ...): <none | action, awaiting user>

## Follow-ups

- <extra work discovered, out of scope | none>

## Next phase

- <verify | stop and ask the user>. Execution does not mark the feature verified.
