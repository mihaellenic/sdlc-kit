---
description: Verify if current spec definition is fulfilled in packages by checking task completion, code implementation, and test coverage
---

**AGENT SELECTION**: For comprehensive verification analysis, use `/AGENT_SELECTION_GUIDE` command to determine the optimal agent. Use specialized agents when:
- Deep code analysis required for specific packages
- Complex implementation verification needed
- Cross-package integration validation required

**Primary agents**: Direct verification for simple checks, **package specialists** for deep code analysis, **mcpaas-system-architect** for cross-package coordination

The user input to you can be provided directly by the agent or as a command argument - you **MUST** consider it before proceeding with the prompt (if not empty).

User input:

$ARGUMENTS

## MCPaaS Platform Context

MCPaaS is a **monorepo** with 5 packages running on Cloudflare Workers:

- **packages/dashboard** - Multi-tenant web UI (Hono + HTMX + Handlebars + Tailwind CSS)
- **packages/docs-mcp-server** - Universal documentation MCP server (JSON-RPC 2.0 + AutoRAG)
- **packages/react-docs-mcp-server** - React v19 specialized MCP server
- **packages/web-crawler** - Serverless web crawler (Firecrawl + Cloudflare Queue + R2)
- **packages/shared** - Common utilities, types, and configurations

**Command Scope**:
- **Use ROOT commands** (.claude/commands/sdlc-*) for **multi-package** verification and cross-package coordination
- **Use PACKAGE-LOCAL commands** (packages/*/.claude/commands/sdlc-*) for **single-package** verification (if package-local versions exist)

**INTELLIGENT SPEC VERIFICATION**

## Core Philosophy

This command provides comprehensive spec verification that:
- **Validates task completion** by parsing tasks.md and checking task status
- **Verifies code implementation** by checking file existence and content
- **Confirms test coverage** by running tests and analyzing results
- **Uses hybrid agent approach** - direct checks for simple validation, agents for complex analysis
- **Provides tiered output** - brief summary by default, detailed report on request
- **Offers actionable recommendations** for incomplete or failing items

## Execution Flow

### 1. **SCOPE DETERMINATION CHECKPOINT**
Determine which spec(s) to verify from user input:

**Verification Modes:**

**AUTO-DETECT MODE** (no arguments):
- Extract spec from current git branch name (e.g., `045-local-queue-dev-setup` → `specs/045-local-queue-dev-setup/`)
- If branch is `main` or doesn't match pattern: scan for most recently modified spec
- Validate spec directory exists

**SPECIFIC SPEC MODE** (spec name/number argument):
- Accept spec by number: `/sdlc-verify 035` → `specs/035-dashboard-e2e-testing/`
- Accept spec by full name: `/sdlc-verify 035-dashboard-e2e-testing`
- Validate spec directory exists

**ALL SPECS MODE** (argument: "all"):
- Scan entire `specs/` directory
- Generate summary report for each spec
- Provide aggregate statistics

**DETAILED OUTPUT MODE** (argument: "detailed" or ends with "detailed"):
- Can combine with specific spec: `/sdlc-verify 035 detailed`
- Enables comprehensive reporting with full checklists

→ If spec not found: ERROR "Spec '[name]' not found in specs/ directory"
→ If no specs found: INFO "No spec directories detected in specs/"
→ If invalid argument: ERROR "Invalid argument. Usage: /sdlc-verify [spec-name|spec-number|all] [detailed]"
✓ CHECKPOINT PASSED: Verification scope determined

### 2. **SPEC LOADING CHECKPOINT**
Load all relevant spec files for verification:

**Required Files:**
- `spec.md` - Feature specification with requirements and acceptance criteria
- `tasks.md` - Task breakdown (if exists)

**Optional Files (load if available):**
- `definition.md` - Feature definition from /sdlc-define
- `assessment.md` - Complexity assessment from /sdlc-assess
- `strategy.md` - Implementation strategy from /sdlc-strategize
- `execution.md` - Execution tracking from /sdlc-execute
- `plan.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md` - Design artifacts

**File Loading Strategy:**
```bash
1. Check if spec.md exists (required)
   → If missing: ERROR "spec.md not found - invalid spec directory"
2. Load tasks.md if exists
   → If missing: WARN "No tasks.md found - cannot verify task completion"
3. Load other workflow files if available
   → Used for context and completion status
```

→ If spec.md missing: ERROR "Cannot verify - spec.md not found"
→ If no verifiable artifacts: WARN "Spec has minimal structure - limited verification possible"
✓ CHECKPOINT PASSED: Spec files loaded

### 3. **TASK COMPLETION VERIFICATION CHECKPOINT**
Analyze task completion status from tasks.md:

**Task Parsing Logic:**
```markdown
Parse tasks.md for task items:
- Format: `- [ ]` (pending) or `- [x]` (completed)
- Task IDs: T001, T002, etc.
- Phases: Setup, Tests, Implementation, Integration, Verification, Cleanup
```

**Task Status Analysis:**
- **Total tasks**: Count all task items in tasks.md
- **Completed tasks**: Count tasks marked with `[x]`
- **Pending tasks**: Count tasks marked with `[ ]`
- **Completion percentage**: (completed / total) * 100

**Phase-Level Analysis:**
```markdown
Track completion by phase:
- Setup: X/Y tasks completed
- Tests: X/Y tasks completed
- Implementation: X/Y tasks completed
- Integration: X/Y tasks completed
- Verification: X/Y tasks completed
- Cleanup: X/Y tasks completed
```

**TDD Compliance Check:**
- Verify tests (Phase 3.2) completed before implementation (Phase 3.3)
- Flag if implementation tasks completed without test tasks

**Output for Brief Mode:**
```
✅ Tasks: 28/30 completed (93%)
⚠️  TDD: Implementation before tests detected (non-compliant)
```

**Output for Detailed Mode:**
```
## Task Completion Status
Total: 30 tasks across 6 phases

✅ Phase 3.1 Setup: 2/2 completed (100%)
  ✅ T001: Create Handlebars helper
  ✅ T002: Create test fixtures

⚠️ Phase 3.2 Tests: 12/14 completed (86%)
  ✅ T003-T013: Completed
  ❌ T014: Contract test for servers/:id route (pending)
  ❌ T015: Contract test for servers/:id/edit route (pending)

✅ Phase 3.3 Implementation: 4/4 completed (100%)
  ✅ T017-T020: All implementation tasks complete

⚠️ TDD VIOLATION: Implementation (T017-T020) completed before all tests (T014-T015)
```

→ If no tasks.md: SKIP task verification, note in report
→ If TDD violation detected: FLAG as warning with constitutional compliance note
✓ CHECKPOINT PASSED: Task completion verified

### 4. **CODE IMPLEMENTATION VERIFICATION CHECKPOINT**
Verify that code mentioned in tasks actually exists:

**File Existence Checks:**
```bash
Extract file paths from task descriptions:
- Parse tasks.md for file paths (e.g., "in packages/dashboard/src/routes/...")
- Check if each mentioned file exists
- Flag missing files as implementation gaps
```

**Implementation Status:**
- **Files created**: Count files that exist
- **Files missing**: Count files referenced but not found
- **Files modified**: Check git diff for recent changes (optional)

**Simple Verification (Direct Checks):**
For straightforward checks, verify directly:
- File existence: `fs.existsSync(filePath)`
- Basic content checks: File size > 0, contains expected keywords

**Complex Verification (Use Agents):**
For deep analysis, use package specialist agents:
- **dashboard-frontend-engineer**: Verify dashboard UI components and routes
- **docs-mcp-engineer**: Verify MCP server implementations
- **web-crawler-engineer**: Verify crawler logic and queue handlers
- **mcpaas-system-architect**: Verify cross-package integrations

**Agent Invocation Criteria:**
Use agents when:
- Spec requirements involve complex business logic
- Need to verify API contracts or integration points
- Code quality or architectural patterns need validation
- Cross-package dependencies need checking

**Agent Invocation Pattern:**
```markdown
**AGENT REQUEST**: [package-specialist-agent]
**VERIFICATION TASK**: Verify [specific requirement] in [file/component]
**EXPECTED OUTCOME**: [what should exist or work]
**RETURN**: Implementation status (COMPLETE/PARTIAL/MISSING) + details
```

**Output for Brief Mode:**
```
✅ Code: All files implemented
```
OR
```
⚠️ Code: 2 missing implementations
```

**Output for Detailed Mode:**
```
## Code Implementation Status

✅ Implemented Files (28/30):
  ✅ packages/dashboard/src/utils/handlebars-helpers.ts
  ✅ packages/dashboard/tests/fixtures/navigation-fixtures.ts
  ✅ packages/dashboard/stories/components/Navigation.stories.ts
  ... (list all)

❌ Missing Files (2/30):
  ❌ packages/dashboard/tests/e2e/helpers/database.ts
     └─ Referenced in: T002, T025
     └─ Required for: Test database cleanup
  ❌ packages/dashboard/playwright-production.config.ts
     └─ Referenced in: T007
     └─ Required for: Production E2E testing

🤖 Agent Verification Results:
  ✅ dashboard-frontend-engineer: Navigation component matches spec
  ⚠️ dashboard-frontend-engineer: Active state logic partially implemented (missing fallback)
```

→ If file checks fail: Note missing files with task references
→ If agent verification needed but agent unavailable: SKIP complex checks, note limitation
✓ CHECKPOINT PASSED: Code implementation verified

### 5. **TEST COVERAGE VERIFICATION CHECKPOINT**
Run tests and verify coverage:

**Test Execution Strategy:**
```bash
# Determine which tests to run based on spec scope
1. Identify affected packages from spec.md
2. Run package-specific test suites:
   - pnpm run test (unit tests)
   - pnpm run test:integration (if exists)
   - pnpm run test:e2e (if exists, for E2E specs)
3. Collect test results and analyze
```

**Test Analysis:**
- **Total tests**: Count all tests run
- **Passing tests**: Count successful tests
- **Failing tests**: Count failed tests with error messages
- **Test coverage**: Extract coverage metrics if available

**Test Categories:**
- **Unit tests**: packages/*/tests/unit/
- **Integration tests**: packages/*/tests/integration/
- **Contract tests**: packages/*/tests/contract/
- **E2E tests**: packages/*/tests/e2e/

**Performance Checks:**
- Compare test execution time against performance budgets
- Flag slow tests (> 30s individual, > 10m suite)

**Output for Brief Mode:**
```
✅ Tests: All passing (156 tests)
```
OR
```
❌ Tests: 3 failing (153/156 passed)
```

**Output for Detailed Mode:**
```
## Test Coverage Status

✅ Unit Tests: 142/142 passing (100%)
  ✅ packages/dashboard/tests/unit/ - 98 tests
  ✅ packages/shared/tests/unit/ - 44 tests

✅ Integration Tests: 23/23 passing (100%)
  ✅ packages/dashboard/tests/integration/ - 23 tests

⚠️ Contract Tests: 4/6 passing (67%)
  ✅ GET /dashboard/analytics → 404 (passing)
  ✅ GET /dashboard/billing → 404 (passing)
  ❌ GET /dashboard/servers → Expected 404, got 200 (failing)
  ❌ GET /dashboard/servers/create → Expected 404, got 200 (failing)
  ✅ GET /dashboard/servers/:id → 404 (passing)
  ✅ GET /dashboard/servers/:id/edit → 404 (passing)

❌ E2E Tests: 12/14 passing (86%)
  ✅ Auth signup flow (passing)
  ✅ Auth login flow (passing)
  ❌ Auth Google OAuth flow (timeout after 30s)
  ❌ Password reset flow (email not received)
  ✅ Dashboard overview (passing)
  ✅ Server creation (passing)
  ... (list all)

⏱️ Performance:
  ✅ Suite completion: 8m 23s (< 10m budget)
  ⚠️ Slow test: E2E OAuth flow (45s > 30s budget)

📊 Coverage Metrics (if available):
  Line coverage: 87.3%
  Branch coverage: 82.1%
  Function coverage: 91.4%
```

→ If tests fail: Capture failure details for detailed report
→ If test infrastructure broken: ERROR "Cannot verify tests - test runner failed"
→ If no tests found: WARN "No tests found for spec scope"
✓ CHECKPOINT PASSED: Test coverage verified

### 6. **ACCEPTANCE CRITERIA VERIFICATION CHECKPOINT**
Validate acceptance criteria from spec.md:

**Acceptance Criteria Parsing:**
```markdown
Extract acceptance criteria from spec.md:
- Look for "Acceptance Criteria", "Acceptance Scenarios", "Success Criteria" sections
- Parse checkboxes: - [ ] or - [x]
- Map criteria to verification results
```

**Criteria Status:**
- **Met**: Criteria explicitly checked off or verified through tests
- **Unmet**: Criteria not checked or tests failing
- **Partially met**: Some evidence of completion but not fully verified

**Output for Detailed Mode:**
```
## Acceptance Criteria Status

✅ 8/10 criteria met (80%)

✅ AC-001: User can view streamlined navigation with 4 items
   └─ Verified by: T003 (Storybook story), T008 (integration test)

✅ AC-002: Active navigation item is highlighted
   └─ Verified by: T010 (integration test), UI verification (T026)

❌ AC-003: Removed routes return 404 error pages
   └─ Partially met: 4/6 routes return 404 (T011-T016)
   └─ Failing: /dashboard/servers, /dashboard/servers/create still return 200

✅ AC-004: Navigation responsive on desktop and tablet
   └─ Verified by: T027 (responsive behavior test)

... (list all criteria)
```

✓ CHECKPOINT PASSED: Acceptance criteria verified

### 7. **CONSTITUTIONAL COMPLIANCE CHECKPOINT**
Verify adherence to constitutional principles:

**Principle Checks:**
1. **TDD**: Tests written before implementation
2. **Type Safety**: TypeScript strict mode, no type errors
3. **Performance**: Within budgets (search <500ms, cold start <200ms)
4. **Contract Testing**: All APIs have contract tests
5. **Edge-First**: Cloudflare Workers optimized
6. **Observability**: Structured logging present
7. **Monorepo**: Proper package separation

**Output for Detailed Mode:**
```
## Constitutional Compliance

✅ Test-Driven Development
   └─ Tests written before implementation (T003-T016 before T017-T020)

⚠️ Type Safety
   └─ 2 TypeScript errors in packages/dashboard/src/routes/config.ts

✅ Performance Budgets
   └─ All within limits: search 234ms, cold start 178ms

⚠️ Contract Testing
   └─ 2/6 contract tests failing (servers routes)

✅ Edge-First Architecture
   └─ No Node.js-specific APIs detected

✅ Observability
   └─ Structured logging present in all handlers

✅ Monorepo Architecture
   └─ Proper package separation maintained
```

✓ CHECKPOINT PASSED: Constitutional compliance verified

### 8. **REPORT GENERATION CHECKPOINT**
Generate verification report based on output mode:

**Brief Output Format** (default):
```markdown
✅ Spec Verification: [spec-name]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[OVERALL_STATUS] [spec-name] specification

✅ Tasks: X/Y completed (Z%)
[✅/⚠️/❌] Code: [status message]
[✅/⚠️/❌] Tests: [status message]
[✅/⚠️/❌] Acceptance: X/Y criteria met

[Overall Assessment]:
✅ COMPLETE: Spec fully implemented and verified
⚠️ MOSTLY COMPLETE: Minor issues remaining
❌ INCOMPLETE: Significant work remaining

💡 Run '/sdlc-verify [spec-name] detailed' for full report
```

**Detailed Output Format** (with "detailed" argument):
```markdown
📋 Detailed Verification Report: [spec-name]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## Executive Summary
**Status**: [COMPLETE/MOSTLY_COMPLETE/INCOMPLETE]
**Completion**: [X]% overall
**Blockers**: [count] critical issues
**Warnings**: [count] minor issues

## Task Completion Status
[Detailed task-by-task breakdown with phases]

## Code Implementation Status
[Detailed file-by-file breakdown with missing files]

## Test Coverage Status
[Detailed test results by category with failures]

## Acceptance Criteria Status
[Detailed criteria-by-criteria breakdown]

## Constitutional Compliance
[Detailed principle-by-principle breakdown]

## Issues Summary

### 🚨 Critical Issues (Blockers):
1. [Issue description]
   └─ Impact: [explanation]
   └─ Recommendation: [action to take]

### ⚠️ Warnings (Minor Issues):
1. [Issue description]
   └─ Impact: [explanation]
   └─ Recommendation: [action to take]

## Recommendations

### Immediate Actions:
1. [Action with priority]
2. [Action with priority]

### Follow-up Actions:
1. [Action for later]
2. [Action for later]

## Next Steps
[Specific commands or actions to complete verification]
```

**All Specs Mode Output:**
```markdown
📊 Verification Summary: All Specs
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

| Spec | Status | Tasks | Code | Tests | Acceptance |
|------|--------|-------|------|-------|------------|
| 034-navigation | ✅ COMPLETE | 30/30 | ✅ | ✅ | 10/10 |
| 035-dashboard-e2e | ⚠️ MOSTLY | 28/30 | ⚠️ | ❌ | 8/10 |
| 036-server-mgmt | ❌ INCOMPLETE | 12/25 | ❌ | ❌ | 2/8 |

**Overall Statistics**:
- Total specs: 3
- Complete: 1 (33%)
- Mostly complete: 1 (33%)
- Incomplete: 1 (33%)
- Total tasks: 85
- Completed tasks: 70 (82%)

💡 Run '/sdlc-verify [spec-name] detailed' for individual spec reports
```

✓ CHECKPOINT PASSED: Report generated

### 9. **ACTIONABLE OUTPUT CHECKPOINT**
Provide clear next steps and integration with other SDLC commands:

**Next Command Suggestions:**
- If incomplete tasks: "Continue with `/sdlc-execute` to complete remaining tasks"
- If tests failing: "Debug failures and re-run verification"
- If mostly complete: "Address minor issues, then run `/sdlc-verify detailed` to confirm"
- If complete: "Feature ready! Consider `/finalize` to document learnings and archive"

**Integration Points:**
- Link to `/sdlc-status` for workflow-level status
- Link to `/sdlc-execute` to continue implementation
- Link to `/finalize` when complete
- Link to package-specific SDLC commands for deeper analysis

✓ CHECKPOINT PASSED: Actionable output provided

## Advanced Features

### **Multi-Spec Coordination**
- When running "all" mode, identify dependencies between specs
- Flag specs that depend on incomplete specs
- Suggest optimal completion order

### **Trend Analysis**
- Track verification results over time
- Identify specs with recurring issues
- Flag patterns of constitutional non-compliance

### **Automated Remediation Suggestions**
- Generate specific fix commands for common issues
- Suggest which agents to use for complex fixes
- Provide code snippets for simple fixes

### **Integration with Git**
- Use git history to validate task completion
- Check for uncommitted changes affecting verification
- Suggest commit strategy for incomplete work

## Error Handling and Edge Cases

**Invalid Spec Directory:**
- Clear error message with list of available specs
- Suggest correct spec name if typo detected

**Malformed Files:**
- Graceful degradation if spec.md or tasks.md parsing fails
- Partial verification with available data
- Clear notes about what couldn't be verified

**Missing Test Infrastructure:**
- Skip test verification if test runner not available
- Note limitation in report
- Suggest setup steps

**Agent Failures:**
- Fallback to simpler checks if agent invocation fails
- Note in report that deep verification was skipped
- Continue with remaining verification

**Performance Considerations:**
- Cache test results if running multiple verifications
- Parallel verification when checking multiple specs
- Incremental verification for large codebases

## Output Format Examples

### Brief Mode - Complete Spec:
```
✅ Spec Verification: 034-navigation-streamlining
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ COMPLETE: 034-navigation-streamlining specification

✅ Tasks: 30/30 completed (100%)
✅ Code: All files implemented
✅ Tests: All passing (87 tests)
✅ Acceptance: 10/10 criteria met

🎉 Specification fully implemented and verified!
```

### Brief Mode - Incomplete Spec:
```
⚠️ Spec Verification: 035-dashboard-e2e-testing
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ MOSTLY COMPLETE: 035-dashboard-e2e-testing specification

⚠️ Tasks: 28/30 completed (93%)
⚠️ Code: 2 missing implementations
❌ Tests: 3 failing (153/156 passed)
⚠️ Acceptance: 8/10 criteria met

💡 Issues found. Run '/sdlc-verify 035-dashboard-e2e-testing detailed' for full report.
```

### Brief Mode - Failed Spec:
```
❌ Spec Verification: 036-server-management
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
❌ INCOMPLETE: 036-server-management specification

❌ Tasks: 12/25 completed (48%)
❌ Code: 8 missing implementations
❌ Tests: Not run (incomplete implementation)
❌ Acceptance: 2/8 criteria met

🚨 Significant work remaining. Continue with '/sdlc-execute' to complete tasks.
```

## Quality Gates

**Verification Quality Validation:**
- Report accuracy verified against actual file state
- Test results accurately reflect suite execution
- Task status matches actual completion
- Recommendations are actionable and specific
- Constitutional compliance accurately assessed

## Usage Examples

```bash
# Verify current spec (auto-detect from branch)
/sdlc-verify

# Verify specific spec by number
/sdlc-verify 035

# Verify specific spec by name
/sdlc-verify 035-dashboard-e2e-testing

# Verify with detailed output
/sdlc-verify 035 detailed

# Verify all specs
/sdlc-verify all

# Verify all specs with detailed output
/sdlc-verify all detailed
```

This command provides the essential "verification gate" for SDLC workflows, ensuring that specifications are actually implemented according to their definitions and constitutional principles before considering them complete.
