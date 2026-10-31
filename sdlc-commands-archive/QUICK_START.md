# SDLC Commands - Quick Start Guide

Get started with SDLC commands in 15 minutes.

## Step 1: Install (2 minutes)

### Extract Package
```bash
# In your project root
tar -xzf sdlc-commands-package.tar.gz

# This creates:
# - .claude/commands/     (SDLC commands)
# - .claude/agents/       (Agent patterns)
# - .claude/prompts/      (Workflow templates)
# - .specify/memory/      (Constitutional principles)
# - .specify/templates/   (Document templates)
```

### Create Specs Directory
```bash
mkdir -p specs
```

## Step 2: Customize (10 minutes)

### A. Update Platform Context (Required)

Edit these 6 files - search for "MCPaaS Platform Context":
1. `.claude/commands/sdlc-define.md`
2. `.claude/commands/sdlc-assess.md`
3. `.claude/commands/sdlc-strategize.md`
4. `.claude/commands/sdlc-execute.md`
5. `.claude/commands/sdlc-verify.md`
6. `.claude/commands/sdlc-status.md`

**Find this section (~line 18-30):**
```markdown
## MCPaaS Platform Context

MCPaaS is a **monorepo** with 5 packages running on Cloudflare Workers:

- **packages/dashboard** - Multi-tenant web UI (Hono + HTMX + Handlebars + Tailwind CSS)
- **packages/docs-mcp-server** - Universal documentation MCP server (JSON-RPC 2.0 + AutoRAG)
...
```

**Replace with:**
```markdown
## YOUR_PROJECT_NAME Context

YOUR_PROJECT_NAME is a **[monorepo/microservices/etc]** with N packages:

- **packages/your-package-1** - Description
- **packages/your-package-2** - Description
...
```

### B. Update Agent Names (Required)

Edit `.claude/commands/AGENT_SELECTION_GUIDE.md`:

**Find & Replace:**
- `mcpaas-product-manager` → `your-product-manager`
- `mcpaas-system-architect` → `your-system-architect`
- `mcpaas-feature-analyst` → `your-feature-analyst`
- `dashboard-frontend-engineer` → `your-frontend-engineer`
- `docs-mcp-engineer` → `your-backend-engineer`
- (add more as needed)

### C. Quick Constitutional Update (Optional but Recommended)

Edit `.specify/memory/constitution.md`:

**Update Principle IV (line 44-54)** - Deployment target:
```markdown
### IV. Edge-First Architecture  →  ### IV. Your Deployment Architecture
All deployable components target Cloudflare Workers runtime.
→ Update to your platform (AWS Lambda, Docker, etc.)
```

**Update Principle VII (line 72-80)** - Performance budgets:
```markdown
All MCP operations MUST meet performance targets:
- Search operations: < 500ms p95
→ Update to your requirements
```

## Step 3: Test (3 minutes)

### Run First Feature
```bash
# In Claude Code CLI
/sdlc-define "Add health check endpoint"
```

**Expected output:**
```
✅ Feature Defined: health-check-endpoint
📋 Type: FEATURE | Complexity: TRIVIAL | Risk: LOW | Effort: 1-2 hours
📄 Full definition: specs/001-health-check-endpoint/definition.md
➡️ Next: /sdlc-execute (skip assess/strategy for TRIVIAL)
```

### Verify File Created
```bash
ls -la specs/001-health-check-endpoint/
# Should show: definition.md
```

### Run Implementation (if you want to test fully)
```bash
/sdlc-execute
```

**Expected flow:**
1. Creates test baseline
2. Implements in chunks
3. Auto-fixes test regressions
4. Creates execution.md

## Quick Command Reference

```bash
# Full workflow (for MODERATE+ complexity)
/sdlc-define "Feature description"    # Define and categorize
/sdlc-assess                          # Analyze impact
/sdlc-strategize                      # Plan chunks
/sdlc-execute                         # Implement
/sdlc-verify                          # Verify completion
/sdlc-status                          # Check status

# Short workflow (for SIMPLE features)
/sdlc-define "Feature description"
/sdlc-assess
/sdlc-execute                         # Skip strategize

# Shortest workflow (for TRIVIAL features)
/sdlc-define "Feature description"
/sdlc-execute                         # Skip assess & strategize
```

## Common First-Time Issues

### "Agent not found"
- **Cause**: Didn't update agent names in AGENT_SELECTION_GUIDE.md
- **Fix**: Search/replace MCPaaS agent names with your agents

### "Wrong package references"
- **Cause**: Didn't update platform context in SDLC commands
- **Fix**: Update "MCPaaS Platform Context" section in all 6 commands

### "Test commands not working"
- **Cause**: Commands expect `pnpm test`
- **Fix**: Update test command references in sdlc-execute.md (search for "pnpm test")

### "Constitutional violations"
- **Cause**: Constitutional principles reference wrong tech stack
- **Fix**: Update .specify/memory/constitution.md Principle IV and VII

## Files You Must Customize

✅ Required (10 min):
- [ ] All 6 `.claude/commands/sdlc-*.md` - Platform context
- [ ] `.claude/commands/AGENT_SELECTION_GUIDE.md` - Agent names

⚠️ Recommended (5 min):
- [ ] `.specify/memory/constitution.md` - Principles IV & VII

🔧 Optional:
- [ ] Templates in `.specify/templates/` - Add custom sections

## Next Steps

After successful test:
1. Review full README.md for complete documentation
2. Follow CUSTOMIZATION_CHECKLIST.md for thorough setup
3. Read FILE_MANIFEST.md to understand all components
4. Try a real feature with `/sdlc-define "Your actual feature"`

## Key Features to Try

1. **Test Baseline** - Run `/sdlc-execute`, see baseline-test-results.json
2. **Auto-fix Tests** - Make breaking changes, watch auto-fix in action
3. **Autonomous Execution** - Notice how it proceeds without constant pauses
4. **Context Optimization** - Compare TRIVIAL vs COMPLEX feature contexts
5. **Status Analysis** - Run `/sdlc-status` to see workflow overview

## Documentation Map

- **Start here**: QUICK_START.md (this file)
- **Full guide**: README.md (complete documentation)
- **Customization**: CUSTOMIZATION_CHECKLIST.md (detailed steps)
- **File list**: FILE_MANIFEST.md (all files explained)
- **Agent guide**: .claude/commands/AGENT_SELECTION_GUIDE.md
- **Principles**: .specify/memory/constitution.md

## Support

Stuck? Check in this order:
1. CUSTOMIZATION_CHECKLIST.md - Common issues
2. README.md Troubleshooting section
3. Command documentation in `.claude/commands/sdlc-*.md`

---

**Estimated time to working state: 15 minutes**
- Install: 2 min
- Customize: 10 min
- Test: 3 min

**Ready to go deeper?** → Read README.md
