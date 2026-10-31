---
description: Intelligent codebase impact assessment with dynamic complexity analysis and strategic recommendations
---

**AGENT SELECTION**: For substantial assessment work, use `/AGENT_SELECTION_GUIDE` command to determine the optimal agent. Use specialized agents when:
- Cross-package impact analysis required
- Complex technical feasibility assessment needed
- Performance or architectural concerns identified

**Primary agents**: **mcpaas-system-architect** (cross-cutting analysis), package specialists for domain-specific impact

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
- **Use ROOT commands** (.claude/commands/sdlc-*) for features affecting **multiple packages** or **cross-package integration**
- **Use PACKAGE-LOCAL commands** (packages/*/​.claude/commands/sdlc-*) for features **isolated to a single package**

**INTELLIGENT CODEBASE IMPACT ASSESSMENT**

## Core Philosophy

This command replaces `/analyze` with a more strategic, context-aware approach that:
- **Analyzes actual codebase impact** rather than theoretical completeness
- **Proposes pragmatic testing strategies** based on real risk levels
- **Identifies the right specialists** for each aspect of the work
- **Recommends appropriate implementation approaches** based on complexity

## Execution Flow

### 1. **PREREQUISITE VALIDATION CHECKPOINT**
- Load the feature definition from `/sdlc-define` output or recent `specs/*/definition.md`
- If no definition exists, prompt user to run `/sdlc-define` first
- Validate definition contains required classification information
- Load constitutional principles and project constraints

**Context Optimization Check:**
- Check complexity level from definition.md Classification section
- If complexity is **TRIVIAL** (1-3 hours):
  - **SKIP ASSESSMENT ENTIRELY** - no need for codebase analysis
  - **OUTPUT**: "✅ TRIVIAL feature detected - skipping assessment phase for context optimization"
  - **RECOMMENDATION**: "Proceed directly to `/sdlc-execute` with definition.md only"
  - **CONTEXT SAVINGS**: ~3,900 tokens (avoid assessment.md generation)
  - **EXIT** command successfully without generating assessment.md
- If complexity is **SIMPLE** (4-8 hours):
  - **ENABLE** lightweight assessment mode (200 words max)
  - **FOCUS**: Complexity validation only, skip detailed codebase analysis
  - **SKIP**: Technical debt assessment, extensive integration analysis, code examples
  - **CONTEXT SAVINGS**: ~2,500 tokens (lightweight vs full assessment)
- If complexity is **MODERATE** or **COMPLEX**:
  - **CONTINUE** with full assessment as normal

→ If definition missing or incomplete: ERROR "Run /sdlc-define first to establish feature scope"
→ If TRIVIAL complexity: EXIT "Assessment skipped - proceed to /sdlc-execute"
✓ CHECKPOINT PASSED: Feature definition loaded and validated (or assessment skip confirmed)

### 2. **CODEBASE ANALYSIS CHECKPOINT**
Perform dynamic codebase analysis based on feature scope:

**Package Impact Detection:**
- Scan affected packages for existing patterns and dependencies
- Identify integration points and shared components
- Assess current test coverage in affected areas
- Check for similar features or recent changes

**Dependency Analysis:**
- Map dependencies between affected packages
- Identify shared utilities that may need updating
- Check for version compatibility issues
- Assess impact on build and deployment processes

**Technical Debt Assessment:**
- Identify areas of high technical debt in affected code
- Assess maintenance burden of current implementations
- Check for outdated patterns or deprecated usage
- Evaluate code quality in target areas

→ If codebase analysis reveals critical issues: FLAG "High-risk technical debt detected in target areas"
✓ CHECKPOINT PASSED: Codebase impact analyzed and documented

### 3. **COMPLEXITY VALIDATION CHECKPOINT**
Validate and refine the complexity assessment from `/sdlc-define`:

**Complexity Factors Analysis:**
- **Code Volume**: Lines of code likely to change
- **Integration Complexity**: Number of systems/packages involved
- **Test Coverage Needs**: Current vs required test coverage
- **Knowledge Domain**: Specialized knowledge requirements
- **Risk Factor**: Potential for breaking existing functionality

**Complexity Adjustment:**
Based on codebase analysis, may adjust complexity level:
- UPGRADE complexity if: Technical debt high, poor test coverage, critical systems
- MAINTAIN complexity if: Analysis confirms original assessment
- DOWNGRADE complexity if: Existing patterns available, high test coverage, isolated changes

→ If complexity adjustment needed: UPDATE complexity level with justification
✓ CHECKPOINT PASSED: Complexity level validated and refined

### 4. **TESTING STRATEGY DETERMINATION CHECKPOINT**
Generate pragmatic testing strategy based on real risk assessment:

**Risk-Based Testing Approach:**

**HIGH RISK** (security, data integrity, critical user flows):
- Unit tests for all business logic changes
- Integration tests for cross-system interactions
- Contract tests for API changes
- End-to-end tests for user-critical flows
- Performance tests for bottleneck areas

**MEDIUM RISK** (user experience, feature functionality):
- Unit tests for complex business logic only
- Integration tests for cross-package interactions
- Basic end-to-end testing for happy path
- Spot-check existing tests still pass

**LOW RISK** (internal refactoring, minor enhancements):
- Unit tests only for new complex logic
- Validation that existing tests still pass
- Manual verification of changes

**Testing Strategy Output:**
```markdown
## Testing Strategy

### Required Tests (Non-negotiable)
- [ ] [Specific test requirement based on risk]
- [ ] [Another specific requirement]

### Recommended Tests (If Time Permits)
- [ ] [Nice-to-have test]
- [ ] [Additional coverage]

### Skip These Tests (Low Value)
- [X] [Test type not needed for this change]
- [X] [Another unnecessary test type]
```

✓ CHECKPOINT PASSED: Pragmatic testing strategy defined

### 5. **AGENT SPECIALIZATION ASSIGNMENT CHECKPOINT**
Based on package impact and complexity, assign appropriate specialized agents:

**Agent Assignment Logic:**

**Single Package Focus:**
- packages/dashboard/ → dashboard-frontend-engineer
- packages/docs-mcp-server/ → docs-mcp-engineer
- packages/react-docs-mcp-server/ → react-mcp-engineer
- packages/web-crawler/ → web-crawler-engineer
- packages/shared/ → shared-library-engineer

**Cross-Package Focus:**
- Architecture changes → mcpaas-system-architect (primary)
- Integration work → mcpaas-system-architect + relevant specialists
- Performance optimization → mcpaas-system-architect + affected specialists

**Specialist Coordination:**
- Complex features: mcpaas-system-architect coordinates multiple specialists
- Simple features: Single specialist with architecture review
- Trivial features: Single specialist autonomy

**Agent Assignment Output:**
```markdown
## Implementation Team Assignment

### Primary Agent: [agent-name]
**Responsibility**: [primary role and decision-making authority]

### Supporting Agents:
- **[agent-name]**: [specific responsibility]
- **[agent-name]**: [specific responsibility]

### Escalation Path:
[When to escalate to system architect or product manager]
```

✓ CHECKPOINT PASSED: Implementation team assigned

### 6. **IMPLEMENTATION APPROACH RECOMMENDATION CHECKPOINT**
Based on complexity and risk, recommend implementation approach:

**Approach Categories:**

**DIRECT IMPLEMENTATION** (TRIVIAL/SIMPLE + LOW RISK):
- Skip `/sdlc-strategize` and proceed to `/sdlc-execute`
- Single-shot implementation with basic validation
- Minimal planning overhead

**PHASED IMPLEMENTATION** (SIMPLE/MODERATE + MEDIUM RISK):
- Light planning with `/sdlc-strategize`
- 2-3 implementation chunks
- Validation gates between phases

**STRATEGIC IMPLEMENTATION** (MODERATE/COMPLEX + HIGH RISK):
- Full `/sdlc-strategize` planning required
- Multiple implementation chunks with rollback capability
- Extensive validation and review gates

**RESEARCH IMPLEMENTATION** (COMPLEX + HIGH RISK + HIGH UNCERTAINTY):
- Research spike before `/sdlc-strategize`
- Prototype critical components
- Risk mitigation planning

✓ CHECKPOINT PASSED: Implementation approach recommended

### 7. **CLARIFICATION CHECKPOINT**
Ask for clarification when analysis reveals ambiguities or uncertainties:

**Technical Clarification Triggers**:
- Multiple valid implementation approaches with significant trade-offs
- Unclear performance requirements that impact architecture decisions
- Ambiguous integration requirements with other systems
- Uncertain data persistence or security requirements
- Risk assessment unclear due to incomplete information
- Agent assignment conflicts requiring user preference
- Testing strategy uncertainty due to unclear quality requirements

**Assessment Clarification Triggers**:
- Complexity level uncertain due to conflicting indicators
- Resource constraints or timeline expectations unclear
- Scope boundaries that impact assessment accuracy
- Dependencies on other features or systems not clearly defined
- Business criticality or priority not evident from definition

**Clarification Format**:
```
1. Which approach do you prefer for [specific decision]?
   A) [Option A with trade-offs]
   B) [Option B with trade-offs]
   C) [Option C with trade-offs]
   D) Need more analysis (please specify requirements)

2. What are the performance/quality expectations?
   A) Standard performance (existing system benchmarks)
   B) High performance (specific metrics: ___)
   C) Enterprise grade (compliance requirements: ___)
   D) Not critical for initial implementation

3. How should this integrate with existing systems?
   A) Minimal integration (isolated implementation)
   B) Standard integration (follow existing patterns)
   C) Deep integration (modify existing systems)
   D) Custom integration approach (please specify)
```

→ If assessment is clear and complete: PROCEED without questions
→ If ambiguities affect recommendations: ASK clarifying questions
→ If critical uncertainties remain: REQUEST additional context before proceeding
✓ CHECKPOINT PASSED: Assessment clarified and complete

### 8. **ASSESSMENT REPORT GENERATION CHECKPOINT**
Generate concise, actionable assessment report with complexity-appropriate verbosity:

**For SIMPLE Complexity (Lightweight Mode):**
```markdown
# Implementation Assessment: [FEATURE NAME]

## Impact Summary
**Complexity**: SIMPLE (confirmed) | **Risk**: LOW-MEDIUM | **Effort**: 4-8 hours
**Affected**: [single package] | **Agent**: [primary specialist]

## Quick Analysis
**Integration**: [1-2 sentence summary of changes]
**Patterns**: [Reusable code/patterns available: yes/no]

## Recommended Approach
**Next**: Skip `/sdlc-strategize` → proceed to `/sdlc-execute` with lightweight planning
**Strategy**: DIRECT (2-3 chunks max, minimal validation gates)
```
(Target: 200 words max for SIMPLE)

**For MODERATE/COMPLEX Complexity (Full Assessment):**
```markdown
# Implementation Assessment: [FEATURE NAME]

## Impact Summary
**Complexity**: [MODERATE|COMPLEX] (confirmed/adjusted from definition)
**Risk Level**: [HIGH|MEDIUM|LOW]
**Affected Packages**: [list with specific impact details]
**Implementation Effort**: [refined estimate based on codebase analysis]

## Codebase Analysis
**Integration Points**: [specific files, APIs, or systems that will be modified]
**Technical Debt Impact**: [areas of concern or opportunity for improvement]
**Existing Patterns**: [reusable patterns or code that can be leveraged]

## Testing Strategy
[Risk-based testing requirements - see checkpoint 4 output]

## Implementation Team
[Agent assignments - see checkpoint 5 output]

## Recommended Approach
**Next Command**: [/sdlc-strategize OR /sdlc-execute]
**Implementation Strategy**: [DIRECT|PHASED|STRATEGIC|RESEARCH]
**Key Risks**: [top 2-3 risks with mitigation suggestions]

## Decision Points
[Any remaining ambiguities that need clarification before proceeding]
```

**Context Optimization Notes:**
- TRIVIAL: No assessment.md generated (skip entirely)
- SIMPLE: Lightweight assessment (~200 words, ~1,300 tokens vs 3,900 tokens)
- MODERATE: Compressed assessment (~1,500 words, ~2,000 tokens vs 3,900 tokens)
- COMPLEX: Full assessment justified (~2,500+ words)

✓ CHECKPOINT PASSED: Assessment report generated with appropriate detail level

## Output Format

**Brief User Output:**
```
✅ Assessment Complete: [Feature Name]
📋 Complexity: [LEVEL] | Risk: [LEVEL] | Approach: [DIRECT/PHASED/STRATEGIC]
💼 Affected: [Package list] | Agent: [Primary agent assigned]
📄 Full analysis: specs/[###-feature-name]/assessment.md
➡️ Next: [/sdlc-strategize or /sdlc-execute with reasoning]
```

**Detailed Documentation:**
- Save complete assessment to `specs/[###-feature-name]/assessment.md`
- Include codebase impact analysis, testing strategy, agent assignments
- Update complexity in definition.md if adjusted

## Quality Gates

**Assessment Quality Validation:**
- Impact analysis is specific, not generic
- Testing strategy matches actual risk level
- Agent assignments align with package impact
- Implementation approach matches complexity
- No unnecessary overhead for simple changes

## Error Handling and Recovery

**Common Scenarios:**
- **Insufficient codebase context**: Request more specific package/file information
- **Conflicting complexity indicators**: Present options and ask for user preference
- **High-risk discovery**: Flag immediately and recommend risk mitigation
- **Agent assignment conflicts**: Escalate to system architect for resolution

**Recovery Actions:**
- Save partial assessment to prevent data loss
- Provide specific remediation steps
- Suggest alternative approaches when blocked
- Update definition if major scope changes discovered

This command ensures implementation planning is grounded in actual codebase reality rather than theoretical completeness, leading to more efficient and appropriate development approaches.
