# SDLC Commands Package - File Manifest

## Package Information

**Package Name**: SDLC Commands Package
**Version**: 2.0 (Context-Optimized)
**Source**: MCPaaS Project
**Date**: November 2025
**Total Files**: 20
**Compressed Size**: ~73 KB

## Directory Structure

```
sdlc-commands-export/
├── README.md                          # Main documentation
├── CUSTOMIZATION_CHECKLIST.md         # Step-by-step customization guide
├── FILE_MANIFEST.md                   # This file
├── .claude/
│   ├── commands/                      # SDLC slash commands
│   │   ├── sdlc-define.md            # Feature definition (13 KB)
│   │   ├── sdlc-assess.md            # Impact assessment (14 KB)
│   │   ├── sdlc-strategize.md        # Implementation planning (17 KB)
│   │   ├── sdlc-execute.md           # Chunk-by-chunk execution (30 KB)
│   │   ├── sdlc-verify.md            # Verification & testing (21 KB)
│   │   ├── sdlc-status.md            # Status analysis (23 KB)
│   │   ├── AGENT_SELECTION_GUIDE.md  # Agent selection patterns (14 KB)
│   │   └── constitution.md           # Quick reference principles
│   ├── agents/
│   │   └── AGENT_COORDINATION.md     # Multi-agent coordination
│   └── prompts/
│       ├── product-strategy-templates.md     # Product workflows
│       ├── ui-ux-workflow-templates.md       # UI/UX workflows
│       └── specify-enhancement.md            # Spec enhancement
└── .specify/
    ├── memory/
    │   └── constitution.md            # Detailed constitutional principles (7 KB)
    └── templates/
        ├── spec-template.md           # Feature specification template
        ├── plan-template.md           # Implementation plan template
        ├── tasks-template.md          # Task breakdown template
        ├── learnings-template.md      # Post-implementation learnings
        └── agent-file-template.md     # Agent documentation template
```

## File Categories

### Core Commands (6 files)
Critical for SDLC workflow operation.

| File | Size | Purpose | Customization Required |
|------|------|---------|------------------------|
| sdlc-define.md | 13 KB | Feature definition with smart clarification | Yes - Platform context |
| sdlc-assess.md | 14 KB | Impact assessment and complexity validation | Yes - Platform context |
| sdlc-strategize.md | 17 KB | Adaptive implementation planning | Yes - Platform context |
| sdlc-execute.md | 30 KB | Continuous chunk-by-chunk execution | Yes - Platform context, agents |
| sdlc-verify.md | 21 KB | Spec verification and testing | Yes - Platform context |
| sdlc-status.md | 23 KB | Workflow status analysis | Yes - Platform context |

### Configuration Files (3 files)
Define system behavior and principles.

| File | Size | Purpose | Customization Required |
|------|------|---------|------------------------|
| AGENT_SELECTION_GUIDE.md | 14 KB | Agent selection patterns and mappings | Yes - Agent names |
| .claude/commands/constitution.md | Small | Quick reference principles | Optional |
| .specify/memory/constitution.md | 7 KB | Detailed 7 principles with rationale | Yes - Adapt to your stack |

### Templates (5 files)
Structure for generated documents.

| File | Purpose | Customization Required |
|------|---------|------------------------|
| spec-template.md | Feature specification structure | Optional |
| plan-template.md | Implementation plan structure | Optional |
| tasks-template.md | Task breakdown structure | Optional |
| learnings-template.md | Post-implementation learnings | Optional |
| agent-file-template.md | Agent documentation structure | Optional |

### Supporting Files (3 files)
Additional workflow patterns.

| File | Purpose | Customization Required |
|------|---------|------------------------|
| AGENT_COORDINATION.md | Multi-agent coordination patterns | Optional |
| product-strategy-templates.md | Product management workflows | Optional |
| ui-ux-workflow-templates.md | UI/UX design workflows | Optional |
| specify-enhancement.md | Specification enhancement prompts | Optional |

### Documentation (3 files)
Setup and usage guides.

| File | Purpose |
|------|---------|
| README.md | Complete setup and usage documentation |
| CUSTOMIZATION_CHECKLIST.md | Step-by-step customization guide |
| FILE_MANIFEST.md | This file - package contents overview |

## File Dependencies

### Command Dependencies
Each SDLC command references:
- Platform context (must customize)
- AGENT_SELECTION_GUIDE.md (agent selection)
- Constitutional principles (.specify/memory/constitution.md)
- Templates (.specify/templates/*.md for structure)

### Workflow Dependencies
```
sdlc-define → generates: definition.md (from spec-template.md)
    ↓
sdlc-assess → generates: assessment.md (references agents)
    ↓
sdlc-strategize → generates: strategy.md (from plan-template.md)
    ↓
sdlc-execute → generates: execution.md, baseline-test-results.json
    ↓
sdlc-verify → reads: all above files + runs tests
    ↓
sdlc-status → reads: all workflow files, analyzes state
```

## Customization Priority

### Must Customize (Break functionality if not done)
1. **Platform Context** in all 6 SDLC commands
   - Package names and descriptions
   - Technology stack references
2. **Agent Names** in AGENT_SELECTION_GUIDE.md
   - Replace all MCPaaS agent names
3. **Constitutional Principles** basics
   - Architecture type
   - Deployment target
   - Performance budgets

### Should Customize (Important for quality)
4. **Constitutional Principles** details
   - All 7 principles adapted to your stack
5. **Templates** metadata
   - Project-specific sections in templates
6. **Test Commands**
   - Verify test command names match your setup

### Optional Customization
7. **Complexity Thresholds** in sdlc-define.md
8. **Validation Gate Formats** in sdlc-strategize.md
9. **Agent Coordination Patterns**
10. **Workflow Templates** (product/UX)

## Installation Quick Reference

```bash
# 1. Extract package
tar -xzf sdlc-commands-package.tar.gz -C /path/to/your/project/

# 2. Customize (follow CUSTOMIZATION_CHECKLIST.md)
# - Update platform context in all 6 commands
# - Update agent names in AGENT_SELECTION_GUIDE.md
# - Adapt constitutional principles

# 3. Create specs directory
mkdir -p /path/to/your/project/specs

# 4. Test with simple feature
# In Claude Code: /sdlc-define "Add health check endpoint"
```

## Verification Checklist

After installation, verify these files exist:
- [ ] `.claude/commands/sdlc-define.md`
- [ ] `.claude/commands/sdlc-assess.md`
- [ ] `.claude/commands/sdlc-strategize.md`
- [ ] `.claude/commands/sdlc-execute.md`
- [ ] `.claude/commands/sdlc-verify.md`
- [ ] `.claude/commands/sdlc-status.md`
- [ ] `.claude/commands/AGENT_SELECTION_GUIDE.md`
- [ ] `.specify/memory/constitution.md`
- [ ] `.specify/templates/` (5 template files)
- [ ] `specs/` (directory created)

## Size Breakdown

| Category | Files | Size |
|----------|-------|------|
| Core Commands | 6 | ~118 KB |
| Configuration | 3 | ~22 KB |
| Templates | 5 | ~15 KB |
| Supporting | 3 | ~35 KB |
| Documentation | 3 | ~45 KB |
| **Total** | **20** | **~235 KB** (73 KB compressed) |

## Version History

- **2.0** (November 2025) - Context-optimized SDLC workflow
  - Added test baseline and regression detection
  - Autonomous execution with minimal pauses
  - Complexity-adaptive planning (TRIVIAL → COMPLEX)
  - 30-70% context savings through lazy loading

- **1.0** (October 2025) - Initial SDLC workflow
  - Basic define → assess → strategize → execute flow
  - Agent coordination patterns
  - Constitutional principles enforcement

## Support Files Location

| Need | File |
|------|------|
| Setup instructions | README.md |
| Customization guide | CUSTOMIZATION_CHECKLIST.md |
| File listing | FILE_MANIFEST.md (this file) |
| Agent patterns | .claude/commands/AGENT_SELECTION_GUIDE.md |
| Quality standards | .specify/memory/constitution.md |
| Command usage | Each .claude/commands/sdlc-*.md (internal docs) |

## External Dependencies

These commands expect your project to have:
- Git repository
- Test framework (pnpm/npm/yarn test)
- TypeScript with type checking
- Linter (optional but recommended)
- Claude Code CLI or compatible AI assistant

## License

Extracted from MCPaaS project. Use according to your project's license requirements.

---

**Package Integrity**
- Total files: 20
- Compressed archive: sdlc-commands-package.tar.gz (73 KB)
- Extraction creates: `.claude/` and `.specify/` directories
- Safe to extract: No overwrites without confirmation
