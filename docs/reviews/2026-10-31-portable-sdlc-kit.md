# Portable SDLC kit — execution and review outcome

## Outcome

Implemented six project-neutral skills, three shared contracts, four adapters, setup guidance, a read-only package validator, and structural and scenario evidence. Work is on `feature/portable-sdlc-kit` in the original checkout. Nothing is staged, committed, installed, or published.

## Final verification

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`: 179 tests, OK.
- `python3 -B scripts/validate_kit.py`: exit 0, no diagnostics.
- All 22 extracted content files match their archive payloads.
- The original archive and export summary are unchanged against HEAD.
- Task implementations and reviews used Claude MCP's `opencode-worker`; the final whole-change review and scoped re-review used its Opus model.
- Two disposable fixture projects exercised actual file changes and commands: a low-risk definition-only wording fix, and a high-risk tenant-isolation fix with a failing security test before implementation and passing checks afterward.
- A separate reviewer inspected fixture fingerprints and command evidence and re-ran both fixture checks.

Structural tests check the package and written contracts, not universal agent compliance. Earlier behavioral results are explicitly labeled text simulations. No native discovery or installation was tested in OpenCode, Claude Code, or Codex. See [integration evidence](../../tests/results/integration.md) for commands, outcomes, and limits. Scratch fixture paths in that evidence are ephemeral, not portable test dependencies.

## Review status

No Critical findings remain. Final review's two Important issues were fixed: validation now ignores unrelated installed skills, and evidence includes timestamps and scoped content fingerprints for uncommitted work.

The scoped re-review found one residual Important usability issue, plus smaller follow-ups. These are not claimed fixed; publication readiness is not asserted.

### Residual Important: approval capture

`contracts/artifacts.md` requires recorded approval, and execute checks it. The define and strategize instructions have approval fields but do not explicitly ask for and record approval as a phase step. Execution therefore stops safely when approval is absent. Adding approval later can revise an input artifact and trigger planning/evidence re-evaluation.

Disposition: deferred for user review after the final fix/re-review round. The workflow must not infer approval, bypass the gate, or claim seamless autonomous execution. A follow-up should define approval capture and whether an approval-only metadata update invalidates downstream content, with focused tests.

### Residual Minor follow-ups

- Align command-provenance wording across evidence templates and skills with the recorded-approval contract.
- The claim that symlink tests skip without POSIX support is broader than the implemented skips: older symlink tests still need guards.
- Scratch fixture fingerprints do not include requirement artifacts under `specs/`; they do not fully demonstrate the expanded dependency-scope contract.
- Clarify that read-only fingerprint recomputation is allowed by status's prohibition on running validation checks.

## Decisions and their costs

1. Use this checkout on a new branch, not a worktree, as requested. Cost: no filesystem isolation from concurrent work.
2. Do not commit; use per-task file snapshots and review diffs. Cost: the branch alone is not a durable save point for untracked work.
3. Keep neutral scratch artifacts outside the distributed kit. Cost: raw coordination traces and fixture directories are ephemeral.
4. Dispatch behavioral samples from the controller, not nested workers. Cost: additional agent calls; text simulations are still limited evidence.
5. Preserve complete-bundle relative paths and document manual setup. Cost: copying a single isolated skill is unsupported.
6. Require assessment and strategy for medium risk. Cost: conservative planning overhead; only low risk has shortcuts.
7. Target current OpenCode V2 documentation. Cost: legacy versions are not promised compatible.
8. Add actual disposable-fixture runs to supplement simulations. Cost: more execution time; native discovery remains untested.
9. Add timestamps and scoped input fingerprints to evidence and review records. Cost: additional metadata and content comparison; unavailable freshness evidence remains unverified.
10. Scope validation to the six owned skill directories. Cost: unrelated installed skills are intentionally not audited.
11. Preserve scratch evidence instead of deleting it because no commits hold the execution trace. Cost: temporary disk usage until explicitly cleaned up.

## Intentionally unchanged

The source export, archive, and summary were preserved. No user harness configuration, global skill directory, permissions, or application project was changed. No branch was merged or pushed.
