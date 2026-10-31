---
description: Intelligently define features with dynamic clarification and contextual categorization
---

**AGENT SELECTION**: For substantial feature definition work, use `/AGENT_SELECTION_GUIDE` command to determine the optimal agent. Use specialized agents when:
- Feature involves complex business logic or cross-package impacts
- Multiple stakeholder perspectives needed
- Architectural implications require assessment

**Primary agents**: **mcpaas-feature-analyst** (requirements), **mcpaas-product-manager** (business), **mcpaas-system-architect** (technical)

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

**DYNAMIC FEATURE DEFINITION WITH INTELLIGENT CLARIFICATION**

## Core Philosophy

This command replaces `/specify` with a more intelligent, context-aware approach that:
- **Asks only critical questions** that impact implementation decisions
- **Automatically categorizes changes** to determine appropriate workflow depth
- **Focuses on user value** rather than comprehensive documentation
- **Generates actionable definitions** that directly feed into assessment and planning

## Execution Flow

### 1. **CONTEXT LOADING CHECKPOINT**
- Load constitutional principles from `.specify/memory/constitution.md`
- Review existing patterns from recent `specs/*/spec.md` files (last 5 features)
- Check project constraints from `CLAUDE.md` and package-specific constraints
- Parse user input to extract initial intent
→ If context loading fails: ERROR "Cannot access project context - verify repository state"
✓ CHECKPOINT PASSED: Project context loaded successfully

### 2. **INTENT ANALYSIS & CATEGORIZATION CHECKPOINT**
Analyze the user's request and automatically categorize:

**Change Categories:**
- **BUGFIX**: Fixing existing functionality that doesn't work as intended
- **ENHANCEMENT**: Improving existing functionality (performance, UX, features)
- **FEATURE**: Adding entirely new capabilities
- **REFACTOR**: Restructuring code without changing external behavior
- **INFRASTRUCTURE**: Changes to build, deploy, or development processes

**Complexity Assessment:**
- **TRIVIAL** (1-3 hours): Simple bug fixes, minor config changes, small UI tweaks
- **SIMPLE** (4-8 hours): Single-package enhancements, straightforward new endpoints
- **MODERATE** (1-3 days): Cross-package features, new integrations, significant UX changes
- **COMPLEX** (1+ weeks): New major features, architectural changes, multi-system integrations

→ If categorization unclear: ASK "Is this primarily: [A] fixing a bug, [B] enhancing existing feature, [C] adding new feature, [D] restructuring code, or [E] infrastructure change?"
✓ CHECKPOINT PASSED: Change categorized with complexity level determined

### 3. **IMPACT ANALYSIS CHECKPOINT**
Based on categorization, determine scope:

**Package Impact Analysis:**
- Identify affected packages from user description keywords
- Use package detection patterns from `AGENT_SELECTION_GUIDE.md`
- Assess cross-package integration requirements
- Determine if constitutional principles are affected

**Risk Assessment:**
- **HIGH RISK**: Security, data integrity, performance regression, breaking changes
- **MEDIUM RISK**: User experience, cross-package compatibility, new dependencies
- **LOW RISK**: Internal implementation, non-breaking enhancements, documentation

→ If package impact unclear: ASK "Which package is this primarily for: [A] dashboard (web UI), [B] docs-mcp-server (universal docs), [C] react-docs-mcp-server (React docs), [D] web-crawler (content ingestion), [E] shared (utilities/types), [F] multiple packages?"
✓ CHECKPOINT PASSED: Impact scope and risk level determined

### 4. **CLARIFICATION CHECKPOINT**
Proactively ask for clarification when requirements or scope are ambiguous:

**Primary Clarification Triggers** (ask for clarity):
- User intent or desired outcome unclear from description
- Multiple valid interpretations of the feature request exist
- Scope boundaries are ambiguous (what's included vs excluded)
- Success criteria cannot be clearly defined from input
- Feature priority or urgency is uncertain
- Target users or use cases are not specified
- Integration requirements with other systems unclear
- Performance, security, or compliance requirements undefined
- Dependencies on other features or systems uncertain

**Enhanced Clarification Triggers** (ask when applicable):
- Security/authentication requirements unclear
- Data storage/persistence requirements undefined
- Cross-package integration scope ambiguous
- Performance requirements for complex features
- User access patterns for new features
- Business rules or logic requirements undefined
- Error handling and edge case expectations unclear

**Clarification Format:**
- Maximum 3 questions total
- Each question offers 2-4 specific options when possible
- Include "Other (please specify)" when appropriate
- Ask open-ended questions when options aren't sufficient
- Focus on questions that clarify intent and scope

**Example Clarifications:**
```
1. What is the primary user goal for this feature?
   A) Improve existing workflow efficiency
   B) Enable entirely new capability
   C) Fix current functionality issues
   D) Other (please specify)

2. What defines success for this feature?
   A) Specific performance metrics (please specify)
   B) User satisfaction/usability improvements
   C) Business process improvements
   D) Technical debt reduction

3. Which systems should this integrate with?
   A) Only dashboard package
   B) Multiple packages (please specify which)
   C) External APIs/services (please specify)
   D) No integration required
```

→ If user description is clear and comprehensive: PROCEED without questions
→ If ambiguities exist: ASK clarifying questions before proceeding
→ If user provides unclear answers: ASK focused follow-up (counts toward limit)
✓ CHECKPOINT PASSED: Requirements clarified and ready for definition

### 5. **DEFINITION GENERATION CHECKPOINT**
Generate a concise, actionable feature definition:

**Output Structure** (adapt based on complexity):

```markdown
# Feature Definition: [CLEAR NAME]

## Classification
- **Type**: [BUGFIX|ENHANCEMENT|FEATURE|REFACTOR|INFRASTRUCTURE]
- **Complexity**: [TRIVIAL|SIMPLE|MODERATE|COMPLEX]
- **Risk Level**: [HIGH|MEDIUM|LOW]
- **Estimated Effort**: [time range]

## Intent
**User Goal**: [1-2 sentences describing what user wants to achieve]
**Success Criteria**: [2-3 measurable outcomes that define "done"]

## Scope
**Affected Packages**: [list of packages that will be modified]
**Integration Points**: [external systems, APIs, or cross-package interactions]

## Key Requirements
[Only list requirements that impact implementation decisions]
- REQ-001: [specific, testable requirement]
- REQ-002: [specific, testable requirement]
- [max 5 requirements for most features]

## Implementation Context
**Constraints**: [technical or business constraints that limit implementation options]
**Dependencies**: [what must exist or be completed first]
**Assumptions**: [what we're assuming is true or available]

## Next Steps
- [ ] **Assess**: Run `/sdlc-assess` to analyze impact and determine strategy
- [ ] **Strategize**: Run `/sdlc-strategize` to plan implementation approach
- [ ] **Execute**: Run `/sdlc-execute` to implement in managed chunks
```

**Definition Quality Gates:**
- Requirements are testable and specific
- Success criteria are measurable
- Scope is clearly bounded
- No implementation details included (what, not how)
- Complexity assessment matches estimated effort

→ If definition quality fails gates: REFINE definition until gates pass
✓ CHECKPOINT PASSED: Feature definition generated and validated

### 6. **WORKFLOW RECOMMENDATION CHECKPOINT**
Based on complexity and risk, recommend optimized next steps to minimize context usage:

**For TRIVIAL complexity (1-3 hours):**
- **SKIP** `/sdlc-assess` and `/sdlc-strategize` entirely
- **PROCEED DIRECTLY** to `/sdlc-execute` with definition.md only
- **Rationale**: Minimal codebase impact, straightforward implementation, low risk
- **Context Savings**: ~70% reduction (avoid 8,000 tokens from assessment + strategy files)
- **Recommendation**: "✅ TRIVIAL feature - proceed directly to `/sdlc-execute` (no assessment/strategy needed)"

**For SIMPLE complexity (4-8 hours):**
- **RUN** lightweight `/sdlc-assess` (complexity validation only, ~200 words)
- **SKIP** `/sdlc-strategize` - generate simple task list in execute phase
- **PROCEED** to `/sdlc-execute` with compressed planning (2-3 chunks max)
- **Rationale**: Single-package impact, clear patterns exist, moderate risk acceptable
- **Context Savings**: ~40% reduction (avoid 4,000 tokens from detailed strategy)
- **Recommendation**: "⚡ SIMPLE feature - run quick `/sdlc-assess` then `/sdlc-execute` with lightweight planning"

**For MODERATE complexity (1-3 days):**
- **FOLLOW** full SDLC workflow with compression enabled
- **RUN** `/sdlc-assess` → `/sdlc-strategize` (compressed mode) → `/sdlc-execute`
- **Compressed Strategy**: 3-5 chunks, condensed validation gates, minimal code examples
- **Rationale**: Cross-package changes, meaningful risk, benefits from detailed planning
- **Context Savings**: ~30% reduction through compressed validation gates and lazy-loading
- **Recommendation**: "📋 MODERATE feature - full workflow with compressed planning recommended"

**For COMPLEX complexity (1+ weeks):**
- **MANDATORY** full SDLC workflow with detailed planning
- **RUN** `/sdlc-assess` → `/sdlc-strategize` (full detail) → `/sdlc-execute`
- **Full Strategy**: 5-8+ chunks, comprehensive validation gates, detailed rollback plans
- **Rationale**: Architectural impact, high risk, requires thorough planning and validation
- **Context Usage**: Full verbosity justified for quality assurance
- **Recommendation**: "🚀 COMPLEX feature - full detailed workflow required"

**For HIGH risk (any complexity):**
- **MANDATORY** full workflow with enhanced validation gates
- **Additional Requirements**: Security review, performance testing, rollback procedures
- **Recommendation**: "🚨 HIGH RISK - full workflow with additional validation required"

**Context Optimization Summary:**
- TRIVIAL: Skip 2 phases → 70% context savings
- SIMPLE: Skip 1 phase → 40% context savings
- MODERATE: Compressed planning → 30% context savings
- COMPLEX: Full detail justified for risk management

✓ CHECKPOINT PASSED: Optimized workflow path recommended based on complexity

## Agent Usage Guidelines

**Primary Agent Selection:**
- **Feature Analysis**: mcpaas-feature-analyst (always)
- **Business Validation**: mcpaas-product-manager (when business impact unclear)
- **Technical Feasibility**: mcpaas-system-architect (when architectural impact suspected)

**Escalation Triggers:**
- Constitutional principle conflicts → mcpaas-system-architect
- Cross-package complexity → mcpaas-system-architect
- Business strategy questions → mcpaas-product-manager
- Package-specific technical details → relevant package specialist

## Output Format

**Brief User Output:**
```
✅ Feature Defined: [Feature Name]
📋 Type: [TYPE] | Complexity: [LEVEL] | Risk: [LEVEL] | Effort: [ESTIMATE]
📄 Full definition: specs/[###-feature-name]/definition.md
➡️ Next: [Recommended command - /sdlc-assess or /sdlc-execute]
```

**Detailed Documentation:**
- Save complete definition to `specs/[###-feature-name]/definition.md`
- Include all requirements, constraints, and implementation context
- Log classification reasoning and decision points

## Error Handling

**Common Error Scenarios:**
- Insufficient user input → Request specific missing information
- Conflicting requirements → Ask for priority/trade-off decision
- Constitutional violations → Flag immediately and request adjustment
- Unclear scope → Use package detection patterns to suggest boundaries

**Recovery Actions:**
- Save partial work to avoid losing progress
- Provide clear next steps for resolution
- Suggest alternative approaches when blocked

This command prioritizes speed and actionability over comprehensive documentation, ensuring teams can move quickly from idea to implementation while maintaining quality and architectural coherence.
