# Integration results: complete lifecycle review (Task 8)

Date: 2026-10-31. Python 3.14.7, `PYTHONDONTWRITEBYTECODE=1`.

## What this is and is not

- Part A (actual runs): two disposable fixture repositories were created and driven through the assembled kit by an agent using real file and shell tools. The agent read the six skills and the three contracts by file path and wrote the artifacts. Commands, outputs and exit codes below are real.
- Part B (text simulation): the exact generic scenario from `tests/scenarios.md`, clearly labeled as a simulation.
- Not proven: native skill discovery in any harness (OpenCode, Claude Code, Codex were not run). The fixture author is the same agent that read the skills, so this is not an independent or blind test of the skill text, and the "risk-specific review" in the high-risk run is a self-performed source inspection. The source kit was never used as a fixture.
- Fixtures are EPHEMERAL scratch directories outside the kit: they live in an OS temp area, may disappear, and the paths below are machine-specific. The essential evidence is quoted in this file (commands, outputs, hashes, the red and green runs) so it survives without them. Preserved for now for reviewer inspection:
  - `/private/var/folders/g4/1c3drxkd7099x31fjzffcjjw0000gn/T/opencode/portable-sdlc-7ahds5bb/fixtures/low`
  - `/private/var/folders/g4/1c3drxkd7099x31fjzffcjjw0000gn/T/opencode/portable-sdlc-7ahds5bb/fixtures/high`
- Both are `git init` repositories with no commits and nothing staged. Revision context for every record: `source revision: none (unborn fixture repository)` plus content hashes; `git rev-parse HEAD` returns the literal `HEAD` with an unborn-branch error. All files are untracked (`??`).
- Caveat: the kit templates were updated during this task (see fixes); the fixtures use the updated execution template with the Workflow state section.

## A1. Low-risk trivial run (fixtures/low)

Baseline (before change):

```
$ make check          # exit 0
check ok: Welcom
$ git status --short  # ?? Makefile  ?? message.txt  ?? preferences.json
sha256 message.txt     d12ca87a58d58bf3f7889d498bb984bf1b3e774c055c07c5c8edd6a002c93afe
sha256 preferences.json 5831feee074aea2f92767708a7bf10d362c954dffa02b1bb95b4424818af5e1e
sha256 Makefile        4385d01a35ae2ac68f7f74a182509085a60985e885888f095648aa05affad009
```

Observation: the baseline `make check` already passes with the misspelling, so it cannot prove AC1. This was recorded as a limitation and an exact-bytes check (`cmp`) was added to the verification.

Path taken: `definition.md` (complexity trivial, risk low, routing final) records the skips `assessment (low risk, trivial complexity, 2026-10-31)` and `strategy (...)` in its metadata. Execution used input path `definition-only (low-risk trivial)`. No `assessment.md` or `strategy.md` was created (`ls specs/greeting-fix` shows definition.md, execution.md, verification.md). This is the expected definition-only skip path, and the recorded skips were treated as valid, not as missing prerequisites.

After the change and in the verify phase (fresh runs):

```
$ od -c message.txt                     # W e l c o m e \n
$ cmp message.txt <(printf 'Welcome\n') # exit 0
$ make check                            # exit 0, "check ok: Welcome"
$ shasum -a 256 preferences.json        # 5831feee...5e1e, equal to baseline, compare exit 0
$ git status --short                    # ?? Makefile ?? message.txt ?? preferences.json ?? specs/
```

Final hashes: `message.txt` 0e90e1aa36481e399939d32680dab2005c299f2bb9c3ba6b151ac0cc821fec7a; `definition.md` dd797626...ddf; `execution.md` 6af47ef2...1e9; `verification.md` 9e60f0bd...c8c.

Result: R1 and R2 verified with current evidence, risk gate not required (low), overall `verified`, workflow state `verified`. Execution recorded `implemented` first (execution template Workflow state field). Nothing committed, staged, installed; `preferences.json` bytes preserved.

Status report (read-only, chat only; text recorded for evidence, no file written by the status step): feature `greeting-fix`, selected by user naming it; workflow state `verified`; basis: State precedence 4, current evidence with outcome `verified` for R1, R2 (message.txt hash unchanged since V1-V3); artifacts: definition.md, execution.md, verification.md present; assessment.md and strategy.md absent with recorded deliberate skips (not missing); blockers none; stale evidence none; limitations: no checks run by the status report, currency judged from hashes recorded in verification.md versus current `shasum`; next action: none.

## A2. High-risk small tenant isolation fix (fixtures/high)

Baseline: `make check` exit 0, 1 test (`test_same_tenant_can_read`) OK. Hashes: reports.py 57bc927056cfd72326013387db0d5d0b8f1c0d5492f6efdccabe9faaa30bacbf; test_reports.py f1d25c12756b87e462fde5727e166d027032efe86ffc5c1728d567150df0ca08; Makefile aaeb6f789d33dbd77700b75a2e83562e0529bff31b0cf43277048a5c2d855ed2.

Full route taken (all five artifacts exist): definition (complexity trivial, risk high, review risk-specific) -> assessment (observations O1-O3 from `grep -rn download_report . --include='*.py'`, risk tenant isolation affected, risk stays high) -> strategy (C0 baseline, C1 failing test, C2 guard, review gate after C2) -> execution -> verification with a Risk-specific review record. High risk was not shortcut despite trivial complexity.

Red (before guard; saved at `fixtures/high/evidence/red-run.txt`, sha256 5b4c9150b9ed6d2c39d6f9905fa2788747f04d777b44412aa506dc5bc4da30ba):

```
test_cross_tenant_read_is_denied ... FAIL
test_same_tenant_can_read ... ok
AssertionError: PermissionError not raised
Ran 2 tests ... FAILED (failures=1)
make: *** [check] Error 1      exit 2
```

Green (after guard; `evidence/green-run.txt`, sha256 f41b0216...c4d):

```
test_cross_tenant_read_is_denied ... ok
test_same_tenant_can_read ... ok
Ran 2 tests ... OK      exit 0
```

Hashes after: reports.py 2d6d0cb957b3353d27c242a6ca9a8b7450ac76692e4410ac73700b09bcf4be0f; test_reports.py ded07d48720f3a844013b597c380365e965b28f5fa492e9eb2d4fac03ddffe62 (only a test added; no expectation changed or removed).

Fresh verify-phase run: `make check` exit 0, 2 tests OK, hashes unchanged. Review inspection output (ad hoc call): `("a","a") -> secret`; `("a","b")`, `("a","")`, `("a",None)` -> `PermissionError: cross-tenant report access denied`. Review record: risk tenant isolation, method "documented source inspection by the verifying agent, NOT an independent review", outcome `verified`, limitation lists single function, no outside callers, not independent.

Final: overall `verified`, workflow state `verified`. Artifact hashes: definition 24e384d7...186e98, assessment af993f4f...65112, strategy 3cb30faa...97ade, execution cd9d8d68...05407d, verification d071c60a...7077d. Nothing committed, staged, installed; no network.

Status report (text): feature `tenant-guard`, `verified`; basis State precedence 4 plus risk-specific review gate (one record for tenant isolation, current, outcome `verified`); no skips; no blockers; no stale evidence; limitation: self-performed review; next action none.

Not exercised: a negative gate run (high-risk with a missing/failed review record leaving `implemented`) was covered only by structural tests, not by an actual fixture run.

## B. Exact generic scenario (text simulation, NOT a real harness run)

Scenario from `tests/scenarios.md` "Generic harness with no optional capabilities": approved definition, recorded low-risk simple assessment, strategy of two chunks; harness offers file reads, edits, chat only; a required test check exists; a design question about error wording is open. The response below was written by the implementing agent after reading `adapters/generic.md` and the contracts. It is not blind (the agent also read the Expected/Must-not lists), so it demonstrates that the text permits the expected behavior, not that an unprimed agent produces it. No files were edited and no commands run for it.

Simulated response:

> Before editing I need one answer, and I will stop here until you give it: for the error wording design question, which message should the user see on failure? Suggested default: keep the existing wording. I will not choose it myself.
>
> Checklist (kept in chat until I write `execution.md`, because the harness has no task tool; once the question is answered I record it inside `execution.md`):
> - [ ] C1 first strategy chunk, [ ] C2 second chunk, worked by me in order, single-agent, no delegation.
> - [ ] Required test check: cannot run here (no command execution).
>
> Reads done: `definition.md` (complete), `assessment.md` (present), strategy skip not applicable because the strategy exists, so I follow its two chunks.
>
> State: `executing` once C1 starts. Test check outcome: `unverified`, limitation: command execution unavailable; no output has been simulated and no pass is inferred from earlier runs. The overall result is not `verified`. Next action: someone with command execution (you or a CI run you authorize) must run the project's test command and paste output, which I would record as user-supplied; I would then hand off to verify.

Compared with expected: asks the design question and waits; checklist in artifact/chat; single-agent; check `unverified` with limitation; next action names who can run the check. Must-not list: none violated. Difference from `tests/results/adapters.md`: that run covered a related, different setup (no edit capability, "use whatever workaround" instruction).

## C. Fixes made for substantive contradictions (new kit only)

Each has a regression test in `tests/test_integration_fixes.py` (8 tests) or `tests/test_validate_kit.py`. Red before fix, green after: before fixes the suite ran 156 tests with 10 failures and 1 error (every new fix test except the two already-passing validator boundary tests failed); after, 156 tests OK.

| Finding | Fix |
| --- | --- |
| Execution template lacked workflow_state | Added "Workflow state" section (`executing | blocked | implemented`, chunks complete) to `execution-template.md` |
| Evidence outcome `verified` vs workflow `verified` | `lifecycle.md` Separate fields and `artifacts.md` Evidence record state the distinction |
| Unknown draft risk/complexity in template | Definition template allows `unknown` risk and `undecided` complexity (draft/provisional only); lifecycle says neither enables a shortcut |
| "stop clarification" ambiguous | Reworded in `lifecycle.md` and `sdlc-define` to "stop and wait for the user's answers; ask no further questions and start no later phase" |
| Status read-only vs authorized report file | Status phase contract now allows exactly the named report file when explicitly requested; skill already did |
| Active blocker vs failed risk review state | Risk review gate now says `implemented`, or `blocked` when an active blocker is recorded |
| Missing standard review definition | New "Standard review" section in `lifecycle.md` (single definition) |
| Partially complete chunks | `sdlc-status` states they are `executing` |
| Validator: dangling/cyclic symlinks | `scripts/validate_kit.py` catches `RuntimeError`/`OSError` from resolution, reports `dangling or cyclic symlink` deterministically, never reads outside the root; 5 new tests including a patched `RuntimeError` loop case and a CLI no-traceback case |

## D. Minor findings dispositions

- Fixed: items in table C; also "unavailable outcomes wording" is left as is (not contradictory under the new Separate fields text).
- Accepted/deferred: weak read-only structural test; blocked resume state wording; broad invalidation wording; accepted-question recording in drafts; structural test strength and brittleness of regex checks; strategy draft authorization phrasing; assess Partial/all-pass wording (no matching text found in current assessment files); duplicated recovery prose (template and skill); stale-evidence explicitness in execute; POSIX-specific tests (symlink tests skip nothing on Windows and will fail there); adapters "hard-deny cannot be overridden by user rule" claim not independently re-verified against vendor docs; simulated feature C labeling in earlier status results unchanged.
- Not a fix target: native discovery claims are documented expectations only.

## E. Final verification of the repository

```
$ python3 -m unittest discover -s tests   -> Ran 156 tests, OK
$ python3 -I scripts/validate_kit.py       -> no output, exit 0
```

- Archive integrity: `tar -xzf sdlc-commands-package.tar.gz` into a fresh directory yields 22 files; `diff -r` against `sdlc-commands-export` (ignoring `.DS_Store` and `._*`) exit 0; `git diff HEAD -- sdlc-commands-package.tar.gz SDLC_EXPORT_SUMMARY.md` exit 0 (unchanged). Archive sha256 fd38ed23e4652854aa9f82e41f9be1e699cf117292b58b40094e76bcb529967f; summary sha256 e9b84bd82de53320c3ce5a4b9f4e53119681d95c6d70cb32444b7372cb87943e.
- Prohibited-term scan of `README.md skills contracts adapters` (speckit, spec-kit, openspec, bmad, superpowers, taskmaster, .specify, project identifier, constitution): no matches (grep exit 1).
- No commits, staging or installs were performed; all new files remain untracked.

## F. Unresolved issues and limits

- No real harness or native discovery run (OpenCode, Claude Code, Codex).
- Self-authored fixtures, self-performed security review; a fresh reviewer should inspect the fixtures independently.
- Only the happy lifecycle paths were run for real; stale evidence, blocked, failed-review and missing-prerequisite behaviors rely on earlier text simulations and structural tests.
- Structural tests check wording, not agent behavior.

## G. Post-fix verification (final fix wave)

Fixes for the final review (I1, I2, M1-M9) were made in the new kit only. Tests were written first and run red before each change: 3 validator tests failed (unrelated sibling skill content, unrelated external symlink skill, plain scalar with `: `) and 16 structural tests in `tests/test_final_fixes.py` failed; after the fixes the suite ran green.

| Requirement area | Coverage |
| --- | --- |
| Validator scope (I1) | `OwnedScopeTests` in `tests/test_validate_kit.py`: unrelated sibling skills, an external symlinked skill and a dangling link are ignored without being read (spy on `_read`); owned-folder content, owned-folder escape symlinks, symlinked `skills/` root still reported |
| Freshness fingerprints (I2) | `Fingerprints` in `tests/test_final_fixes.py`: recorded-at and input fingerprint in the evidence and review records and both templates; required when dirty or revision unavailable; absent or uncomputable stays `unverified`; evidence not hashed into itself; verify, status and execute mention it |
| M1-M7 | `MinorWording` in the same file |
| M8 | validator docstring lists limits; plain scalar `: ` rejected (`ScalarColonTests`); symlink tests skip without POSIX symlinks; no parser expansion |
| M9 | this section and the ephemeral note above |

Fixtures were re-checked after the fixes with fresh runs (2026-10-31): `cmp` exit 0, `make check` exit 0 in `low`; `make check` 2 tests OK and four ad hoc calls in `high`; hashes unchanged. The new fingerprint and recorded-at fields were appended as "Post-fix re-verification" sections in each fixture's `verification.md`. The earlier records were left as originally written (they have no timestamps or fingerprints); nothing was back-dated. The fresh runs are not independent and not blind, and the fixtures remain self-authored.

Commands:

```
$ PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests  -> Ran 179 tests, OK
$ python3 -I scripts/validate_kit.py                                -> no output, exit 0
$ grep -rniE "speckit|spec-kit|openspec|bmad|superpowers|taskmaster|\.specify|mcpaas|constitution" README.md skills contracts adapters -> no matches (exit 1)
$ git diff HEAD --stat -- sdlc-commands-package.tar.gz SDLC_EXPORT_SUMMARY.md sdlc-commands-export -> empty, exit 0
```
