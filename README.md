# Portable SDLC kit

A harness-neutral set of six lifecycle skills (define, assess, strategize, execute, verify, status) with shared contracts and thin adapters for specific agent harnesses.

## Layout

- `skills/sdlc-*/SKILL.md`: the six skills, each with its own `references/` templates.
- `contracts/`: the authoritative policy. [lifecycle](contracts/lifecycle.md), [artifacts](contracts/artifacts.md), [safety](contracts/safety.md).
- `adapters/`: capability mappings and manual setup. [generic](adapters/generic.md), [opencode](adapters/opencode.md), [claude-code](adapters/claude-code.md), [codex](adapters/codex.md).
- `scripts/validate_kit.py`: read-only structural validator.
- `scripts/update_installed.py`: refreshes an existing manual install for OpenCode, Claude Code, or Codex.

Adapters map harness capabilities (discovery, reading, editing, search, command execution, questions, task tracking, delegation, evidence) and define fallbacks. They never change lifecycle policy. Local governing instructions and the harness's actual permissions still apply.

The kit owns requirements, complexity/risk estimates, lifecycle routing, approvals, and evidence gates. The harness owns model choice, delegation, retry mechanics, tools, and task tracking under its permissions. Delegation is never required. Automatic feature tracking remains part of every mutating phase.

## Local workflow storage

Generated SDLC artefacts and local workflow files live in `.sdlc/` at the project root. Each feature uses `.sdlc/<feature-id>/` for its five canonical artefacts and supporting files (logs, baseline results, evidence, scratch files). Requested project-wide reports use `.sdlc/_reports/`; status otherwise stays in chat. An explicit user choice can override these paths. See the [artifact contract](contracts/artifacts.md) for migration and collision rules; existing `specs/` directories are not moved automatically.

## Feature status tracking

A feature may carry a `status.json` beside its artifacts. It is a supporting file, not a sixth canonical artifact, and no phase requires it. It is never proof of verification: canonical artifacts and current evidence win, and status never writes it, repairs it, or trusts it over them. Define, assess, strategize, execute, and verify record into it once the feature is selected. Tracking is prospective only: it never reconstructs history for earlier work. Missing values stay unknown with a reason, never zero, and model, token, and cost usage is recorded only when the harness actually exposes it.

Writes go through a standard-library Python helper bundled with the status skill ([guide](skills/sdlc-status/references/status-tracking.md)), copied with the rest of the bundle. It is single-writer: concurrent writers are unsupported, and there is no crash-durability guarantee. It needs `python3` and a permitted write; otherwise the phase reports "tracking unavailable" and carries on. The record is defined in the [artifact contract](contracts/artifacts.md#feature-status-tracking). Its behavior in each harness is untested.

## Install the complete bundle

Skills point outside their own folder, for example `../../contracts/lifecycle.md` from `skills/sdlc-define/SKILL.md`. Those references only resolve when `skills/`, `contracts/`, and `adapters/` keep their relative positions. Installing an isolated skill directory is unsupported unless every reference it uses is included and validated. Copying only `skills/sdlc-define` breaks every shared reference.

There is no installer: setup is manual and needs explicit user permission. Follow the "Manual setup" section of your adapter. Each one covers collision checks (never overwrite), reload, invocation, and a manual-load fallback that uses the actual absolute bundle root.

## Refresh an existing install

`scripts/update_installed.py` refreshes an existing manual install in place. With no arguments it updates every supported harness that is already installed on the machine; name `opencode`, `claude-code`, or `codex` to select one.

```text
python3 scripts/update_installed.py --dry-run  # show planned changes
python3 scripts/update_installed.py            # update installed harnesses
```

It never edits harness configuration. It copies only bundle files, refuses to overwrite files it did not install or that changed since the last run (unless `--force`), adopts an existing unmanifested kit layout, keeps a backup under `~/.local/state/sdlc-kit/backups/`, removes previously installed files that the bundle no longer contains, and validates each destination with `validate_kit.py`. Default locations are `$XDG_CONFIG_HOME/opencode/skills/sdlc-kit`, `~/.claude`, and `~/.agents`.

Symlinks and wrappers are not assumed to preserve the base path that relative references resolve against. If a reference does not resolve through a link, load the skills from the absolute bundle root instead.

## Validate

```text
python3 scripts/validate_kit.py [bundle-root]
```

Run it against the relocated bundle. Exit 0 with no output means the structure, frontmatter, and local references are valid; a diagnostic names the file and problem. It does not run any harness.

## Documentation checks and untested runtimes

Native mappings were read from current official documentation on 2026-10-31; the sources are listed in each adapter. No harness runtime was run: OpenCode, Claude Code, and Codex behavior is untested, and a mapping is a documented expectation, not confirmed support. `tests/scenarios.md` holds behavioral specifications that have not been run against a real harness.

## Missing capabilities

Chat replaces questions, artifact checklists replace task tracking, and single-agent work replaces delegation. Without command execution there is no fallback that yields evidence: affected checks stay `unverified` or `blocked` and are never reported as passed.
