---
description: Adaptive implementation strategy planning that scales from simple to complex based on assessment results
---

**AGENT SELECTION**: For substantial strategic planning work, use `/AGENT_SELECTION_GUIDE` command to determine the optimal agent. Use specialized agents when:
- Complex multi-chunk implementation planning required
- Cross-package coordination needed
- Risk mitigation strategies must be developed

**Primary agents**: **mcpaas-system-architect** (strategic planning), package specialists for implementation details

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

**ADAPTIVE IMPLEMENTATION STRATEGY PLANNING**

## Core Philosophy

This command replaces `/plan` with a more adaptive, right-sized approach that:
- **Scales planning depth** to match actual complexity and risk
- **Focuses on implementation chunks** rather than exhaustive documentation
- **Defines pragmatic validation gates** that prevent over-engineering
- **Specifies agent handoffs** for efficient specialist utilization

## Execution Flow

### 1. **PREREQUISITE VALIDATION CHECKPOINT**
- Load feature definition from `specs/[###-feature-name]/definition.md`
- Load assessment report from `specs/[###-feature-name]/assessment.md`
- If assessment recommends DIRECT implementation, warn user they may skip this command
- Validate assessment contains complexity, risk, and agent assignments

**Context Optimization Mode Detection:**
- Check complexity level from assessment.md
- **SIMPLE complexity**: Should have skipped strategy (assessment recommends DIRECT) → WARN "Strategy not needed for SIMPLE features"
- **MODERATE complexity**: Enable **COMPRESSION MODE**
  - Compressed validation gates (1-line format)
  - Minimal code examples (none or 1-2 max)
  - Condensed chunk descriptions
  - Target: 3-5 chunks max, ~2,500 words (vs 4,500 words full detail)
- **COMPLEX complexity**: Full detail mode (current behavior)
  - Comprehensive validation gates (5-7 line checklists)
  - Code examples for TDD patterns
  - Detailed chunk breakdowns
  - Target: 5-8+ chunks, 4,000+ words

→ If prerequisites missing: ERROR "Run /sdlc-define and /sdlc-assess first"
→ If SIMPLE + assessment recommends DIRECT: WARN "Consider proceeding directly to /sdlc-execute (skip strategy)"
→ If MODERATE: ENABLE compression mode for context savings
✓ CHECKPOINT PASSED: Prerequisites loaded and compression mode determined

### 2. **PLANNING DEPTH DETERMINATION CHECKPOINT**
Based on assessment results, determine appropriate planning depth:

**PLANNING DEPTH MATRIX:**
```
                LOW RISK    MEDIUM RISK    HIGH RISK
SIMPLE         LIGHT       STANDARD       STANDARD
MODERATE       STANDARD    DETAILED       DETAILED
COMPLEX        DETAILED    COMPREHENSIVE  COMPREHENSIVE
```

**LIGHT PLANNING** (2-3 chunks, minimal docs):
- Basic chunk breakdown
- Simple validation gates
- Single specialist assignment

**STANDARD PLANNING** (3-5 chunks, focused docs):
- Detailed chunk breakdown with dependencies
- Validation gates with rollback points
- Primary + secondary specialist coordination

**DETAILED PLANNING** (5-8 chunks, comprehensive docs):
- Comprehensive chunk breakdown with parallel paths
- Multiple validation gates and testing checkpoints
- Multi-specialist coordination with clear handoffs

**COMPREHENSIVE PLANNING** (8+ chunks, full documentation):
- Complete strategic breakdown with risk mitigation
- Extensive validation and testing strategy
- Full team coordination with escalation paths

✓ CHECKPOINT PASSED: Planning depth determined

### 3. **IMPLEMENTATION STRATEGY DESIGN CHECKPOINT**
Design the implementation approach based on planning depth:

**CHUNK BREAKDOWN STRATEGY:**

**For LIGHT planning:**
```markdown
## Implementation Chunks

### Chunk 1: Core Implementation
**Agent**: [single specialist]
**Scope**: [main functionality]
**Validation**: [basic functionality check]
**Estimated**: [time estimate]

### Chunk 2: Integration & Polish
**Agent**: [same or different specialist]
**Scope**: [integration and cleanup]
**Validation**: [integration testing]
**Estimated**: [time estimate]
```

**For STANDARD+ planning (MODERATE complexity - COMPRESSION MODE):**
```markdown
## Implementation Chunks

### Phase 1: Foundation
#### Chunk 1.1: Setup & Configuration
**Agent**: [specialist]
**Dependencies**: None
**Scope**: [specific tasks - 3-5 bullet points max]
**Gates**: [compressed 1-line format from checkpoint 4]
**Rollback**: [brief 1-sentence plan]
**Est**: [time]

#### Chunk 1.2: Core Logic
**Agent**: [specialist]
**Dependencies**: Chunk 1.1
**Scope**: [specific tasks]
**Gates**: [compressed format]
**Est**: [time]
```

**For DETAILED planning (COMPLEX complexity - FULL DETAIL):**
```markdown
### Phase 1: Foundation
#### Chunk 1.1: Setup & Configuration
**Agent**: [specialist]
**Dependencies**: None
**TDD Requirement**: Write tests BEFORE implementing
**Scope**: [detailed tasks with rationale]
**Test-First Implementation** (optional code examples):
\`\`\`typescript
// Example test structure (1-2 examples max)
describe('Feature', () => {
  test('validates requirement')
});
\`\`\`
**Validation Gates**: [detailed checkbox format]
**Rollback Plan**: [detailed multi-step plan]
**Estimated**: [time with breakdown]
```

**CODE EXAMPLE POLICY (Context Optimization):**
- **MODERATE complexity**: NO code examples (reference docs/patterns/tdd-patterns.md instead)
- **COMPLEX complexity**: 1-2 code examples MAX per chunk (only for novel patterns)
- **Rationale**: Code examples consume ~1,000 words (7 chunks × 15 lines = 105-140 lines)
- **Context Savings**: Eliminating code examples saves ~22% of strategy.md size

**PARALLEL CHUNK IDENTIFICATION:**
- Identify chunks that can run simultaneously
- Mark with [PARALLEL] flag
- Specify coordination requirements between parallel chunks
- Define merge/integration points

**CHUNK VERBOSITY TARGETS:**
- MODERATE (compressed): 50-100 words per chunk
- COMPLEX (full detail): 150-250 words per chunk

✓ CHECKPOINT PASSED: Implementation chunks designed with appropriate detail level

### 4. **VALIDATION STRATEGY CHECKPOINT**
Define pragmatic validation gates based on risk and complexity:

**VALIDATION GATE FORMATS:**

**COMPRESSED FORMAT** (for MODERATE complexity - context optimization):
```markdown
**Gates**: Compile ✓, Tests (X+), No breaking changes, Integration verified
```
Single-line format containing essential validation criteria. Example variations:
- `**Gates**: Routes (8×200), Nav link (pos 2), Active state, Tests (6+) ✓`
- `**Gates**: Schema valid, Migrations run, Seeds work, Tests (12+) passing`
- `**Gates**: UI renders, Data loads, Error handling, Tests (8+), ChromeDevTools verified`

**DETAILED FORMAT** (for COMPLEX complexity - full detail):
```markdown
**Validation Gates**:
- [ ] Code compiles without TypeScript errors
- [ ] All unit tests pass (minimum X tests)
- [ ] Integration tests pass for affected systems
- [ ] No breaking changes to existing functionality
- [ ] Performance benchmarks within acceptable range
```
Multi-line checkbox format with specific, actionable criteria.

**VALIDATION GATE TYPES:**

**BASIC GATES** (all complexity levels):
- Code compiles without errors
- No breaking changes to existing functionality
- Basic smoke test passes

**STANDARD GATES** (MODERATE+ complexity):
- Unit tests pass for new logic
- Integration tests pass for affected systems
- Performance benchmarks within acceptable range
- Code review by relevant specialist

**COMPREHENSIVE GATES** (COMPLEX + HIGH RISK):
- Full test suite passes
- Contract tests validate API changes
- End-to-end tests cover critical paths
- Security review for sensitive changes
- Architecture review for cross-cutting changes

**VALIDATION FORMAT SELECTION:**
- **MODERATE complexity**: Use COMPRESSED format (1-line, ~10-15 words per chunk)
- **COMPLEX complexity**: Use DETAILED format (5-7 line checklists per chunk)
- **Context Savings**: Compressed format reduces validation sections by ~80% (150 words → 30 words)

**EXAMPLE COMPRESSED VALIDATION IN CHUNKS:**
```markdown
#### Chunk 1.1: Route Setup
**Scope**: [description]
**Gates**: Routes registered, Nav link visible, Tests (4+) passing ✓
**Est**: 2-3 hours

#### Chunk 1.2: Handler Implementation
**Scope**: [description]
**Gates**: Handlers work, Multi-tenant isolation, Error handling, Tests (8+) ✓
**Est**: 3-4 hours
```

✓ CHECKPOINT PASSED: Validation gates defined with appropriate format

### 5. **AGENT COORDINATION STRATEGY CHECKPOINT**
Based on assessment agent assignments, define coordination strategy:

**COORDINATION PATTERNS:**

**SINGLE SPECIALIST AUTONOMY** (SIMPLE + LOW RISK):
- One specialist handles all chunks
- Minimal coordination overhead
- System architect available for escalation only

**SPECIALIST HANDOFF** (MODERATE complexity):
- Primary specialist handles most chunks
- Secondary specialist for specific expertise areas
- Clear handoff protocols between specialists
- System architect reviews integration points

**TEAM COORDINATION** (COMPLEX + HIGH RISK):
- Multiple specialists work in parallel
- System architect coordinates and makes architectural decisions
- Regular sync points between specialists
- Clear escalation and conflict resolution process

**Coordination Protocol:**
```markdown
## Agent Coordination

### Primary Responsibility Matrix
| Chunk | Primary Agent | Secondary Agent | Review Required |
|-------|---------------|-----------------|-----------------|
| 1.1   | [agent]       | None            | No              |
| 1.2   | [agent]       | [agent]         | System Arch     |

### Communication Protocol
- **Daily Updates**: [for COMPLEX projects]
- **Chunk Completion**: Notify next agent in sequence
- **Blocking Issues**: Escalate to system architect
- **Architecture Decisions**: System architect approval required

### Conflict Resolution
[Process for handling disagreements or blocking issues]
```

✓ CHECKPOINT PASSED: Agent coordination defined

### 6. **RISK MITIGATION PLANNING CHECKPOINT**
For MEDIUM+ risk projects, define risk mitigation strategies:

**COMMON RISKS & MITIGATIONS:**

**Technical Risks:**
- Dependency conflicts → Test in isolated environment first
- Performance regression → Benchmark before/after implementation
- Integration failures → Implement integration tests early

**Process Risks:**
- Scope creep → Strict change control process
- Knowledge silos → Cross-training and documentation requirements
- Timeline pressure → Built-in buffer time and optional scope

**Quality Risks:**
- Inadequate testing → Mandatory test coverage gates
- Code quality issues → Automated linting and review requirements
- Documentation gaps → Documentation as part of definition of done

```markdown
## Risk Mitigation Strategy

### High-Priority Risks
1. **[Risk Name]**
   - **Probability**: [High/Medium/Low]
   - **Impact**: [High/Medium/Low]
   - **Mitigation**: [Specific actions]
   - **Contingency**: [If mitigation fails]

### Monitoring & Alerts
- [How to detect if risks are materializing]
- [Who to notify and escalation process]
```

✓ CHECKPOINT PASSED: Risk mitigation planned

### 7. **CLARIFICATION CHECKPOINT**
Ask for clarification when strategic planning decisions are ambiguous:

**Planning Clarification Triggers**:
- Multiple valid chunk breakdown approaches with different trade-offs
- Uncertain resource allocation or agent assignment priorities
- Ambiguous validation requirements or quality gate definitions
- Unclear dependency sequencing or parallel execution opportunities
- Risk mitigation approach preferences when multiple options exist
- Timeline constraints or delivery milestone expectations unclear
- Agent coordination complexity uncertain (simple vs complex handoffs)

**Strategic Decision Triggers**:
- Planning depth uncertain (could be LIGHT vs STANDARD vs DETAILED)
- Chunk sizing preferences when multiple approaches are viable
- Validation strategy intensity unclear (basic vs comprehensive)
- Agent specialization vs generalization trade-offs
- Risk tolerance levels affecting mitigation strategy
- Performance vs delivery speed prioritization

**Clarification Format**:
```
1. What's your preference for chunk breakdown?
   A) Fewer, larger chunks (faster handoffs, higher risk per chunk)
   B) More, smaller chunks (more validation points, slower overall)
   C) Mixed approach (larger for low-risk, smaller for high-risk)
   D) Let me optimize based on technical factors

2. How should we prioritize timeline vs quality?
   A) Faster delivery (minimal validation, basic testing)
   B) Balanced approach (standard validation gates)
   C) Higher quality (comprehensive testing, extensive reviews)
   D) Depends on specific chunks (please specify criteria)

3. Agent coordination preference?
   A) Single agent autonomy (minimal handoffs)
   B) Specialist collaboration (expertise optimization)
   C) Hybrid approach (single lead with specialist consultation)
   D) Determine based on technical requirements
```

→ If planning approach is clear from assessment: PROCEED without questions
→ If strategic decisions need user input: ASK clarifying questions
→ If multiple valid approaches exist: REQUEST user preference
✓ CHECKPOINT PASSED: Strategic decisions clarified

### 8. **STRATEGY DOCUMENT GENERATION CHECKPOINT**
Generate the complete implementation strategy:

**Strategy Document Structure:**
```markdown
# Implementation Strategy: [FEATURE NAME]

## Strategy Overview
**Planning Depth**: [LIGHT|STANDARD|DETAILED|COMPREHENSIVE]
**Implementation Approach**: [from assessment]
**Total Estimated Effort**: [refined estimate]
**Key Success Metrics**: [how to measure success]

## Implementation Chunks
[Detailed chunk breakdown from checkpoint 3]

## Validation Strategy
[Validation gates and testing approach from checkpoint 4]

## Agent Coordination
[Coordination strategy from checkpoint 5]

## Risk Management
[Risk mitigation plan from checkpoint 6]

## Success Criteria
- [ ] [Specific deliverable or outcome]
- [ ] [Another specific deliverable]
- [ ] [Measurable success metric]

## Ready to Execute
**Next Command**: `/sdlc-execute`
**Starting Chunk**: [first chunk to implement]
**Assigned Agent**: [primary agent for first chunk]
```

**Quality Validation:**
- Strategy matches assessed complexity and risk
- Chunk breakdown is actionable and specific
- Agent assignments align with expertise areas
- Validation gates are appropriate, not excessive
- Risk mitigation is practical and implementable

✓ CHECKPOINT PASSED: Strategy document generated and validated

## Adaptive Planning Rules

**PLANNING SHORTCUTS:**
- Skip detailed technical architecture for SIMPLE complexity
- Skip comprehensive risk analysis for LOW risk features
- Skip multi-agent coordination for single-package changes
- Skip performance planning for non-performance-critical changes

**PLANNING ESCALATION:**
- Upgrade planning depth if risks discovered during analysis
- Add coordination complexity if dependencies emerge
- Include additional validation for critical system changes
- Involve product manager for business impact decisions

## Output Format

**Brief User Output:**
```
✅ Strategy Complete: [Feature Name]
📋 Planning: [DEPTH] | Chunks: [X] | Agents: [Y] | Est: [TIMELINE]
👥 Primary: [Agent] | Coordination: [Required/Simple]
📄 Full strategy: specs/[###-feature-name]/strategy.md
➡️ Ready: Run /sdlc-execute to begin implementation
```

**Detailed Documentation:**
- Save complete strategy to `specs/[###-feature-name]/strategy.md`
- Include chunk breakdown, validation gates, agent coordination
- Document risk mitigation and dependency management

## Quality Gates

**Strategy Quality Validation:**
- Planning depth appropriate for complexity/risk
- Chunks are right-sized (not too big or too small)
- Validation gates prevent problems without over-engineering
- Agent assignments optimize for expertise and efficiency
- Strategy is actionable and clear for execution phase

This command ensures that implementation planning is proportional to actual needs, avoiding both under-planning (leading to chaos) and over-planning (leading to inefficiency).
