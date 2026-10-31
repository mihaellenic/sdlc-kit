---
description: MVP and SDLC workflow status. Defaults to interactive mode - select MVP status or feature-by-feature analysis
---

**AGENT SELECTION**: For substantial workflow analysis, use `/AGENT_SELECTION_GUIDE` command to determine the optimal agent. Use specialized agents when:
- Multi-feature status analysis required
- Complex resource allocation decisions needed
- Cross-package dependency analysis required

**Primary agents**: **mcpaas-system-architect** (workflow analysis), package specialists for technical status details

The user input to you can be provided directly by the agent or as a command argument - you **MUST** consider it before proceeding with the prompt (if not empty).

User input:

$ARGUMENTS

## MODE SELECTION

This command supports three analysis modes:

1. **MVP Status Mode** - Analyze overall MVP implementation progress
   - Reads `MVP_QUICKSTART.md` and `docs/MVP_STATUS.md` as source of truth
   - Tracks what's working, what's missing, and critical blockers
   - Provides next steps based on current MVP phase
   - Semi-automated update suggestions for MVP documentation

2. **Feature Scan Mode** - Analyze individual feature workflows
   - Scans `specs/` directory for SDLC workflow files
   - Tracks progress for each feature (definition → assessment → strategy → execution)
   - Identifies bottlenecks and provides recommendations
   - Multi-feature dependency analysis

3. **Recent Changes Mode** - Focus on features changed in last 7 days
   - Scans for recently modified specs and execution files
   - Quick status check on active development
   - Highlights completion trends and blockers

**Default Behavior**: If no specific mode is requested in $ARGUMENTS, the command will **interactively ask** which mode you want.

## MCPaaS Platform Context

MCPaaS is a **monorepo** with 5 packages running on Cloudflare Workers:

- **packages/dashboard** - Multi-tenant web UI (Hono + HTMX + Handlebars + Tailwind CSS)
- **packages/docs-mcp-server** - Universal documentation MCP server (JSON-RPC 2.0 + AutoRAG)
- **packages/react-docs-mcp-server** - React v19 specialized MCP server
- **packages/web-crawler** - Serverless web crawler (Firecrawl + Cloudflare Queue + R2)
- **packages/shared** - Common utilities, types, and configurations

**Command Scope**:
- **Use ROOT commands** (.claude/commands/sdlc-*) for **multi-package** workflow analysis and resource coordination
- **Use PACKAGE-LOCAL commands** (packages/*/​.claude/commands/sdlc-*) for **single-package** workflow status

**INTELLIGENT SDLC WORKFLOW STATUS ANALYSIS**

## Core Philosophy

This command provides comprehensive SDLC workflow status analysis that:
- **Analyzes all active workflows** or focuses on specific features when targeted
- **Identifies workflow bottlenecks** and health issues before they become critical
- **Provides contextual recommendations** based on current state and complexity
- **Tracks progress against estimates** and suggests timeline adjustments
- **Coordinates multi-feature dependencies** and resource allocation

## Execution Flow

### 0. **MODE SELECTION CHECKPOINT**

**Purpose**: Determine which analysis mode to run based on user input or interactive selection.

**Process**:

1. **Check $ARGUMENTS for explicit mode request:**
   - If argument contains "mvp" (case-insensitive) → Jump to **MVP STATUS MODE** (section 1.5)
   - If argument contains specific feature ID (e.g., "037") → Jump to **TARGETED STATUS** (current section 1)
   - If argument is empty or "all" → Continue to interactive selection

2. **Interactive Mode Selection** (if no explicit mode detected):
   Use `AskUserQuestion` tool to prompt:

   **Question**: "Which status analysis would you like to see?"
   **Header**: "Status Mode"
   **Options**:
   - **MVP Status** - "View overall MVP implementation progress, what's working, and critical gaps"
   - **Feature Scan** - "Analyze individual feature workflows in specs/ directory"
   - **Recent Changes** - "Focus on features changed in last 7 days"

3. **Route to appropriate section:**
   - MVP Status → Jump to section 1.5 (MVP STATUS MODE CHECKPOINT)
   - Feature Scan → Continue to section 1 (SCOPE DETERMINATION CHECKPOINT)
   - Recent Changes → Apply 7-day filter, then continue to section 1

### 1. **SCOPE DETERMINATION CHECKPOINT**
Determine analysis scope from user input and project state:

**Analysis Modes:**

**GLOBAL STATUS** (no arguments or "all"):
- Scan entire `specs/` directory for SDLC workflows
- Provide comprehensive multi-feature dashboard
- Identify cross-feature dependencies and conflicts
- Suggest overall resource allocation and prioritization

**TARGETED STATUS** (specific feature argument):
- Focus on single feature: `specs/[###-feature-name]/`
- Provide detailed workflow health analysis
- Deep-dive into chunk-level progress and issues
- Suggest feature-specific recovery or acceleration options

**RECENT STATUS** (argument: "recent" or "latest"):
- Focus on most recently modified workflows (last 7 days)
- Identify recently stalled or completed workflows
- Suggest follow-up actions for completed features

→ If argument provided but feature not found: ERROR "Feature '[name]' not found in specs directory"
→ If no workflows found: INFO "No active SDLC workflows detected"
✓ CHECKPOINT PASSED: Analysis scope determined

### 1.5. **MVP STATUS MODE CHECKPOINT**

**Purpose**: Analyze overall MVP implementation status using authoritative MVP documentation as source of truth.

**When to Execute**: Only when user selected "MVP Status" mode in section 0, or explicitly requested "mvp" in $ARGUMENTS.

**Process**:

1. **Read MVP Documentation Sources:**

   **Primary Source**: `MVP_QUICKSTART.md` (repo root)
   - Extract: Current State → What's Working (✅) and What's Missing (❌)
   - Extract: Next Actions → Immediate priorities
   - Extract: Quick Links → Referenced detailed documentation

   **Detailed Source**: `docs/MVP_STATUS.md`
   - Extract: Executive Summary → Overall completion percentage
   - Extract: Completed Features → Which specs are done (with verification)
   - Extract: Critical Gap → What's blocking MVP completion
   - Extract: Missing Implementation → Phase breakdown with effort estimates
   - Extract: Critical Research Questions → Unknowns that need resolution
   - Extract: Success Criteria → 6-point checklist with completion status

2. **Verify Current Status Against Specs:**

   For each completed feature mentioned in MVP docs:
   - Read corresponding `specs/[###-feature-name]/execution.md`
   - Verify chunk completion status matches MVP documentation
   - Check last modified date to detect stale information
   - Flag mismatches between execution.md and MVP docs

3. **Identify Recent Progress:**

   - Scan `specs/` directory for execution.md files modified in last 7 days
   - Check if newly completed specs are reflected in MVP_STATUS.md
   - Calculate updated completion percentage if new specs finished
   - Detect if critical gap has been addressed by recent work

4. **Present MVP Status Report:**

   **Format**:
   ```markdown
   ## 🎯 MVP Implementation Status

   **Completion**: [X]% ([Y]/[Z] user journey steps complete)
   **Last Updated**: [Date from MVP_STATUS.md]

   ### ✅ What's Working
   [List from MVP_QUICKSTART.md]

   ### ❌ Critical Gap
   [Description from MVP_STATUS.md with impact]

   ### 📋 Next Actions
   [Prioritized list from MVP_QUICKSTART.md]

   ### 🔍 Critical Research Questions
   [List unknowns that block implementation]

   ### 📊 Detailed Phase Breakdown
   [Link to docs/MVP_STATUS.md for effort estimates]
   ```

5. **MVP Update Check** (Semi-Automated):

   **Check 1**: New spec completions not in MVP docs
   - If execution.md shows 100% complete and modified in last 7 days
   - AND not listed in MVP_STATUS.md "Completed Features"
   - → Suggest: "Spec [###-name] completed but not in MVP_STATUS.md. Add to completed features?"

   **Check 2**: Stale completion percentage
   - If more specs completed than MVP_STATUS.md success criteria checklist shows
   - → Suggest: "Success criteria may be outdated. Update completion from [X]% to [Y]%?"

   **Check 3**: Mismatched status between execution.md and MVP docs
   - If execution.md shows STALLED but MVP docs say complete
   - OR if execution.md shows complete but MVP docs say missing
   - → Suggest: "Status mismatch detected. Reconcile MVP_STATUS.md with execution.md?"

   **For each suggestion:**
   - Use `AskUserQuestion` to confirm update
   - If approved, provide exact Edit tool instructions for MVP_QUICKSTART.md
   - After edits, re-run this checkpoint to verify changes

✓ CHECKPOINT PASSED: MVP status analyzed and reported from authoritative sources

**Exit Condition**: After presenting MVP status report, STOP execution. Do not continue to section 2 (workflow discovery) as MVP mode is complete.

### 2. **WORKFLOW DISCOVERY CHECKPOINT**
Scan target scope and catalog all workflow states:

**Workflow State Detection:**

**File-based State Mapping:**
```markdown
NOT_STARTED: definition.md missing
DEFINED: definition.md exists, no assessment.md
ASSESSED: assessment.md exists, no strategy.md
STRATEGIZED: strategy.md exists, no execution.md or execution incomplete
IN_PROGRESS: execution.md exists with active chunks
COMPLETED: execution.md shows all chunks complete
STALLED: execution.md shows no progress >72 hours
ERROR: conflicting or corrupted workflow files
```

**Legacy Format Detection:**
- Check for legacy `spec.md` files without SDLC structure
- Identify partial migrations from legacy to SDLC format
- Flag workflows that may benefit from SDLC conversion

**Workflow Health Indicators:**
```markdown
HEALTHY: ✅ Files consistent, progress on track, no blocked chunks
WARNING: ⚠️  Minor issues, slight delays, or clarifications needed
CRITICAL: 🚨 Blocked chunks, validation failures, or scope conflicts
ABANDONED: ❌ No activity >14 days, incomplete state
```

✓ CHECKPOINT PASSED: Workflow states catalogued and health assessed

### 3. **PROGRESS ANALYSIS CHECKPOINT**
For each workflow, analyze detailed progress and performance:

**Execution Progress Analysis:**
- Parse `execution.md` for chunk completion status
- Calculate progress percentages and velocity metrics
- Identify current active chunk and assigned agent
- Track validation gate pass/fail patterns
- Monitor rollback frequency and root causes

**Timeline Analysis:**
- Compare actual vs estimated effort from definition/assessment
- Calculate burn rate and projected completion dates
- Identify schedule risks and acceleration opportunities
- Track scope changes that impacted timeline

**Quality Metrics Analysis:**
- Validation gate success rates by chunk and overall
- Technical debt introduced vs resolved
- Test coverage achievements vs strategy requirements
- Constitutional compliance tracking

**Agent Coordination Analysis:**
- Track agent handoff efficiency and issues
- Identify expertise mismatches or coordination gaps
- Monitor specialist utilization and availability
- Assess escalation patterns to system architect

✓ CHECKPOINT PASSED: Detailed progress analysis complete

### 4. **DEPENDENCY ANALYSIS CHECKPOINT**
Analyze cross-feature dependencies and resource conflicts:

**Cross-Feature Dependencies:**
- Identify features that depend on shared components
- Map package-level conflicts between concurrent workflows
- Detect agent resource conflicts and bottlenecks
- Assess constitutional principle compliance across features

**Resource Contention Analysis:**
- Multiple features modifying same packages simultaneously
- Agent assignment conflicts and expertise over-allocation
- Build system impacts from concurrent implementations
- Testing resource and environment conflicts

**Integration Impact Assessment:**
- Features affecting shared APIs or interfaces
- Database migration dependencies and conflicts
- Deployment pipeline impacts from multiple features
- Performance budget impacts from concurrent changes

✓ CHECKPOINT PASSED: Dependencies and conflicts identified

### 5. **INTELLIGENT RECOMMENDATION ENGINE**
Generate contextual, actionable recommendations based on analysis:

**State-Based Recommendations:**

**For NOT_STARTED workflows:**
- "Run `/sdlc-define` to establish feature requirements"
- Priority assessment vs other workflows
- Resource allocation recommendations

**For DEFINED workflows:**
- "Consider `/sdlc-assess` for complexity validation" (if SIMPLE+)
- "Skip to `/sdlc-execute` for trivial features" (if TRIVIAL)
- Optimal timing based on agent availability

**For ASSESSED workflows:**
- "Proceed to `/sdlc-strategize`" (if MODERATE+ complexity)
- "Skip strategy and proceed to `/sdlc-execute`" (if DIRECT recommended)
- Agent assignment confirmation and availability

**For STRATEGIZED workflows:**
- "Begin implementation with `/sdlc-execute`"
- Starting chunk confirmation and prerequisites
- Agent handoff preparation if needed

**For IN_PROGRESS workflows:**
- Next chunk readiness and prerequisites
- Validation issue resolution guidance
- Parallel chunk opportunity identification
- Agent coordination improvements

**For STALLED workflows:**
- Root cause analysis and recovery options
- Agent reassignment recommendations
- Scope reduction or deferral options
- Escalation to system architect suggestions

**For COMPLETED workflows:**
- Post-implementation validation suggestions
- Documentation and handoff completeness
- Success metrics verification
- Archive and cleanup recommendations

**Optimization Recommendations:**
- Workflow simplification opportunities (over-planned simple features)
- Agent reallocation for better expertise matching
- Parallel execution opportunities within and across features
- Resource constraint resolution suggestions

✓ CHECKPOINT PASSED: Contextual recommendations generated

### 6. **CLARIFICATION CHECKPOINT**
Ask for clarification when workflow analysis reveals ambiguous decisions:

**Workflow Decision Triggers**:
- Multiple competing priorities requiring user preference (which feature to focus on)
- Resource allocation decisions when agents are overloaded
- Conflicting recommendations for stalled workflows (pivot vs persist)
- Unclear intervention approaches for critical issues
- Ambiguous scope or timeline adjustments needed
- Priority reordering when dependencies conflict
- Agent reassignment decisions requiring user input

**Resource Management Triggers**:
- Agent workload rebalancing when multiple options exist
- Infrastructure resource contention requiring priority decisions
- Timeline vs quality trade-offs for multiple features
- Risk tolerance decisions for concurrent implementations
- Scope reduction choices for over-committed features

**Clarification Format**:
```
1. Which features should be prioritized when resources are limited?
   A) Focus on [Feature A] (rationale: ___)
   B) Focus on [Feature B] (rationale: ___)
   C) Balance resources equally
   D) Reassign agents to optimize (please specify preferences)

2. How should we handle the stalled workflow [###-feature]?
   A) Continue with current approach (add more time/resources)
   B) Pivot to simpler implementation (reduce scope)
   C) Pause and reassess (conduct technical review)
   D) Abort and defer (focus resources elsewhere)

3. Agent [agent-name] is overallocated. What's your preference?
   A) Redistribute their chunks to other agents
   B) Extend timelines to reduce pressure
   C) Bring in additional specialist support
   D) Prioritize only critical chunks
```

→ If status analysis provides clear recommendations: PROCEED without questions
→ If critical decisions need user input: ASK clarifying questions
→ If resource conflicts require prioritization: REQUEST user guidance
✓ CHECKPOINT PASSED: Workflow decisions clarified

### 7. **STATUS DASHBOARD GENERATION CHECKPOINT**
Generate comprehensive, actionable status dashboard:

**Dashboard Structure:**

```markdown
# SDLC Workflow Status Dashboard
Generated: [timestamp]
Analysis Scope: [GLOBAL|TARGETED|RECENT]

## Executive Summary
**Active Workflows**: [count] features in progress
**Health Status**: [X] healthy, [Y] warning, [Z] critical
**Resource Utilization**: [agent workload summary]
**Projected Completion**: [timeline summary]

## Workflow Status Overview

### 🚀 In Progress ([count])
| Feature | Complexity | Progress | Health | Next Action | ETA |
|---------|------------|----------|--------|-------------|-----|
| [###-feature-name] | [SIMPLE] | 3/5 chunks | ✅ Healthy | Execute Chunk 4 | 2 days |
| [###-another-feat] | [MODERATE] | 1/7 chunks | ⚠️  Warning | Resolve validation | 5 days |

### ⏳ Ready to Start ([count])
| Feature | Complexity | Recommended Action | Priority | Assigned Agent |
|---------|------------|-------------------|----------|----------------|
| [###-pending-feat] | [TRIVIAL] | `/sdlc-execute` (skip strategy) | HIGH | dashboard-frontend-engineer |

### 🔍 Needs Assessment ([count])
| Feature | Status | Recommended Action | Urgency |
|---------|--------|-------------------|---------|
| [###-undefined] | DEFINED | `/sdlc-assess` | MEDIUM |

### 🚨 Critical Issues ([count])
| Feature | Issue | Impact | Recommended Recovery |
|---------|--------|--------|---------------------|
| [###-blocked] | Validation failures | HIGH | Rollback to Chunk 2, reassign agent |

### ✅ Recently Completed ([count])
| Feature | Completed | Success Criteria | Follow-up |
|---------|-----------|------------------|-----------|
| [###-done-feat] | 2 hours ago | ✅ All met | Archive workflow |

## Resource Analysis

### Agent Workload
- **dashboard-frontend-engineer**: 2 active chunks, 1 queued
- **docs-mcp-engineer**: 0 active, available
- **mcpaas-system-architect**: Coordinating 3 complex workflows

### Bottlenecks Identified
1. **Agent Overallocation**: dashboard-frontend-engineer at capacity
2. **Dependency Conflict**: Features #028 and #031 both modify shared auth
3. **Resource Contention**: Multiple features require staging environment

## Priority Recommendations

### Immediate Actions (Next 24 Hours)
1. 🚨 **[###-critical-feat]**: Resolve blocking validation failure
2. ⚡ **[###-quick-win]**: Complete final chunk (2 hours remaining)
3. 🔄 **[###-handoff-feat]**: Agent handoff from docs-mcp to dashboard engineer

### Strategic Actions (This Week)
1. **Resource Rebalancing**: Redistribute chunks to available agents
2. **Workflow Optimization**: Convert over-planned SIMPLE features to DIRECT
3. **Dependency Resolution**: Coordinate shared component modifications

### Planning Actions (Next Sprint)
1. **Capacity Planning**: [X] features ready for next sprint start
2. **Architecture Review**: Complex features need architect consultation
3. **Legacy Migration**: [Y] legacy workflows should migrate to SDLC

## Health Metrics

**Overall Velocity**: [X] chunks/week (vs [Y] target)
**Validation Success Rate**: [X]% (vs 90% target)
**Agent Handoff Efficiency**: [X]% smooth transitions
**Timeline Accuracy**: [X]% features complete within estimate

## Export Options
- Save detailed report: `specs/_reports/sdlc-status-[timestamp].md`
- Update project tracking: [integration with project management]
- Generate exec summary: Brief version for leadership
```

✓ CHECKPOINT PASSED: Status dashboard generated

### 7. **ACTIONABLE OUTPUT GENERATION CHECKPOINT**
Format output for immediate action and decision-making:

**Output Customization by Scope:**

**GLOBAL VIEW**: Multi-feature dashboard with resource optimization focus
**TARGETED VIEW**: Single-feature deep-dive with specific recovery guidance
**RECENT VIEW**: Activity-based summary with follow-up recommendations

**Interactive Elements:**
- Clear next commands to run (`/sdlc-execute`, `/sdlc-assess`, etc.)
- Specific agent assignments and handoff instructions
- Priority-ordered action items with time estimates
- Risk assessment and mitigation options

**Integration Actions:**
- Update workflow tracking files with status timestamps
- Generate alerts for critical issues requiring immediate attention
- Suggest calendar blocks for agent coordination meetings
- Recommend infrastructure or process improvements

✓ CHECKPOINT PASSED: Actionable output ready for user

## Advanced Features

### **Multi-Feature Coordination**
- Identify optimal sequencing of multiple features
- Suggest resource pooling for shared components
- Coordinate agent schedules for maximum efficiency
- Balance risk across concurrent implementations

### **Predictive Analytics**
- Forecast completion dates based on current velocity
- Predict likely validation failures based on patterns
- Identify features at risk of scope creep
- Suggest preventive interventions for workflow health

### **Quality Assurance Integration**
- Validate constitutional principle compliance across workflows
- Check test coverage alignment with risk assessment
- Monitor technical debt trends across features
- Assess architectural consistency between implementations

### **Continuous Improvement**
- Track workflow efficiency metrics over time
- Identify recurring bottlenecks and systemic issues
- Suggest process improvements based on data patterns
- Generate retrospective insights for team learning

## Error Handling and Edge Cases

**Missing or Corrupted Files:**
- Graceful degradation with partial information
- Clear guidance for file recovery or regeneration
- Option to rebuild workflow state from available information

**Legacy Format Compatibility:**
- Read legacy `spec.md` files and translate to SDLC concepts
- Suggest migration paths from legacy to SDLC format
- Maintain backward compatibility during transition

**Conflicting States:**
- Detect and report state inconsistencies
- Suggest resolution approaches for conflicting information
- Escalate complex conflicts to system architect

**Performance Considerations:**
- Efficient scanning of large specs directories
- Cached analysis for frequently accessed workflows
- Incremental updates for live workflow monitoring

## Output Format

**Brief User Output (Default):**
```
📋 SDLC Status: [X] active, [Y] ready, [Z] blocked
⚠️ Urgent: [Critical action items]
💼 Resources: [Agent workload summary]
📄 Full dashboard: Use argument 'detailed' or check specs/_reports/
➡️ Next: [Top priority recommendation]
```

**Detailed Dashboard (with 'detailed' argument):**
- Full multi-feature status tables
- Resource allocation analysis
- Timeline projections and health metrics

**Documentation:**
- Save comprehensive reports to `specs/_reports/sdlc-status-[timestamp].md`
- Include executive summary for stakeholder updates
- Generate alerts for critical issues

## Quality Gates

**Analysis Quality Validation:**
- Status assessment accuracy verified against actual files
- Recommendations align with complexity and risk levels
- Agent assignments respect expertise domains
- Timeline estimates based on realistic velocity data
- Health indicators correlate with actual workflow state

This command serves as the "mission control" for SDLC workflows, providing the visibility and guidance needed to maintain multiple concurrent development efforts efficiently and effectively.
