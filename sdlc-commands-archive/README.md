# SDLC Commands Package

This package contains the complete SDLC (Software Development Lifecycle) workflow commands system extracted from the MCPaaS project. These commands provide an intelligent, adaptive workflow for feature development from definition through execution.

## Overview

The SDLC commands system provides:
- **Intelligent feature definition** with dynamic clarification
- **Impact assessment** that adapts to complexity
- **Adaptive planning** that scales from simple to complex
- **Chunk-based execution** with test regression detection
- **Automated verification** and status tracking

## Package Contents

### Core SDLC Commands (6 commands)
Located in `.claude/commands/`:

1. **sdlc-define.md** - Feature definition with smart clarification
   - Categorizes changes (BUGFIX, ENHANCEMENT, FEATURE, REFACTOR, INFRASTRUCTURE)
   - Assesses complexity (TRIVIAL, SIMPLE, MODERATE, COMPLEX)
   - Provides workflow recommendations based on complexity

2. **sdlc-assess.md** - Intelligent impact assessment
   - Analyzes codebase impact
   - Validates complexity estimates
   - Assigns specialized agents
   - Recommends implementation approach

3. **sdlc-strategize.md** - Adaptive implementation planning
   - Scales planning depth to match complexity
   - Creates chunk breakdown with validation gates
   - Defines agent coordination strategy
   - Plans risk mitigation

4. **sdlc-execute.md** - Chunk-by-chunk implementation
   - Executes all chunks in continuous sequence
   - Establishes test baseline before starting
   - Auto-detects and fixes test regressions
   - Uses specialized agents per chunk
   - Autonomous decision-making with minimal pauses

5. **sdlc-verify.md** - Spec verification
   - Validates task completion
   - Verifies code implementation
   - Confirms test coverage
   - Checks acceptance criteria

6. **sdlc-status.md** - Workflow status analysis
   - Analyzes active workflows
   - Identifies bottlenecks
   - Provides contextual recommendations
   - Tracks progress against estimates

### Supporting Files

**Agent Selection & Coordination:**
- `.claude/commands/AGENT_SELECTION_GUIDE.md` - Agent selection patterns
- `.claude/agents/AGENT_COORDINATION.md` - Multi-agent coordination patterns

**Constitutional Principles:**
- `.claude/commands/constitution.md` - Quick reference
- `.specify/memory/constitution.md` - Detailed principles (TDD, type safety, performance budgets, etc.)

**Templates:**
- `.specify/templates/spec-template.md` - Feature specification
- `.specify/templates/plan-template.md` - Implementation plan
- `.specify/templates/tasks-template.md` - Task breakdown
- `.specify/templates/learnings-template.md` - Post-implementation learnings
- `.specify/templates/agent-file-template.md` - Agent documentation

**Workflow Templates:**
- `.claude/prompts/product-strategy-templates.md` - Product management workflows
- `.claude/prompts/ui-ux-workflow-templates.md` - UI/UX design workflows
- `.claude/prompts/specify-enhancement.md` - Specification enhancement

## Installation

### 1. Copy Files to Your Project

```bash
# From this directory, copy to your project root
cp -r .claude /path/to/your/project/
cp -r .specify /path/to/your/project/
```

### 2. Customize for Your Project

#### Required Customizations

**A. Update Platform Context (in all SDLC commands)**

Search for "MCPaaS Platform Context" sections and update:
- Package names and descriptions
- Technology stack details
- Directory structure

**Example from sdlc-define.md (lines 18-26):**
```markdown
## YOUR_PROJECT_NAME Context

YOUR_PROJECT_NAME is a **monorepo** with N packages:

- **packages/your-package-1** - Description
- **packages/your-package-2** - Description
- ...
```

**B. Update Agent Names (in AGENT_SELECTION_GUIDE.md)**

Replace MCPaaS-specific agents with your project's agents:
- `mcpaas-product-manager` → `your-product-manager`
- `mcpaas-system-architect` → `your-system-architect`
- `dashboard-frontend-engineer` → `your-frontend-engineer`
- etc.

**C. Update Constitutional Principles (.specify/memory/constitution.md)**

Adapt the 7 core principles to your project:
1. Monorepo Architecture (or your architecture pattern)
2. Test-Driven Development (customize TDD requirements)
3. Contract Testing for APIs (adapt to your API strategy)
4. Edge-First Architecture (or your deployment target)
5. Type Safety and Protocol Compliance
6. Observability and Debugging
7. Performance Budgets (set your own budgets)

**D. Update Templates**

Customize these templates in `.specify/templates/`:
- `spec-template.md` - Add your project-specific sections
- `plan-template.md` - Adjust constitutional checks
- `tasks-template.md` - Modify phase structure if needed

#### Optional Customizations

**E. Agent Coordination Patterns**

Edit `.claude/agents/AGENT_COORDINATION.md` to match your team structure.

**F. Workflow Templates**

Adapt `.claude/prompts/` templates to your product/UX workflows.

### 3. Create Specs Directory

```bash
mkdir -p specs
```

The SDLC commands expect a `specs/` directory at project root for feature specifications.

## Usage

### Basic Workflow

#### 1. Define a Feature
```
/sdlc-define "Add user authentication with OAuth"
```
- Creates `specs/NNN-feature-name/definition.md`
- Categorizes complexity and risk
- Recommends next steps

#### 2. Assess Impact (for SIMPLE+ complexity)
```
/sdlc-assess
```
- Analyzes codebase impact
- Validates complexity
- Assigns agents
- Creates `specs/NNN-feature-name/assessment.md`

#### 3. Plan Strategy (for MODERATE+ complexity)
```
/sdlc-strategize
```
- Creates implementation chunks
- Defines validation gates
- Plans agent coordination
- Creates `specs/NNN-feature-name/strategy.md`

#### 4. Execute Implementation
```
/sdlc-execute
```
- Implements chunk-by-chunk
- Auto-fixes test regressions
- Tracks progress
- Creates `specs/NNN-feature-name/execution.md`

#### 5. Verify Completion
```
/sdlc-verify
```
- Validates tasks completed
- Confirms code implemented
- Checks test coverage
- Verifies acceptance criteria

#### 6. Check Status
```
/sdlc-status
```
- View overall workflow status
- Identify bottlenecks
- Get recommendations

### Workflow Shortcuts

**For TRIVIAL features:**
```
/sdlc-define → /sdlc-execute
(skip assess and strategize)
```

**For SIMPLE features:**
```
/sdlc-define → /sdlc-assess → /sdlc-execute
(skip strategize)
```

**For MODERATE+ features:**
```
/sdlc-define → /sdlc-assess → /sdlc-strategize → /sdlc-execute
(full workflow)
```

## Key Features

### Context Optimization
- **TRIVIAL**: Skip 2 phases → 70% context savings
- **SIMPLE**: Skip 1 phase → 40% context savings
- **MODERATE**: Compressed planning → 30% context savings
- **COMPLEX**: Full detail justified for risk management

### Test Baseline & Regression Detection
- Establishes comprehensive test baseline before starting
- Compares all test runs against baseline
- Auto-detects new test failures (regressions)
- Auto-fixes test regressions when possible
- Ignores pre-existing test failures

### Autonomous Execution
- Proceeds with implementation using best judgment
- Only pauses for truly blocking issues
- Documents decisions when proceeding with uncertainty
- Clear escalation path for critical issues

### Specialized Agent Usage
- Dynamic per-chunk agent assignment
- Automatic handoff between specialists
- Clear expertise boundaries
- Coordinated multi-agent workflows

## File Organization

After using SDLC commands, your `specs/` directory will look like:

```
specs/
├── 001-feature-name/
│   ├── definition.md       # From /sdlc-define
│   ├── assessment.md       # From /sdlc-assess (optional)
│   ├── strategy.md         # From /sdlc-strategize (optional)
│   ├── execution.md        # From /sdlc-execute
│   ├── baseline-test-results.json  # Test baseline snapshot
│   └── final-test-results.json     # Final test comparison
├── 002-another-feature/
│   └── ...
└── _reports/               # Status reports from /sdlc-status
    └── sdlc-status-[timestamp].md
```

## Customization Points

### 1. Complexity Thresholds

Edit in `sdlc-define.md` (lines 63-66):
```markdown
**Complexity Assessment:**
- **TRIVIAL** (1-3 hours): ...
- **SIMPLE** (4-8 hours): ...
- **MODERATE** (1-3 days): ...
- **COMPLEX** (1+ weeks): ...
```

### 2. Validation Gates

Edit in `sdlc-strategize.md` (lines 188-246) to customize validation formats.

### 3. Performance Budgets

Edit in `.specify/memory/constitution.md` (lines 72-80):
```markdown
### VII. Performance Budgets
All operations MUST meet performance targets:
- Your operation: < Xms p95
- Another operation: < Yms p95
```

### 4. Agent Specializations

Edit `AGENT_SELECTION_GUIDE.md` to define your agent types and their expertise areas.

### 5. Test Categories

Edit in `sdlc-verify.md` (lines 264-270) to match your test organization.

## Dependencies

### Required
- Claude Code CLI (or compatible AI assistant)
- Git repository
- Test framework (commands expect `pnpm test`, `pnpm run test:integration`, etc.)
- TypeScript (for type checking validation)

### Optional
- Linter (`pnpm lint`)
- Formatter
- Pre-commit hooks

## Migration from Legacy Commands

If your project has existing `/specify`, `/plan`, `/tasks`, `/implement` commands:

1. Review `AGENT_SELECTION_GUIDE.md` section "Legacy Commands (Deprecated)"
2. Use SDLC equivalents:
   - `/specify` → `/sdlc-define`
   - `/analyze` → `/sdlc-assess`
   - `/plan` + `/tasks` → `/sdlc-strategize`
   - `/implement` → `/sdlc-execute`

3. Benefits of migration:
   - Context-optimized workflow (30-70% savings)
   - Test baseline and regression detection
   - Autonomous execution with fewer pauses
   - Better agent coordination
   - Comprehensive status tracking

## Troubleshooting

### Commands not appearing
- Ensure files are in `.claude/commands/` directory
- Check file permissions (should be readable)
- Restart Claude Code CLI if needed

### Wrong package references
- Search for "MCPaaS", "mcpaas", "dashboard", "docs-mcp-server", etc.
- Replace with your project's package names

### Agent selection errors
- Update `AGENT_SELECTION_GUIDE.md` with your actual agents
- Verify agent names match your Claude Code agent configuration

### Template validation errors
- Review `.specify/templates/` files
- Ensure constitutional principles match your project

## Support

For questions or issues:
1. Review command documentation in `.claude/commands/`
2. Check templates in `.specify/templates/`
3. Consult `AGENT_SELECTION_GUIDE.md` for agent usage
4. Review constitutional principles for quality standards

## Version

**Extracted from**: MCPaaS Project
**Date**: November 2025
**SDLC Version**: 2.0 (Context-Optimized)

## License

These commands were developed for the MCPaaS project. Adapt and use according to your project's license requirements.

---

**Quick Start Checklist:**
- [ ] Copy `.claude/` and `.specify/` directories to your project
- [ ] Update "MCPaaS Platform Context" in all 6 SDLC commands
- [ ] Customize agent names in `AGENT_SELECTION_GUIDE.md`
- [ ] Adapt constitutional principles in `.specify/memory/constitution.md`
- [ ] Create `specs/` directory in project root
- [ ] Test with a simple feature: `/sdlc-define "Add health check endpoint"`
- [ ] Review generated files in `specs/001-feature-name/`
