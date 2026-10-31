# Command Agent Selection Guide

This guide provides quick reference for which specialized Claude Code agents to use with each command in the MCPaaS platform.

## Quick Agent Reference

### Strategic Agents
- **mcpaas-product-manager** - Business strategy, feature prioritization, market analysis
- **mcpaas-system-architect** - Technical architecture, cross-package integration, performance governance

### Package Specialist Agents
- **dashboard-frontend-engineer** - packages/dashboard (Hono + HTMX + Handlebars)
- **docs-mcp-engineer** - packages/docs-mcp-server (Universal MCP server)
- **react-mcp-engineer** - packages/react-docs-mcp-server (React-specific MCP server)
- **web-crawler-engineer** - packages/web-crawler (Firecrawl integration)
- **shared-library-engineer** - packages/shared (Common utilities)

### Analysis Agent
- **mcpaas-feature-analyst** - Requirements analysis, specification generation

## Command-to-Agent Mapping

## SDLC Commands (Recommended)

### `/sdlc-define` - Feature Definition with Smart Clarification
```
PRIMARY: mcpaas-feature-analyst
SECONDARY: mcpaas-product-manager (business validation)
ESCALATION: mcpaas-system-architect (technical feasibility)
```
**Why**: Feature definition requires requirements analysis, business validation, and technical feasibility assessment.

### `/sdlc-assess` - Intelligent Impact Assessment
```
PRIMARY: mcpaas-system-architect
CONSULT: Package specialists based on affected packages
SELECTION: Dynamic based on package impact analysis
```
**Why**: Impact assessment requires architectural oversight and package-specific expertise consultation.

### `/sdlc-strategize` - Adaptive Implementation Planning
```
PRIMARY: mcpaas-system-architect
COORDINATION: Multiple package specialists for complex features
SCALE: Planning depth adapts to complexity (LIGHT → COMPREHENSIVE)
```
**Why**: Strategic planning requires architectural coordination and right-sized approach.

### `/sdlc-execute` - Chunk-by-Chunk Implementation
```
DYNAMIC SELECTION:
- Per-chunk agent assignment based on technology domain
- Automatic handoff between specialists as chunks change
- System architect for integration and architectural chunks
```
**Why**: Implementation benefits from specialized expertise applied contextually to each chunk.

## Legacy Commands (Deprecated - Migrate to SDLC)

### `/specify` - Feature Specification (→ `/sdlc-define`)
```
PRIMARY: mcpaas-feature-analyst
SECONDARY: mcpaas-product-manager (business validation)
```
**Migration**: Use `/sdlc-define` for smarter clarification and categorization.

### `/plan` - Implementation Planning (→ `/sdlc-strategize`)
```
PRIMARY: mcpaas-system-architect
SECONDARY: Package specialists (technical details)
```
**Migration**: Use `/sdlc-assess` + `/sdlc-strategize` for adaptive planning depth.

### `/tasks` - Task Generation (→ Built into `/sdlc-strategize`)
```
PRIMARY: mcpaas-system-architect
SECONDARY: Package specialists (package-specific tasks)
```
**Migration**: Task generation is now integrated into `/sdlc-strategize` as chunk breakdown.

### `/implement` - Code Implementation (→ `/sdlc-execute`)
```
SELECTION LOGIC:
- Single package → Use package specialist agent
- Cross-package → Use mcpaas-system-architect + package specialists
- Architecture changes → Use mcpaas-system-architect
```
**Migration**: Use `/sdlc-execute` for chunk-based implementation with better agent coordination.

## Context-Based Selection

### By Affected Packages (Analyze file paths and changes)
```
packages/dashboard/ files → dashboard-frontend-engineer
packages/docs-mcp-server/ files → docs-mcp-engineer
packages/react-docs-mcp-server/ files → react-mcp-engineer
packages/web-crawler/ files → web-crawler-engineer
packages/shared/ files → shared-library-engineer
```

### By Feature Scope
```
Single package feature → Package specialist
Cross-package feature → mcpaas-system-architect + specialists
Infrastructure change → mcpaas-system-architect
Business strategy → mcpaas-product-manager
```

### By Change Analysis (Examine requirements, not directory)
```
New feature specification → mcpaas-feature-analyst
Architecture decision → mcpaas-system-architect
Hono/HTMX/Handlebars changes → dashboard-frontend-engineer
MCP protocol/AutoRAG changes → docs-mcp-engineer
React-specific documentation → react-mcp-engineer
Firecrawl/queue/R2 storage → web-crawler-engineer
Shared types/utilities → shared-library-engineer
Multiple package changes → mcpaas-system-architect
```

### Change Detection Patterns
```
Keywords/Technologies to look for:

Dashboard: "Hono", "HTMX", "Handlebars", "Tailwind", "Storybook", "UI", "frontend", "dashboard", "authentication", "multi-tenant"

Docs MCP: "MCP", "JSON-RPC", "AutoRAG", "documentation search", "collections", "universal server", "protocol"

React MCP: "React", "hooks", "components", "React v19", "React-specific", "JSX", "useState", "useEffect"

Web Crawler: "Firecrawl", "crawl", "queue", "R2", "storage", "markdown", "scraping", "content extraction"

Shared: "types", "utilities", "common", "@mcpaas/shared", "constants", "configuration", "error handling"

Architecture: "cross-package", "integration", "performance", "architecture", "infrastructure", "deployment", "multiple packages"
```

## Agent Collaboration Patterns

### SDLC Feature Development Flow (Recommended)
```
/sdlc-define → mcpaas-feature-analyst
    ↓
/sdlc-assess → mcpaas-system-architect + consultants
    ↓
/sdlc-strategize → mcpaas-system-architect (or skip for TRIVIAL)
    ↓
/sdlc-execute → Dynamic per-chunk agent selection
```

### Legacy Feature Development Flow (Deprecated)
```
/specify → mcpaas-feature-analyst
    ↓
/plan → mcpaas-system-architect
    ↓
/tasks → mcpaas-system-architect
    ↓
/implement → Package specialists
```

### Cross-Package Integration
```
mcpaas-system-architect (coordination)
    ↓
Multiple package specialists (implementation)
    ↓
mcpaas-system-architect (integration validation)
```

### Product Strategy to Implementation
```
mcpaas-product-manager (business requirements)
    ↓
mcpaas-feature-analyst (specification)
    ↓
mcpaas-system-architect (technical planning)
    ↓
Package specialists (implementation)
```

## Best Practices

1. **Start with the right agent** - Use the primary agent specified for each command
2. **Escalate appropriately** - Package specialists should escalate to system architect for cross-package concerns
3. **Validate with business** - Technical decisions with business impact should involve product manager
4. **Maintain expertise boundaries** - Don't use package specialists for other packages' technologies
5. **Document agent decisions** - Note which agents were used and why in feature documentation

## Examples

### Example 1: Dashboard Analytics Feature
```
/specify "Add user analytics dashboard"
→ Use: mcpaas-feature-analyst

/plan (analytics dashboard)
→ Use: mcpaas-system-architect (may involve database changes)

/implement (analytics dashboard)
→ ANALYSIS: Keywords "dashboard", "analytics", "UI" detected
→ RESULT: Use dashboard-frontend-engineer (Hono/HTMX/Handlebars focus)
→ SECONDARY: web-crawler-engineer (if analytics need crawl data)
```

### Example 2: New MCP Tool
```
/specify "Add code generation MCP tool"
→ Use: mcpaas-feature-analyst

/plan (code generation tool)
→ Use: mcpaas-system-architect (affects multiple MCP servers)

/implement (code generation tool)
→ ANALYSIS: Keywords "MCP", "tool", "multiple servers" detected
→ RESULT: Use mcpaas-system-architect (cross-package coordination)
→ DELEGATE: docs-mcp-engineer AND react-mcp-engineer (specific implementations)
```

### Example 3: Performance Optimization
```
/specify "Optimize MCP response times across platform"
→ Use: mcpaas-feature-analyst

/plan (performance optimization)
→ Use: mcpaas-system-architect (cross-cutting concern)

/implement (performance fixes)
→ ANALYSIS: Keywords "performance", "across platform", "multiple packages" detected
→ RESULT: Use mcpaas-system-architect (coordinates all affected packages)
→ COORDINATE: All MCP server specialists for package-specific optimizations
```

### Example 4: Content Analysis Keywords
```
Feature: "Add React hook documentation search"
→ ANALYSIS: Keywords "React", "hook", "documentation" detected
→ RESULT: Use react-mcp-engineer (React-specific MCP server)

Feature: "Implement crawl job retry logic"
→ ANALYSIS: Keywords "crawl", "job", "queue", "retry" detected
→ RESULT: Use web-crawler-engineer (Firecrawl/queue specialist)

Feature: "Add shared error handling utilities"
→ ANALYSIS: Keywords "shared", "utilities", "error handling" detected
→ RESULT: Use shared-library-engineer (common utilities specialist)
```

This guide ensures efficient agent utilization and maintains clear expertise boundaries throughout the development process.

## SDLC Workflow Examples

### Example A: Trivial Bug Fix (DIRECT path)
```
/sdlc-define "Fix typo in error message"
→ mcpaas-feature-analyst: Categorizes as TRIVIAL/BUGFIX/LOW_RISK
→ Recommends: Skip /sdlc-assess and /sdlc-strategize, go direct to /sdlc-execute

/sdlc-execute
→ dashboard-frontend-engineer: Single chunk implementation with basic validation
```

### Example B: Simple Feature (LIGHT planning)
```
/sdlc-define "Add search filter to dashboard"
→ mcpaas-feature-analyst: Categorizes as SIMPLE/FEATURE/MEDIUM_RISK

/sdlc-assess
→ mcpaas-system-architect: Confirms single package impact, recommends dashboard-frontend-engineer

/sdlc-execute (skips strategize for SIMPLE)
→ dashboard-frontend-engineer: 2-3 chunks with standard validation gates
```

### Example C: Complex Cross-Package Feature (COMPREHENSIVE planning)
```
/sdlc-define "Add real-time collaboration features"
→ mcpaas-feature-analyst: Categorizes as COMPLEX/FEATURE/HIGH_RISK

/sdlc-assess
→ mcpaas-system-architect: Identifies cross-package impact, multiple specialists needed

/sdlc-strategize
→ mcpaas-system-architect: Creates comprehensive strategy with 8+ chunks, coordination plan

/sdlc-execute
→ Chunk 1-2: shared-library-engineer (shared types and utilities)
→ Chunk 3-4: docs-mcp-engineer (real-time MCP protocol extensions)
→ Chunk 5-6: dashboard-frontend-engineer (UI components)
→ Chunk 7-8: mcpaas-system-architect (integration and testing)
```

### Example D: Performance Optimization (STRATEGIC approach)
```
/sdlc-define "Optimize MCP response times platform-wide"
→ mcpaas-feature-analyst: Categorizes as MODERATE/ENHANCEMENT/HIGH_RISK

/sdlc-assess
→ mcpaas-system-architect: Cross-cutting performance impact, all MCP specialists needed

/sdlc-strategize
→ mcpaas-system-architect: Detailed planning with performance benchmarking strategy

/sdlc-execute
→ mcpaas-system-architect: Coordinates all MCP specialists for performance chunks
→ Performance validation gates throughout implementation
```

## SDLC Agent Selection Decision Tree

```
1. What's the complexity? (from /sdlc-define)
   TRIVIAL → Skip assess/strategize, direct to execute with single specialist
   SIMPLE → Light assess, skip strategize, execute with primary specialist
   MODERATE+ → Full assess + strategize + coordinated execute

2. What's the package impact? (from /sdlc-assess)
   Single package → Use package specialist
   Cross-package → Use system architect + specialists
   Architecture change → Use system architect throughout

3. What's the risk level? (from /sdlc-assess)
   LOW → Minimal coordination, single specialist autonomy
   MEDIUM → Standard coordination, architect reviews integration
   HIGH → Full coordination, architect manages entire process
```
