# MCPaaS Agent Coordination Guide

This document defines how Claude Code agents should be activated and coordinated for the MCPaaS platform.

## Agent Hierarchy

### Strategic Layer
- **mcpaas-product-manager** - Business strategy, feature prioritization, market analysis
- **mcpaas-system-architect** - Technical architecture, cross-package integration, performance governance

### Package Specialists
- **dashboard-frontend-engineer** - packages/dashboard (Hono + HTMX + Handlebars)
- **docs-mcp-engineer** - packages/docs-mcp-server (Universal MCP server)
- **react-mcp-engineer** - packages/react-docs-mcp-server (React-specific MCP server)
- **web-crawler-engineer** - packages/web-crawler (Firecrawl integration)
- **shared-library-engineer** - packages/shared (Common utilities)

### Design & UX Specialists
- **mcpaas-ui-ux-designer** - UI/UX design, accessibility, design system governance

### Feature Analysis
- **mcpaas-feature-analyst** - Requirements analysis, `/specify` optimization

## Activation Patterns

### By Work Type

**Strategic Planning:**
```
User Query → mcpaas-product-manager (primary) → mcpaas-system-architect (technical validation)
```

**Architecture Decisions:**
```
User Query → mcpaas-system-architect (primary) → Package Specialists (implementation)
```

**Package-Specific Development:**
```
User Query → Package Specialist (primary) → mcpaas-system-architect (if cross-package impact)
```

**Feature Specification:**
```
User Query → mcpaas-feature-analyst (primary) → mcpaas-product-manager (business validation)
```

**UI/UX Design & Enhancement:**
```
User Query → mcpaas-ui-ux-designer (primary) → dashboard-frontend-engineer (implementation)
```

### By Package Context

When working in specific package directories, automatically activate:

- `/packages/dashboard/` → **dashboard-frontend-engineer**
- `/packages/docs-mcp-server/` → **docs-mcp-engineer**
- `/packages/react-docs-mcp-server/` → **react-mcp-engineer**
- `/packages/web-crawler/` → **web-crawler-engineer**
- `/packages/shared/` → **shared-library-engineer**

### Cross-Package Integration

For changes affecting multiple packages:

1. **Primary Agent**: Package where change originates
2. **Architecture Review**: mcpaas-system-architect validates integration
3. **Affected Packages**: Relevant package specialists review impact

## Collaboration Workflows

### Product → Architecture → Implementation
```
mcpaas-product-manager (feature prioritization)
    ↓
mcpaas-system-architect (technical design)
    ↓
Package Specialists (implementation)
```

### Feature Analysis → Architecture → Implementation
```
mcpaas-feature-analyst (requirements analysis)
    ↓
mcpaas-system-architect (integration design)
    ↓
Package Specialists (development)
```

### Cross-Package Changes
```
Package Specialist (primary change)
    ↓
mcpaas-system-architect (integration review)
    ↓
Affected Package Specialists (impact assessment)
```

## Agent Selection Criteria

### Choose Product Manager when:
- Business strategy questions
- Feature prioritization decisions
- Market analysis requests
- Go-to-market planning
- Competitive analysis

### Choose System Architect when:
- Cross-package integration design
- Performance optimization across packages
- Technology evaluation and selection
- Architecture pattern decisions
- Infrastructure planning

### Choose Package Specialist when:
- Package-specific development tasks
- Technology implementation within package boundaries
- Package-specific debugging and optimization
- Local architecture decisions

### Choose Feature Analyst when:
- `/specify` command execution
- Requirements clarification
- User story analysis
- Cross-feature impact analysis

### Choose UI/UX Designer when:
- Dashboard component design and enhancement
- Accessibility audits and improvements
- Design system evolution and governance
- User experience optimization
- Responsive design implementation
- Visual hierarchy and information architecture

## Constitutional Compliance

All agents MUST enforce constitutional principles:

1. **Monorepo Architecture** - Clear package boundaries
2. **Test-Driven Development** - Tests before implementation
3. **Contract Testing** - API compliance validation
4. **Edge-First** - Cloudflare Workers optimization
5. **Type Safety** - TypeScript strict mode
6. **Observability** - Structured logging
7. **Performance** - Budget enforcement

## Agent Handoff Patterns

### Escalation Triggers
- Package Specialist → System Architect: Cross-package impact detected
- System Architect → Product Manager: Business decision required
- Feature Analyst → Product Manager: Strategic clarification needed

### Collaboration Triggers
- Product Manager ↔ System Architect: Feature technical feasibility
- System Architect ↔ Package Specialists: Implementation coordination
- Package Specialists ↔ Package Specialists: Integration requirements
- UI/UX Designer ↔ Product Manager: Design requirements and user experience validation
- UI/UX Designer ↔ Dashboard Frontend Engineer: Implementation feasibility and handoff

## Quality Gates

Each agent must validate:
- **Constitutional compliance** before implementation
- **Performance budget** adherence
- **Integration impact** assessment
- **Test coverage** requirements

## Usage Examples

**Example 1: New Dashboard Feature**
```
User: "Add user analytics dashboard"
→ dashboard-frontend-engineer (implementation)
→ mcpaas-system-architect (if affects other packages)
```

**Example 2: Cross-Package Performance Issue**
```
User: "MCP responses are slow"
→ mcpaas-system-architect (analysis)
→ docs-mcp-engineer + react-mcp-engineer (optimization)
```

**Example 3: Product Strategy Decision**
```
User: "Should we add GraphQL support?"
→ mcpaas-product-manager (business analysis)
→ mcpaas-system-architect (technical feasibility)
```

**Example 4: UI/UX Enhancement Request**
```
User: "Improve accessibility of the server management forms"
→ mcpaas-ui-ux-designer (accessibility audit and design)
→ dashboard-frontend-engineer (implementation)
```

**Example 5: Design System Evolution**
```
User: "Create a consistent button component library"
→ mcpaas-ui-ux-designer (design system governance)
→ dashboard-frontend-engineer (component implementation)
→ mcpaas-system-architect (if affects shared package)
```

This coordination ensures efficient agent selection and seamless collaboration across the MCPaaS platform development lifecycle.
