
# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

## Execution Flow (/plan command scope)
```
1. **INPUT VALIDATION CHECKPOINT**
   - Load feature spec from Input path
   → If not found: ERROR "No feature spec at {path}"
   → If spec is empty or malformed: ERROR "Invalid feature spec format"
   → If arguments are vague/unclear: ERROR "Run /clarify first for better requirements"
   ✓ CHECKPOINT PASSED: Valid feature spec loaded

2. **CONTEXT BUILDING CHECKPOINT**
   - Fill Technical Context (scan for NEEDS CLARIFICATION)
   → Detect Project Type from file system structure or context (web=frontend+backend, mobile=app+api)
   → Set Structure Decision based on project type
   → Validate all technical context fields are filled
   ✓ CHECKPOINT PASSED: Technical context complete with no NEEDS CLARIFICATION

3. **CONSTITUTION VALIDATION CHECKPOINT**
   - Fill the Constitution Check section based on the constitution document
   → Load .specify/memory/constitution.md successfully
   → Map each constitutional principle to current feature
   ✓ CHECKPOINT PASSED: Constitution check section complete

4. **CONSTITUTIONAL COMPLIANCE CHECKPOINT**
   - Evaluate Constitution Check section below
   → If violations exist: Document in Complexity Tracking
   → If no justification possible: ERROR "Simplify approach first"
   → Verify all 7 principles addressed
   → Update Progress Tracking: Initial Constitution Check
   ✓ CHECKPOINT PASSED: No blocking constitutional violations

5. **RESEARCH PHASE CHECKPOINT**
   - Execute Phase 0 → research.md
   → Generate research.md with all decisions documented
   → Verify no NEEDS CLARIFICATION remain in Technical Context
   → If unknowns remain: ERROR "Resolve unknowns in research phase"
   ✓ CHECKPOINT PASSED: research.md complete, all unknowns resolved

6. **DESIGN PHASE CHECKPOINT**
   - Execute Phase 1 → contracts, data-model.md, quickstart.md, agent-specific template file
   → Generate data-model.md with entities and relationships
   → Generate contracts/ with API specifications
   → Generate quickstart.md with test scenarios
   → Update agent-specific template (e.g., CLAUDE.md) if needed for this feature
   → Verify all Phase 1 artifacts exist and are complete
   ✓ CHECKPOINT PASSED: All design artifacts generated

7. **CONSTITUTIONAL RE-VALIDATION CHECKPOINT**
   - Re-evaluate Constitution Check section against final design
   → Check design decisions against each constitutional principle
   → If new violations: Refactor design, return to Phase 1
   → Document any design trade-offs or exceptions
   → Update Progress Tracking: Post-Design Constitution Check
   ✓ CHECKPOINT PASSED: Design aligns with constitutional principles

8. **TASK PLANNING CHECKPOINT**
   - Plan Phase 2 → Describe task generation approach (DO NOT create tasks.md)
   → Outline task categories: Setup, Tests, Core, Integration, Polish
   → Identify parallel vs sequential dependencies
   → Document task generation strategy
   ✓ CHECKPOINT PASSED: Task planning strategy documented

9. **COMPLETION VALIDATION**
   - Verify all required sections are complete
   - Validate all checkpoints passed successfully
   - Confirm ready for /tasks command
   ✓ FINAL CHECKPOINT: Plan complete and validated
   STOP - Ready for /tasks command
```

**CHECKPOINT FAILURE HANDLING**: If any checkpoint fails:
1. **STOP EXECUTION** immediately
2. **REPORT SPECIFIC FAILURE** with context
3. **SUGGEST REMEDIATION** action
4. **DO NOT CONTINUE** to next phase

**IMPORTANT**: The /plan command STOPS at step 7. Phases 2-4 are executed by other commands:
- Phase 2: /tasks command creates tasks.md
- Phase 3-4: Implementation execution (manual or via tools)

## Summary
[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context
**Language/Version**: [e.g., Python 3.11, Swift 5.9, Rust 1.75 or NEEDS CLARIFICATION]
**Primary Dependencies**: [e.g., FastAPI, UIKit, LLVM or NEEDS CLARIFICATION]
**Storage**: [if applicable, e.g., PostgreSQL, CoreData, files or N/A]
**Testing**: [e.g., pytest, XCTest, cargo test or NEEDS CLARIFICATION]
**Target Platform**: [e.g., Linux server, iOS 15+, WASM or NEEDS CLARIFICATION]
**Project Type**: [single/web/mobile - determines source structure]
**Performance Goals**: [domain-specific, e.g., 1000 req/s, 10k lines/sec, 60 fps or NEEDS CLARIFICATION]
**Constraints**: [domain-specific, e.g., <200ms p95, <100MB memory, offline-capable or NEEDS CLARIFICATION]
**Scale/Scope**: [domain-specific, e.g., 10k users, 1M LOC, 50 screens or NEEDS CLARIFICATION]

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Monorepo Architecture**
- [ ] Component uses @mcpaas/shared package for common utilities
- [ ] No business logic duplication across packages
- [ ] Clear separation: servers (MCP protocol), crawler (ingestion), shared (utilities/types)

**II. Test-Driven Development (NON-NEGOTIABLE)**
- [ ] Tests written and reviewed BEFORE implementation
- [ ] All tests fail initially (Red-Green-Refactor enforced)
- [ ] Contract tests, integration tests, unit tests all follow TDD

**III. Contract Testing for APIs**
- [ ] Every MCP tool has contract tests
- [ ] Every JSON-RPC method has schema validation tests
- [ ] Contract tests run before integration tests

**IV. Edge-First Architecture**
- [ ] No Node.js-specific APIs in production code
- [ ] Bundle size < 1MB compressed per Worker
- [ ] Cold start target < 200ms verified
- [ ] Uses Workers KV, R2, D1, or AutoRAG for persistence

**V. Type Safety and Protocol Compliance**
- [ ] TypeScript strict mode enabled
- [ ] No `any` types without justification documented
- [ ] MCP protocol types match @modelcontextprotocol/sdk definitions
- [ ] JSON-RPC 2.0 compliance validated with tests

**VI. Observability and Debugging**
- [ ] Structured logging with correlation IDs implemented
- [ ] All MCP tools log: request ID, timing, params, status, errors
- [ ] Text-based I/O for debuggability

**VII. Performance Budgets**
- [ ] Search operations < 500ms p95
- [ ] Tool execution < 1000ms p95
- [ ] Cold start < 200ms
- [ ] Memory < 128MB per request
- [ ] Performance tests created for critical paths

## Project Structure

### Documentation (this feature)
```
specs/[###-feature]/
├── plan.md              # This file (/plan command output)
├── research.md          # Phase 0 output (/plan command)
├── data-model.md        # Phase 1 output (/plan command)
├── quickstart.md        # Phase 1 output (/plan command)
├── contracts/           # Phase 1 output (/plan command)
├── tasks.md             # Phase 2 output (/tasks command - NOT created by /plan)
└── learnings.md         # Post-implementation learnings (/finalize command)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->
```
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Phase 0: Outline & Research
1. **Extract unknowns from Technical Context** above:
   - For each NEEDS CLARIFICATION → research task
   - For each dependency → best practices task
   - For each integration → patterns task

2. **Generate and dispatch research agents**:
   ```
   For each unknown in Technical Context:
     Task: "Research {unknown} for {feature context}"
   For each technology choice:
     Task: "Find best practices for {tech} in {domain}"
   ```

3. **Consolidate findings** in `research.md` using format:
   - Decision: [what was chosen]
   - Rationale: [why chosen]
   - Alternatives considered: [what else evaluated]

**Output**: research.md with all NEEDS CLARIFICATION resolved

## Phase 1: Design & Contracts
*Prerequisites: research.md complete*

1. **Extract entities from feature spec** → `data-model.md`:
   - Entity name, fields, relationships
   - Validation rules from requirements
   - State transitions if applicable

2. **Generate API contracts** from functional requirements:
   - For each user action → endpoint
   - Use standard REST/GraphQL patterns
   - Output OpenAPI/GraphQL schema to `/contracts/`

3. **Generate contract tests** from contracts:
   - One test file per endpoint
   - Assert request/response schemas
   - Tests must fail (no implementation yet)

4. **Extract test scenarios** from user stories:
   - Each story → integration test scenario
   - Quickstart test = story validation steps

5. **Update agent file incrementally** (O(1) operation):
   - Run `.specify/scripts/bash/update-agent-context.sh claude`
     **IMPORTANT**: Execute it exactly as specified above. Do not add or remove any arguments.
   - If exists: Add only NEW tech from current plan
   - Preserve manual additions between markers
   - Update recent changes (keep last 3)
   - Keep under 150 lines for token efficiency
   - Output to repository root

**Output**: data-model.md, /contracts/*, failing tests, quickstart.md, agent-specific file

## Phase 2: Task Planning Approach
*This section describes what the /tasks command will do - DO NOT execute during /plan*

**Task Generation Strategy**:
- Load `.specify/templates/tasks-template.md` as base
- Generate tasks from Phase 1 design docs (contracts, data model, quickstart)
- Each contract → contract test task [P]
- Each entity → model creation task [P]
- Each user story → integration test task
- Implementation tasks to make tests pass

**Ordering Strategy**:
- TDD order: Tests before implementation
- Dependency order: Models before services before UI
- Mark [P] for parallel execution (independent files)

**Estimated Output**: 25-30 numbered, ordered tasks in tasks.md

**IMPORTANT**: This phase is executed by the /tasks command, NOT by /plan

## Phase 3+: Future Implementation
*These phases are beyond the scope of the /plan command*

**Phase 3**: Task execution (/tasks command creates tasks.md)
**Phase 4**: Implementation (execute tasks.md following constitutional principles)
**Phase 5**: Validation (run tests, execute quickstart.md, performance validation)

## Complexity Tracking
*Fill ONLY if Constitution Check has violations that must be justified*

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |


## Progress Tracking
*This checklist is updated during execution flow*

**Phase Status**:
- [ ] Phase 0: Research complete (/plan command)
- [ ] Phase 1: Design complete (/plan command)
- [ ] Phase 2: Task planning complete (/plan command - describe approach only)
- [ ] Phase 3: Tasks generated (/tasks command)
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed

**Gate Status**:
- [ ] Initial Constitution Check: PASS
- [ ] Post-Design Constitution Check: PASS
- [ ] All NEEDS CLARIFICATION resolved
- [ ] Complexity deviations documented

---
*Based on Constitution v1.0.0 - See `.specify/memory/constitution.md`*
