# Portable SDLC kit

A harness-neutral set of six lifecycle skills (define, assess, strategize, execute, verify, status) with shared contracts and thin adapters for specific agent harnesses.

## Layout

- `skills/sdlc-*/SKILL.md`: the six skills, each with its own `references/` templates.
- `contracts/`: the authoritative policy. [lifecycle](contracts/lifecycle.md), [artifacts](contracts/artifacts.md), [safety](contracts/safety.md), [model-selection](contracts/model-selection.md).
- `adapters/`: capability mappings and manual setup. [generic](adapters/generic.md), [opencode](adapters/opencode.md), [claude-code](adapters/claude-code.md), [codex](adapters/codex.md).
- `scripts/validate_kit.py`: read-only structural validator.

Adapters map harness capabilities (discovery, reading, editing, search, command execution, questions, task tracking, delegation, evidence) and define fallbacks. They never change lifecycle policy. Local governing instructions and the harness's actual permissions still apply.

## Local workflow storage

Generated SDLC artefacts and local workflow files live in `.sdlc/` at the project root. Each feature uses `.sdlc/<feature-id>/` for its five canonical artefacts and supporting files (logs, baseline results, evidence, scratch files). Requested project-wide reports use `.sdlc/_reports/`; status otherwise stays in chat. An explicit user choice can override these paths. See the [artifact contract](contracts/artifacts.md) for migration and collision rules; existing `specs/` directories are not moved automatically.

## Install the complete bundle

Skills point outside their own folder, for example `../../contracts/lifecycle.md` from `skills/sdlc-define/SKILL.md`. Those references only resolve when `skills/`, `contracts/`, and `adapters/` keep their relative positions. Installing an isolated skill directory is unsupported unless every reference it uses is included and validated. Copying only `skills/sdlc-define` breaks every shared reference.

There is no installer: this kit does not copy, link, or edit configuration for you. Setup is manual and needs explicit user permission. Follow the "Manual setup" section of your adapter. Each one covers collision checks (never overwrite), reload, invocation, and a manual-load fallback that uses the actual absolute bundle root.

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
