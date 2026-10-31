---
description: Chunk-by-chunk implementation with specialized agents and pragmatic validation gates
---

## MCPaaS Platform Context

MCPaaS is a **monorepo** with 5 packages running on Cloudflare Workers:

- **packages/dashboard** - Multi-tenant web UI (Hono + HTMX + Handlebars + Tailwind CSS)
- **packages/docs-mcp-server** - Universal documentation MCP server (JSON-RPC 2.0 + AutoRAG)
- **packages/react-docs-mcp-server** - React v19 specialized MCP server
- **packages/web-crawler** - Serverless web crawler (Firecrawl + Cloudflare Queue + R2)
- **packages/shared** - Common utilities, types, and configurations

**Command Scope**:
- **Use ROOT commands** (.claude/commands/sdlc-*) for features affecting **multiple packages** or **cross-package integration**
- **Use PACKAGE-LOCAL commands** (packages/*/​.claude/commands/sdlc-*) for features **isolated to a single package**

**AGENT SELECTION**: For substantial implementation work, use `/AGENT_SELECTION_GUIDE` command to determine the optimal agent based on:
- Feature complexity and scope
- Package/technology domain expertise needed
- Cross-cutting architectural concerns
- Resource availability and workload

**Available Agents**:

**Strategic Agents**:
- **mcpaas-product-manager** - Business strategy, feature prioritization, market analysis
- **mcpaas-feature-analyst** - Requirements analysis, specification generation
- **mcpaas-system-architect** - Cross-package coordination, integration, architectural decisions

**Package Specialist Agents**:
- **dashboard-frontend-engineer** - packages/dashboard (Hono + HTMX + Handlebars + Tailwind CSS)
- **docs-mcp-engineer** - packages/docs-mcp-server (Universal MCP server, AutoRAG)
- **react-mcp-engineer** - packages/react-docs-mcp-server (React v19 specialized MCP)
- **web-crawler-engineer** - packages/web-crawler (Firecrawl + Queue + R2)
- **shared-library-engineer** - packages/shared (Common utilities, types, configurations)

**Agent Selection Trigger**: Use specialized agents when work involves:
- Multiple files or significant code changes
- Cross-package integration
- Complex business logic implementation
- Performance-critical optimizations
- New architectural patterns

The user input to you can be provided directly by the agent or as a command argument - you **MUST** consider it before proceeding with the prompt (if not empty).

User input:

$ARGUMENTS

**FOCUSED CHUNK-BY-CHUNK IMPLEMENTATION**

## Core Philosophy

This command provides **continuous, efficient implementation** that:
- **Executes all chunks in sequence** without stopping unless blocked
- **Uses specialized agents** selected via `/AGENT_SELECTION_GUIDE` for substantial work
- **Applies pragmatic testing** - comprehensive only where risk justifies it
- **Provides rollback capability** when critical issues arise
- **Delivers concise progress updates** with detailed execution logs
- **Proceeds autonomously** with recommended approaches, only pausing for critical blocking issues

## Execution Flow

### 1. **IMPLEMENTATION CONTEXT LOADING CHECKPOINT**

**Context Optimization: Lazy-Loading Strategy**

Load only essential files to minimize context consumption:

**REQUIRED FILES (always load):**
1. **strategy.md** (or assessment.md if DIRECT path) - Contains chunk breakdown and validation gates
2. **execution.md** (if exists) - Contains progress tracking and issues log

**DEFERRED FILES (load only when needed):**
3. **definition.md** - Reference only when:
   - Validation gates fail and need to re-verify requirements
   - Clarifying questions arise about feature scope or success criteria
   - Creating learnings.md summary at end
4. **assessment.md** - Reference only when:
   - Architecture questions arise during implementation
   - Need to understand codebase integration points
   - Escalating complex technical decisions

**Context Savings:**
- Traditional approach: Load all files (~13,000 tokens per chunk)
- Lazy-loading approach: Load strategy + execution (~7,500 tokens per chunk)
- **Savings: 42% reduction (5,500 tokens per chunk)**
- For 7-chunk feature: **38,500 tokens saved** across full implementation

**File Loading Sequence:**
```bash
# ALWAYS load these first
1. Load specs/[###-feature-name]/strategy.md
   OR specs/[###-feature-name]/assessment.md (if DIRECT)
2. Load specs/[###-feature-name]/execution.md (if exists)
3. Load constitutional principles (cached, low cost)

# DEFERRED - load only on-demand when referenced
4. definition.md - available if needed, don't load proactively
5. assessment.md - available if needed, don't load proactively
```

**DIRECT Implementation Path** (when skipping `/sdlc-strategize`):
```markdown
## Auto-Generated Chunks (DIRECT path)

### Chunk 1: Implementation
**Agent**: [from assessment]
**Scope**: [complete feature implementation]
**Validation**: [basic functional testing]

### Chunk 2: Validation & Polish
**Agent**: [from assessment]
**Scope**: [testing, cleanup, documentation]
**Validation**: [integration and final checks]
```

→ If no strategy or assessment found: ERROR "Run /sdlc-define and /sdlc-assess (or /sdlc-strategize) first"
→ If files cannot be loaded: ERROR "Cannot access feature specification files"
✓ CHECKPOINT PASSED: Essential context loaded with lazy-loading optimization

### 2. **EXECUTION INITIALIZATION CHECKPOINT**
- Create execution tracking file `specs/[###-feature-name]/execution.md`
- Initialize chunk status tracking
- Set up rollback points for each major chunk
- Verify all required agents are available
- **Run comprehensive test baseline** to establish clean starting state

#### **2A. COMPREHENSIVE TEST BASELINE SUB-CHECKPOINT**
Establish a complete test baseline before any implementation begins:

**Baseline Test Execution:**
```bash
# Run complete test suite to establish baseline
pnpm run test        # All unit tests
pnpm run test:integration  # All integration tests (if available)
pnpm run lint        # Code quality checks
pnpm run typecheck   # TypeScript validation
```

**Baseline Documentation:**
- Record all test results in execution.md
- Capture specific test failures with error messages
- Document which tests were already failing before implementation
- Save test output to `specs/[###-feature-name]/baseline-test-results.json`

**Baseline Test Results Format:**
```json
{
  "timestamp": "2025-10-21T06:13:28Z",
  "baseline_commit": "[git commit hash]",
  "test_results": {
    "unit_tests": {
      "total": 124,
      "passed": 120,
      "failed": 4,
      "failed_tests": [
        "packages/dashboard/test/auth.test.ts: Authentication should handle expired tokens",
        "packages/web-crawler/test/parser.test.ts: Parser should handle malformed HTML"
      ]
    },
    "integration_tests": {
      "total": 23,
      "passed": 22,
      "failed": 1,
      "failed_tests": [
        "packages/dashboard/tests/integration/auth.integration.test.ts: OAuth flow integration"
      ]
    },
    "lint_status": "PASSED",
    "typecheck_status": "PASSED"
  }
}
```

```markdown
# Execution Tracking: [FEATURE NAME]

## Execution Status
**Started**: [timestamp]
**Current Chunk**: [chunk ID]
**Overall Progress**: 0/[total chunks] chunks complete

## Test Baseline Established
**Baseline Commit**: [commit hash]
**Baseline Tests**: [X] passed, [Y] failed (pre-existing)
**Pre-existing Failures**: [list of tests that were already failing]
**Baseline File**: `specs/[###-feature-name]/baseline-test-results.json`

## Chunk Status
- [ ] Chunk 1.1: [name] - Status: PENDING
- [ ] Chunk 1.2: [name] - Status: PENDING

## Rollback Points
- **Baseline**: [commit hash before starting]
- **Chunk 1.1**: [commit hash after chunk 1.1]

## Test Regression Tracking
**New Failures Introduced**: None
**Regressions Fixed**: None

## Issues Log
[Track any issues encountered during execution]
```

→ If critical baseline failures exist: PAUSE "Consider fixing critical test failures before starting feature implementation"
→ If baseline cannot be established: ERROR "Cannot establish clean baseline - resolve test infrastructure issues"
✓ SUB-CHECKPOINT PASSED: Comprehensive test baseline established

✓ CHECKPOINT PASSED: Execution tracking initialized

### 3. **CONTINUOUS EXECUTION FLOW**
**Output to User**: Brief progress updates only
**Documentation**: Detailed logs in execution.md

Execute all chunks in continuous sequence:

#### 3A. **CHUNK PREPARATION SUB-CHECKPOINT**
- Load chunk definition from strategy
- Identify assigned primary and secondary agents for this chunk
- Load any chunk-specific context or dependencies
- Verify prerequisite chunks are complete (if any)
- Switch to appropriate specialist agent if different from previous chunk

→ If prerequisite chunks not complete: ERROR "Complete prerequisite chunks first"
→ If agent switch needed: Use `/AGENT_SELECTION_GUIDE` to determine optimal agent, then proceed
✓ SUB-CHECKPOINT PASSED: Chunk preparation complete

#### 3B. **FOCUSED IMPLEMENTATION SUB-CHECKPOINT**
Using the assigned specialist agent, implement the chunk:

**Implementation Approach:**
- Focus ONLY on the current chunk's scope
- Resist scope creep - defer additional improvements to future chunks or features
- **Proceed with recommended approaches** when clear path exists
- Use existing patterns and code when possible
- Implement minimal viable functionality first, then enhance

**Autonomous Decision Making** (proceed without asking):
- Clear requirement interpretation from definition/strategy
- Well-established implementation patterns exist in codebase
- Standard architectural approaches for the technology stack
- Conventional error handling and validation approaches
- Typical testing strategies for the identified risk level

**Critical Clarification Triggers** (ONLY these should pause execution):
- **BLOCKING**: External service credentials or endpoints completely unknown
- **BLOCKING**: Fundamental business logic rules undefined and cannot be inferred
- **BLOCKING**: Critical security implications with no established pattern
- **BLOCKING**: Database schema changes that could cause data loss
- **BLOCKING**: Breaking API changes affecting other teams/systems

**Implementation Quality Gates:**
- Code follows constitutional principles (type safety, performance)
- Uses existing project patterns and conventions
- Includes appropriate error handling
- Has reasonable test coverage for the risk level
- Documentation updated if architectural changes

→ If BLOCKING issue encountered: PAUSE "BLOCKING: [specific critical issue requiring user decision]"
→ If non-blocking uncertainty: PROCEED with recommended approach and document decision
→ If implementation fails quality gates: RETRY until gates pass
✓ SUB-CHECKPOINT PASSED: Chunk implementation complete

#### 3C. **CHUNK VALIDATION SUB-CHECKPOINT**
Validate the chunk according to strategy-defined gates with test regression detection:

**ENHANCED VALIDATION WITH BASELINE COMPARISON**:
1. **Run Current Test Suite**
2. **Compare Against Baseline**
3. **Handle Test Regressions Automatically**
4. **Validate Chunk-Specific Requirements**

#### **3C1. TEST REGRESSION DETECTION**
After each chunk implementation, detect and handle test regressions:

**Test Regression Analysis:**
```bash
# Run current test suite
pnpm run test
pnpm run test:integration
pnpm run lint
pnpm run typecheck
```

**Regression Detection Logic:**
```javascript
// Compare current results with baseline
const currentResults = getCurrentTestResults();
const baselineResults = loadBaseline('specs/[###-feature-name]/baseline-test-results.json');

// Identify new failures (tests that passed in baseline but fail now)
const newFailures = findNewFailures(currentResults, baselineResults);

// Identify fixed tests (tests that failed in baseline but pass now)
const fixedTests = findFixedTests(currentResults, baselineResults);
```

**Automatic Regression Handling:**

**NEW TEST FAILURES** (tests that passed in baseline but fail now):
- **Root Cause**: Likely caused by current implementation
- **Action**: Automatically attempt to fix the failing tests
- **Fix Strategy**:
  1. Analyze test failure and error message
  2. Determine if test needs updating due to legitimate changes
  3. Update test assertions/expectations if change is intentional
  4. Fix implementation if test failure indicates a bug

**PREVIOUSLY FAILING TESTS** (tests that were already failing in baseline):
- **Root Cause**: Pre-existing issues unrelated to current feature
- **Action**: Ignore during validation (don't block feature progress)
- **Tracking**: Continue to monitor but don't require fixing

**FIXED TESTS** (tests that failed in baseline but pass now):
- **Root Cause**: Current implementation inadvertently fixed existing issues
- **Action**: Document the improvement and continue
- **Tracking**: Record as positive side effect

**Test Regression Response Matrix:**
```markdown
| Test Status | Baseline | Current | Action |
|-------------|----------|---------|--------|
| PASS → PASS | ✅ | ✅ | Continue |
| PASS → FAIL | ✅ | ❌ | **AUTO-FIX** |
| FAIL → PASS | ❌ | ✅ | Document improvement |
| FAIL → FAIL | ❌ | ❌ | Ignore (pre-existing) |
```

#### **3C2. AUTOMATIC TEST FIXING**
When new test failures are detected, automatically attempt repairs:

**Test Fix Strategies:**

1. **Assertion Updates** (when implementation changes are legitimate):
   ```typescript
   // Before: expect(result.count).toBe(5)
   // After:  expect(result.count).toBe(7) // Updated for new feature
   ```

2. **Mock Updates** (when APIs or interfaces change):
   ```typescript
   // Update mocks to match new API signatures
   // Add new required parameters or properties
   ```

3. **Test Data Updates** (when data structures evolve):
   ```typescript
   // Update test fixtures to match new data schema
   // Add required fields or update validation rules
   ```

4. **Implementation Fixes** (when tests reveal actual bugs):
   ```typescript
   // Fix the implementation to make legitimate tests pass
   // Preserve intended behavior while fixing bugs
   ```

**Auto-Fix Process:**
```markdown
1. **Analyze Failure**: Parse test failure message and stack trace
2. **Determine Cause**:
   - Implementation bug → Fix implementation
   - Legitimate change → Update test expectations
   - Breaking change → Update test setup/mocks
3. **Apply Fix**: Make minimal targeted changes
4. **Re-run Tests**: Verify fix resolves the issue
5. **Document**: Log the fix in execution.md
```

**BASIC VALIDATION** (all chunks):
- Code compiles without errors
- **No NEW test regressions** (compared to baseline)
- Basic smoke test for implemented functionality
- Linting and type checking pass

**STANDARD VALIDATION** (MODERATE+ complexity):
- All baseline tests still pass or are auto-fixed
- New unit tests pass for new business logic
- Integration tests pass for cross-package interactions
- Performance within acceptable bounds
- Code review checklist passed

**COMPREHENSIVE VALIDATION** (COMPLEX + HIGH RISK):
- Full test suite passes (including auto-fixes)
- Contract tests validate API changes
- End-to-end tests cover critical user paths
- Security review for sensitive changes
- Architecture review for structural changes
- **Test coverage maintained or improved**

**Enhanced Validation Process:**
1. Run comprehensive test suite
2. **Compare results against established baseline**
3. **Automatically fix new test regressions**
4. Perform manual verification of chunk functionality
5. Check integration with existing system
6. **Update test regression tracking in execution.md**
7. Document any issues or concerns discovered
8. Confirm chunk meets its success criteria

**Test Regression Reporting:**
```markdown
## Test Status After Chunk [X.Y]
**New Failures Introduced**: 0 (all auto-fixed)
**Tests Auto-Fixed**: 3 (updated assertions for new API)
**Pre-existing Failures**: 4 (unchanged from baseline)
**Tests Inadvertently Fixed**: 1 (auth timeout handling)
**Overall Test Health**: ✅ IMPROVED
```

→ If new test failures cannot be auto-fixed: PAUSE "Test regressions require manual review: [specific failures]"
→ If validation fails: ROLLBACK to previous chunk state and RETRY implementation
→ If validation raises new risks: ESCALATE to system architect for guidance
✓ SUB-CHECKPOINT PASSED: Chunk validation complete with test regression handling

#### 3D. **CHUNK COMPLETION SUB-CHECKPOINT**
- Commit chunk changes with clear commit message
- Update execution tracking with completion status
- Create rollback point for next chunk
- Update overall progress indicators
- Notify next agent if handoff required

```
git commit -m "feat(chunk-1.1): [chunk description]

- [specific change 1]
- [specific change 2]
- [specific change 3]

Chunk validation: ✓ PASSED
Next chunk: [chunk ID or COMPLETE]"
```

✓ SUB-CHECKPOINT PASSED: Chunk completion recorded

#### 3E. **CONTINUOUS PROGRESS EVALUATION**
After each chunk, automatically assess and continue (NO user interaction required):

**Enhanced Progress Update to User:**
```
✅ Chunk [X.Y]: [Name] completed ([duration])
📊 Progress: [X]/[Total] chunks ([percentage]%)
🧪 Tests: [Y] auto-fixed, [Z] regressions resolved
➡️ Next: [Brief next chunk description]
```

**Auto-Resolution Patterns (Continue without pause):**
- ✅ Validation passed + No test regressions → Continue to next chunk immediately
- ✅ Validation passed + Test auto-fixes successful → Continue to next chunk
- ⚠️ Single validation failure → Retry with adjusted approach, then continue
- 🔧 Minor scope additions (<20% effort) → Implement and note in execution.md, continue
- 📝 Technical debt within scope → Refactor inline, continue
- 📈 Standard resource constraints → Optimize implementation, continue
- 🧪 Test regressions detected → Auto-fix tests and continue

**Enhanced Critical Pause Triggers (ONLY these stop execution):**
- 🚫 Multiple validation failures (fundamental approach issue)
- 🚫 Scope creep >50% of original estimate (requires user decision)
- 🚫 Technical debt threatening system stability
- 🚫 External blocking dependency unavailable
- 🚫 Breaking changes discovered affecting other systems
- 🚫 **Test regressions that cannot be automatically fixed** (requires manual review)
- 🚫 **Critical test infrastructure failures** (test runner broken)

**Test Regression Integration in Execution Flow:**
→ If test regressions auto-fixed: CONTINUE + LOG fixes + UPDATE regression tracking
→ If test regressions cannot be auto-fixed: PAUSE "🚨 TEST BLOCKED: [specific test failures] - require manual review"
→ If critical issue: PAUSE "🚨 BLOCKED: [specific issue] - requires intervention"
→ If manageable: AUTO-RESOLVE + LOG details + CONTINUE to next chunk
→ Loop continues until all chunks complete or blocked

**Test Health Monitoring:**
- Track test regression trends across chunks
- Monitor test auto-fix success rate
- Alert if test health degrades significantly
- Maintain running count of total tests fixed vs introduced regressions

### 4. **EXECUTION COMPLETION**
When all chunks complete successfully:

#### **4A. FINAL TEST VALIDATION SUB-CHECKPOINT**
Run comprehensive final test validation and baseline comparison:

**Final Test Suite Execution:**
```bash
# Run complete test suite for final validation
pnpm run test        # All unit tests
pnpm run test:integration  # All integration tests
pnpm run lint        # Code quality checks
pnpm run typecheck   # TypeScript validation
```

**Final Baseline Comparison:**
- Compare final test results against original baseline
- Generate comprehensive test health report
- Document all test improvements and regressions handled
- Verify no unresolved test regressions remain

**Final Test Health Summary:**
```json
{
  "final_timestamp": "2025-10-21T08:45:22Z",
  "implementation_commit": "[final git commit hash]",
  "baseline_comparison": {
    "original_baseline": {
      "total_tests": 147,
      "passed": 142,
      "failed": 5
    },
    "final_results": {
      "total_tests": 156,  // 9 new tests added
      "passed": 154,
      "failed": 2         // 3 fewer failures than baseline
    },
    "improvements": {
      "new_tests_added": 9,
      "regressions_auto_fixed": 12,
      "pre_existing_issues_resolved": 3,
      "test_coverage_improved": "+5.2%"
    }
  }
}
```

**Enhanced User Output:**
```
🎉 Implementation Complete!
📊 [X]/[X] chunks completed successfully
⏱️ Total time: [duration] (vs [estimate])
🧪 Test Health: [Y] tests added, [Z] regressions auto-fixed, +[W]% coverage
✅ Baseline Comparison: [A] fewer failures than start, [B] tests inadvertently fixed
📄 Detailed report: specs/[feature]/execution.md
📄 Test summary: specs/[feature]/final-test-results.json
```

#### 5A. **INTEGRATION VALIDATION SUB-CHECKPOINT**
- Run full system test suite to ensure no regressions
- Validate end-to-end functionality works as intended
- Check performance benchmarks against requirements
- Verify constitutional compliance (TDD, type safety, performance budgets)
- Test integration points with other packages/systems

#### 5B. **FINAL QUALITY ASSESSMENT SUB-CHECKPOINT**
- Compare implemented solution against original success criteria
- Assess technical debt introduced or resolved
- Evaluate test coverage appropriateness for risk level
- Check documentation completeness
- Validate that solution can be maintained by team

#### 5C. **COMPLETION DOCUMENTATION SUB-CHECKPOINT**
Update execution tracking with final status:

```markdown
## Final Status: COMPLETE ✅
**Completed**: [timestamp]
**Total Chunks**: [X] chunks
**Total Effort**: [actual time vs estimate]
**Success Criteria Met**: [✓/✗ for each criterion]

## Implementation Summary
**What was built**: [brief description]
**Key architectural decisions**: [major decisions made]
**Test coverage**: [summary of testing approach used]
**Performance impact**: [any performance considerations]

## Handoff Notes
**Maintenance responsibility**: [which agent/team]
**Known limitations**: [any limitations or future improvements needed]
**Monitoring requirements**: [what to watch for in production]
```

✓ CHECKPOINT PASSED: Implementation complete and documented

## Autonomous Execution Guidelines

**DEFAULT MODE: AUTONOMOUS EXECUTION**

The agent should proceed with implementation using best judgment and established patterns. Only pause execution for truly critical blocking issues that cannot be resolved through reasonable assumptions and standard practices.

### **PROCEED AUTONOMOUSLY When:**

**Technical Implementation Decisions:**
- Choosing between established patterns (follow existing codebase patterns)
- Error handling strategies (use constitutional principles as guide)
- Validation approaches (apply risk-appropriate testing strategy)
- Performance optimizations (implement standard optimizations within performance budgets)
- Code organization and structure (follow existing package conventions)

**Minor Ambiguities:**
- UI/UX details not specified (use existing design patterns, note decisions)
- Edge case handling (implement reasonable defaults, document assumptions)
- Non-critical configuration values (use sensible defaults from similar features)
- Logging and monitoring details (follow existing observability patterns)
- Documentation format and style (follow existing documentation conventions)

**Technology Stack Decisions:**
- Library/framework usage (prefer existing project dependencies)
- Testing framework choices (use project's established testing tools)
- Build and deployment approaches (follow existing CI/CD patterns)
- Environment configuration (use established environment variable patterns)

### **PAUSE EXECUTION ONLY For:**

**Critical Blockers (BLOCKING tag required):**
- **External Dependencies**: Missing API keys, service URLs, or third-party credentials
- **Data Safety**: Database migrations or operations that could cause data loss
- **Security Critical**: Authentication, authorization, or encryption implementation without clear requirements
- **Breaking Changes**: API modifications that will affect other teams or external integrations
- **Business Logic**: Core business rules that cannot be reasonably inferred from context

**Decision Documentation Pattern:**
When proceeding autonomously with uncertain details:
```markdown
**AUTONOMOUS DECISION**: [Brief description of decision made]
**REASONING**: [Why this approach was chosen]
**ALTERNATIVES CONSIDERED**: [Other options that were available]
**IMPACT**: [Low/Medium - why this won't cause major issues]
```

### **Confidence Indicators for Autonomous Decisions:**

**HIGH CONFIDENCE (Always Proceed):**
- Exact pattern exists elsewhere in codebase
- Constitutional principles provide clear guidance
- Industry standard practices apply
- Risk level is LOW according to assessment

**MEDIUM CONFIDENCE (Proceed with Documentation):**
- Similar patterns exist with minor variations needed
- Multiple valid approaches exist, but one is clearly preferred
- Technical trade-offs exist but impact is contained within chunk
- Risk level is MEDIUM but approach is well-established

**LOW CONFIDENCE (Evaluate for BLOCKING):**
- No existing patterns and high uncertainty about correct approach
- Multiple approaches with significant different trade-offs
- Potential for system-wide impact or data loss
- Risk level is HIGH and approach is experimental

### **Escalation Path:**
When encountering LOW confidence situations:
1. **First**: Check if issue qualifies as BLOCKING (using criteria above)
2. **If BLOCKING**: Pause with clear BLOCKING tag and specific question
3. **If NOT BLOCKING**: Proceed with best judgment, document decision, escalate to system architect in chunk completion notes if needed

## Pragmatic Testing Strategy

**RISK-BASED TESTING APPROACH:**

**HIGH RISK Features** (security, data integrity, critical user flows):
- Comprehensive test coverage including edge cases
- Integration tests for all external interfaces
- Performance tests for critical paths
- Security validation for sensitive operations

**MEDIUM RISK Features** (user experience, business logic):
- Unit tests for complex business logic
- Integration tests for main user flows
- Basic performance spot-checks
- Manual testing of key scenarios

**LOW RISK Features** (internal refactoring, minor UI changes):
- Unit tests only for complex logic
- Manual verification of functionality
- Regression testing that existing features still work
- No extensive test suite creation

## Agent Handoff Protocol

**WHEN TO SWITCH AGENTS:**
- Chunk involves different technology domain (React → MCP → Crawling)
- Implementation requires different expertise (UI design → Backend logic)
- Strategic architectural decisions needed (escalate to system architect)
- Cross-package integration points (coordinate with multiple specialists)

**HANDOFF PROCESS:**
1. Current agent summarizes chunk context and any discoveries
2. New agent reviews context and confirms understanding
3. If needed, brief consultation with system architect for continuity
4. New agent takes ownership and continues with next chunk

**HANDOFF DOCUMENTATION:**
```markdown
## Agent Handoff: [From Agent] → [To Agent]

**Context Transfer:**
- **Completed chunks**: [list with key outcomes]
- **Current state**: [what's been implemented and how]
- **Key decisions made**: [important architectural or technical decisions]
- **Issues discovered**: [any concerns or technical debt found]

**Next Chunk Context:**
- **Chunk scope**: [what the next agent needs to implement]
- **Dependencies**: [what they can assume is complete]
- **Special considerations**: [anything specific to be aware of]
```

## Error Handling and Recovery

**COMMON ERROR SCENARIOS:**

**Chunk Validation Failure:**
1. Review failure reason and root cause
2. Determine if issue is implementation approach or requirements
3. Roll back to previous checkpoint
4. Retry with adjusted approach or escalate for guidance

**Scope Ambiguity Discovery:**
1. Pause implementation immediately
2. Document the specific ambiguity discovered
3. Ask user for clarification with specific options
4. Update definition if needed and continue

**Technical Blocker:**
1. Document the specific blocker and attempted solutions
2. Escalate to system architect for guidance
3. Consider alternative implementation approaches
4. Update strategy if architectural changes needed

**Agent Expertise Mismatch:**
1. Recognize when current agent lacks required expertise
2. Escalate to system architect for agent recommendation
3. Perform clean handoff to appropriate specialist
4. Continue with better-matched agent

## Quality Gates Summary

## Quick Reference: When to Pause vs Proceed

### 🟢 **ALWAYS PROCEED** (High Confidence)
- Following existing code patterns
- Using established project conventions
- Applying constitutional principles
- Standard error handling and validation
- Industry best practices for the technology stack

### 🟡 **PROCEED WITH NOTES** (Medium Confidence)
- Minor UI/UX ambiguities (use existing patterns, document choice)
- Edge case handling (reasonable defaults, note assumptions)
- Non-critical config values (sensible defaults, document rationale)
- Library version choices (prefer project standards, note decision)

### 🔴 **PAUSE ONLY FOR BLOCKING** (Critical Issues)
- 🚫 External API credentials/endpoints completely missing
- 🚫 Database changes that could cause data loss
- 🚫 Security implementations without clear requirements
- 🚫 Breaking API changes affecting other teams
- 🚫 Core business logic that cannot be reasonably inferred

### Decision Framework:
```
1. Can I follow existing patterns? → PROCEED
2. Are constitutional principles clear? → PROCEED
3. Is this a standard technical decision? → PROCEED
4. Could this cause data loss/security issues? → EVALUATE FOR BLOCKING
5. Will this break other systems? → EVALUATE FOR BLOCKING
6. If uncertain but not blocking → PROCEED + DOCUMENT DECISION
```

This command ensures that implementation is:
- ✅ **Focused**: One chunk at a time, avoiding overwhelming scope
- ✅ **Practical**: Testing and validation appropriate to actual risk
- ✅ **Specialized**: Right expertise applied to each chunk
- ✅ **Manageable**: Clear rollback and recovery mechanisms
- ✅ **Accountable**: Progress tracking and clear completion criteria
- ✅ **Autonomous**: Confident execution with minimal unnecessary interruptions
