# SDLC Commands Customization Checklist

Use this checklist to customize the SDLC commands for your project.

## Phase 1: Essential Customizations (Required)

### [ ] 1. Update Platform Context in All SDLC Commands

**Files to modify:** All 6 commands in `.claude/commands/sdlc-*.md`

**What to change:**
- Search for "MCPaaS Platform Context" section (typically lines 18-30)
- Replace "MCPaaS" with your project name
- Update package list and descriptions
- Update technology stack details

**Find & Replace Pattern:**
```bash
# In each sdlc-*.md file, replace:
MCPaaS → YOUR_PROJECT_NAME
packages/dashboard → packages/your-package-1
packages/docs-mcp-server → packages/your-package-2
# etc.
```

**Affected files:**
1. `.claude/commands/sdlc-define.md` (lines 18-30)
2. `.claude/commands/sdlc-assess.md` (lines 18-30)
3. `.claude/commands/sdlc-strategize.md` (lines 18-30)
4. `.claude/commands/sdlc-execute.md` (lines 8-14)
5. `.claude/commands/sdlc-verify.md` (lines 18-30)
6. `.claude/commands/sdlc-status.md` (lines 40-54)

### [ ] 2. Update Agent Names

**File to modify:** `.claude/commands/AGENT_SELECTION_GUIDE.md`

**What to change:**
- Lines 6-20: Update agent names in "Quick Agent Reference"
- Lines 23-308: Update all agent references throughout document
- Add/remove agents based on your team structure

**Your agents (fill in):**
```markdown
### Strategic Agents
- your-product-manager →
- your-system-architect →

### Package Specialist Agents
- your-frontend-engineer →
- your-backend-engineer →
- (add more as needed) →
```

**Tip:** Do a find-replace for these patterns:
- `mcpaas-product-manager` → `your-product-manager`
- `mcpaas-system-architect` → `your-system-architect`
- `mcpaas-feature-analyst` → `your-feature-analyst`
- `dashboard-frontend-engineer` → `your-frontend-engineer`
- `docs-mcp-engineer` → `your-backend-engineer`
- etc.

### [ ] 3. Update Constitutional Principles

**File to modify:** `.specify/memory/constitution.md`

**What to customize:**

**Principle I: Architecture** (lines 18-21)
- [ ] Update monorepo structure description
- [ ] List your actual packages
- [ ] Define your architecture principles

**Principle II: TDD** (lines 23-32)
- [ ] Keep as-is (highly recommended)
- [ ] OR adjust TDD requirements for your team

**Principle III: Contract Testing** (lines 34-42)
- [ ] Update API types (REST, GraphQL, gRPC, etc.)
- [ ] Define your contract testing strategy

**Principle IV: Edge-First / Deployment** (lines 44-54)
- [ ] If using Cloudflare Workers: keep as-is
- [ ] If using other platform: update deployment constraints
  - Example: "Lambda functions < 250MB, cold start < 3s"
  - Example: "Docker containers, k8s deployment"

**Principle V: Type Safety** (lines 56-59)
- [ ] Keep TypeScript strict mode (recommended)
- [ ] OR adjust to your type system

**Principle VI: Observability** (lines 61-70)
- [ ] Update logging requirements
- [ ] Define your monitoring stack

**Principle VII: Performance Budgets** (lines 72-80)
- [ ] Set your performance targets:
```markdown
- API requests: < Xms p95
- Database queries: < Yms p95
- Page load: < Zms p95
```

### [ ] 4. Update Templates

**Files to modify:** `.specify/templates/*.md`

#### [ ] spec-template.md
- Lines 1-20: Update project-specific sections
- Add any custom metadata fields

#### [ ] plan-template.md
- Lines 50-80: Update constitutional check references
- Align with your constitutional principles

#### [ ] tasks-template.md
- Lines 20-40: Adjust phase structure if needed
- Keep TDD enforcement (Phase 3.2 before 3.3)

## Phase 2: Optional Customizations

### [ ] 5. Complexity Thresholds

**File:** `.claude/commands/sdlc-define.md` (lines 62-67)

Adjust time estimates for complexity levels:
```markdown
- **TRIVIAL** (X hours): ...
- **SIMPLE** (Y hours): ...
- **MODERATE** (Z days): ...
- **COMPLEX** (W weeks): ...
```

### [ ] 6. Validation Gate Formats

**File:** `.claude/commands/sdlc-strategize.md` (lines 188-246)

Customize validation checklist format to match your team's preferences.

### [ ] 7. Test Categories

**File:** `.claude/commands/sdlc-verify.md` (lines 264-270)

Update test organization to match your project:
```markdown
- **Unit tests**: your/test/path/
- **Integration tests**: your/integration/path/
- **E2E tests**: your/e2e/path/
```

### [ ] 8. Agent Coordination Patterns

**File:** `.claude/agents/AGENT_COORDINATION.md`

Update to reflect your team's coordination style.

### [ ] 9. Workflow Templates

**Files:** `.claude/prompts/*.md`

Adapt product strategy and UI/UX workflow templates if using them.

## Phase 3: Project Integration

### [ ] 10. Update Project CLAUDE.md

Add reference to SDLC commands in your main `CLAUDE.md`:

```markdown
## SDLC Workflow Commands

This project uses intelligent SDLC workflow commands:

- `/sdlc-define` - Define features with smart clarification
- `/sdlc-assess` - Analyze codebase impact
- `/sdlc-strategize` - Plan implementation strategy
- `/sdlc-execute` - Execute chunk-by-chunk with TDD
- `/sdlc-verify` - Verify spec fulfillment
- `/sdlc-status` - View workflow status

See `.claude/commands/` for detailed documentation.
```

### [ ] 11. Create Specs Directory

```bash
mkdir -p specs
```

### [ ] 12. Configure Test Commands

Ensure these commands work in your project:
- `pnpm test` (or `npm test`, `yarn test`)
- `pnpm run test:integration` (optional)
- `pnpm run test:e2e` (optional)
- `pnpm lint`
- `pnpm typecheck`

Update references in `sdlc-execute.md` if using different commands.

## Phase 4: Validation

### [ ] 13. Test with Simple Feature

Run through a simple feature to validate setup:

```bash
/sdlc-define "Add health check endpoint"
# Should create specs/001-health-check/definition.md

/sdlc-execute
# Should work through implementation
```

### [ ] 14. Verify File Generation

Check that files are created correctly:
- [ ] `specs/NNN-feature-name/definition.md` created
- [ ] `specs/NNN-feature-name/execution.md` created
- [ ] Agent references work correctly
- [ ] No MCPaaS references in generated files

### [ ] 15. Review Generated Content

Ensure generated content references your project, not MCPaaS:
- [ ] Package names are correct
- [ ] Agent names are correct
- [ ] Constitutional principles are relevant
- [ ] Performance budgets are appropriate

## Quick Find & Replace Guide

Use your editor's find & replace across all files:

### Required Replacements

```
MCPaaS → YOUR_PROJECT_NAME
mcpaas → yourproject
packages/dashboard → packages/your-package-1
packages/docs-mcp-server → packages/your-package-2
packages/react-docs-mcp-server → packages/your-package-3
packages/web-crawler → packages/your-package-4
packages/shared → packages/your-shared

mcpaas-product-manager → your-product-manager
mcpaas-system-architect → your-system-architect
mcpaas-feature-analyst → your-feature-analyst
dashboard-frontend-engineer → your-frontend-engineer
```

### Technology-Specific Replacements

If not using these technologies, search and replace descriptions:

```
Hono + HTMX + Handlebars + Tailwind → Your frontend stack
JSON-RPC 2.0 + AutoRAG → Your backend stack
Firecrawl + Cloudflare Queue + R2 → Your worker/queue stack
Cloudflare Workers → Your deployment platform
```

## Completion Checklist

Before using in production:

- [ ] All 6 SDLC commands updated with project context
- [ ] Agent names customized throughout
- [ ] Constitutional principles adapted
- [ ] Templates reflect project structure
- [ ] Test commands validated
- [ ] Simple feature test successful
- [ ] No MCPaaS references remain
- [ ] Team understands workflow
- [ ] Documentation updated

## Common Pitfalls

1. **Forgetting to update all 6 SDLC commands** - Context section exists in each
2. **Leaving MCPaaS agent names** - Commands will reference non-existent agents
3. **Not adapting constitutional principles** - May reference irrelevant technologies
4. **Wrong test command names** - Update if not using pnpm
5. **Missing specs directory** - Commands expect `specs/` at project root

## Getting Help

If you encounter issues:
1. Check README.md for usage examples
2. Review AGENT_SELECTION_GUIDE.md for agent patterns
3. Verify constitutional principles are project-appropriate
4. Test with TRIVIAL complexity feature first

---

**Estimated Time:**
- Phase 1 (Essential): 1-2 hours
- Phase 2 (Optional): 30-60 minutes
- Phase 3 (Integration): 30 minutes
- Phase 4 (Validation): 15-30 minutes

**Total**: 2.5-4 hours for complete customization
