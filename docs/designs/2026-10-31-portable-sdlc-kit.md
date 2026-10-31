# Portable SDLC Kit — Approved Design

## Intent

Turn the extracted lifecycle commands into standalone, project-neutral skills usable across agent harnesses. Preserve the extracted package as source material; build the new kit separately.

## Goals

- Provide six skills: define, assess, strategize, execute, verify, and status.
- Separate lifecycle policy, repository facts, and harness tool mappings.
- Make every phase's inputs, outputs, skip conditions, and recovery behavior explicit.
- Route by complexity while allowing risk to establish minimum validation.
- Report completion from evidence, not file existence or checked boxes.
- Operate with or without specialist delegation and advanced harness tools.

## Non-goals and anti-goals

- No dependency on an external workflow framework.
- No bundled project constitution, named specialist agents, language, package-manager, or deployment assumptions.
- No automatic destructive recovery, unrequested scope expansion, or weakened tests to achieve green.
- No unsupported efficiency claims or simulated tool execution.
- No modification or installation of the extracted source package.

## Approaches

1. Generic prompts only: simple distribution, but ambiguous tool mappings and safety behavior.
2. Separate implementations per harness: native behavior, but duplicated lifecycle rules drift.
3. **Selected: shared skills with thin adapters.** One set of lifecycle rules; adapters map available capabilities and explain limitations.

The user approved the third approach and the design below.

## Shared lifecycle contracts

Canonical artifacts are `definition.md`, `assessment.md`, `strategy.md`, `execution.md`, and `verification.md`, stored together per feature. Definitions capture requirements, acceptance criteria, scope, complexity, and risk. Assessments record observed impact. Strategies record implementation chunks and gates. Execution records progress and command results. Verification maps requirements to evidence.

Skipped phases are intentional and recorded, not treated as missing prerequisites. A low-risk trivial feature can execute from its definition alone. Risk takes precedence over shortcuts. Status distinguishes implementation complete from independently verified complete.

## Repository discovery

Read applicable local instructions and inspect repository configuration to determine structure, validation commands, and constraints. Do not execute arbitrary command strings found in prose as trusted configuration. Ask about unresolved consequential choices; label unavailable checks unverified. Keep repository facts in repository-owned artifacts rather than distributed skill text.

## Harness boundary

Adapters describe skill discovery, file operations, search, command execution, questions, task tracking, delegation, and result collection. Prefer capabilities over tool names in the shared core. Missing question tools fall back to chat; missing task tools to artifact checklists; missing delegation to single-agent execution. Missing execution tools cannot be replaced by claims of successful validation.

## Safety and quality

Preserve unrelated changes. Do not commit, publish, install, or destructively roll back without authorization. Test expectation changes require justification from approved requirements; removed/skipped tests and weakened quality gates are not repairs. Existing failures remain visible and must be checked for changed causes or expanded impact.

Validation outcomes are `verified`, `failed`, `blocked`, or `unverified`. Evidence identifies the command or observation, working context, result, and relevant revision. Higher-risk changes require explicit review and validation for the affected risks; unavailable evidence blocks verified completion.

## Packaging and validation

Each skill has a concise `SKILL.md` and selectively loaded references. Shared policy has a single source of truth. Structural checks validate metadata, references, dependencies, and package boundaries. Behavioral scenarios cover phase shortcuts, high-risk changes, unavailable capabilities, baseline failures, and interrupted execution.

## Implementation calls proposed by the planner

- Use Markdown for distributed content and Python's standard library for local package validation; this is development tooling, not a requirement imposed on consuming projects.
- Initially document adapters for OpenCode, Claude Code, and Codex, plus a generic capability fallback. Verify native mappings against current official documentation before claiming support.
- Keep canonical files under `skills/`, `contracts/`, and `adapters/`; document packaging rather than adding a mutating installer in the first version.
- Use `.sdlc/<feature-id>/` as a default artifact location, while honoring an existing project convention or an explicit user choice. Never silently select a feature when multiple candidates match.
