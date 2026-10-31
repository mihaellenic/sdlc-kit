<!--
SYNC IMPACT REPORT
Version: 0.1.0 → 1.0.0
Modified: Initial constitution creation from template
Added: All 7 core principles, Development Workflow, Quality Standards, Governance
Templates Status:
  ✅ plan-template.md - Updated Constitution Check section with all 7 principles
  ✅ spec-template.md - Validated alignment with requirements clarity principles
  ✅ tasks-template.md - Validated TDD enforcement in Phase 3.2
  ✅ agent-file-template.md - Generic template, no changes needed
Follow-up: None
-->

# MCP-as-a-Service Platform Constitution

## Core Principles

### I. Monorepo Architecture
The platform operates as a unified pnpm workspace with shared dependencies and coordinated versioning. Each component (docs-mcp-server, react-docs-mcp-server, web-crawler) must be independently deployable while sharing common code through the @mcpaas/shared package. No duplication of business logic across packages. Clear separation of concerns: servers handle MCP protocol, crawler handles content ingestion, shared package contains utilities and types.

**Rationale**: Enables independent deployment cycles while maintaining consistency. Shared package prevents drift and reduces maintenance burden across multiple MCP servers.

### II. Test-Driven Development (NON-NEGOTIABLE)
TDD is mandatory for all new features and bug fixes. Tests MUST be written first, reviewed, and MUST fail before implementation begins. Follow strict Red-Green-Refactor cycle:
1. Write failing test
2. Implement minimum code to pass
3. Refactor while keeping tests green

No exceptions. This applies to contract tests, integration tests, and unit tests.

**Rationale**: Recent commits show fix-heavy workflow (memory leaks, protocol compliance, production bugs). TDD prevents regression and catches issues before deployment. Non-negotiable because the platform serves AI systems that require reliability.

### III. Contract Testing for APIs
Every MCP tool endpoint, JSON-RPC method, and external API integration MUST have contract tests. Contract tests verify:
- Request/response schemas match specifications
- JSON-RPC 2.0 protocol compliance
- MCP protocol compliance
- Error response formats

Contract tests execute before integration tests. Breaking changes to contracts require version bumps.

**Rationale**: Platform exposes multiple MCP servers to AI clients. Schema violations break AI integrations silently. Recent fixes for JSON-RPC compliance show importance of early validation.

### IV. Edge-First Architecture
All deployable components target Cloudflare Workers runtime. Code MUST be compatible with Workers limitations:
- No Node.js-specific APIs (fs, process, etc.) in production code
- Maximum 1MB compressed bundle size per Worker
- Cold start < 200ms
- Use Workers KV, R2, D1, AutoRAG for persistence

Development servers may use Node.js, but production code MUST run on Workers.

**Rationale**: Platform promises global edge deployment. Workers limitations are hard constraints, not aspirational. Late discovery of incompatibility causes major refactoring.

### V. Type Safety and Protocol Compliance
TypeScript strict mode enabled across all packages. No `any` types without explicit justification. All MCP protocol types MUST match official @modelcontextprotocol/sdk definitions. JSON-RPC 2.0 compliance MUST be validated with automated tests.

**Rationale**: Type errors caught at compile time prevent runtime failures. MCP protocol strictness ensures compatibility with Claude, ChatGPT, and other AI clients. Recent JSON-RPC validation fixes show cost of late validation.

### VI. Observability and Debugging
All production code MUST include structured logging with correlation IDs. Every MCP tool call, JSON-RPC method, and external API request MUST be logged with:
- Request ID for tracing
- Timing information
- Input parameters (sanitized)
- Success/failure status
- Error details with stack traces

Text-based I/O ensures debuggability. Avoid binary protocols without human-readable fallback.

**Rationale**: Distributed edge deployment makes debugging difficult. Structured logs enable issue diagnosis without reproduction. Platform serves AI systems that require audit trails.

### VII. Performance Budgets
All MCP operations MUST meet performance targets:
- Search operations: < 500ms p95
- Tool execution: < 1000ms p95
- Cold start: < 200ms
- Memory: < 128MB per request

Performance tests run on every deployment. Violations block merge.

**Rationale**: AI assistants timeout on slow responses. Edge deployment requires efficient code. Users expect fast documentation search. Budget enforcement prevents performance drift.

## Development Workflow

### Branching and Commits
- Feature branches: `###-feature-name` format
- Commit message format: `type: description` (feat, fix, docs, refactor, test, chore)
- Pre-commit hooks MUST pass: lint, format, typecheck, test
- No force push to main branch

### Code Review Requirements
- All PRs require passing CI (tests, lint, typecheck, format)
- Contract tests MUST exist for new APIs
- Integration tests MUST exist for new features
- Performance tests MUST pass for affected operations
- Documentation updates MUST accompany API changes

### Release Process
- Semantic versioning: MAJOR.MINOR.PATCH
- MAJOR: Breaking changes to MCP tool contracts or APIs
- MINOR: New features, backward-compatible changes
- PATCH: Bug fixes, performance improvements, docs
- Changelog updated with every release

## Quality Standards

### Testing Requirements
1. **Contract Tests**: Every MCP tool, JSON-RPC method, external API
2. **Integration Tests**: Every user-facing feature, cross-service interaction
3. **Unit Tests**: Complex business logic, edge cases, error handling
4. **Performance Tests**: Critical path operations (search, tool execution)

Minimum coverage: 80% for new code. Tests MUST be maintainable and fast (< 30s total).

### Code Quality Gates
- TypeScript strict mode errors: 0
- ESLint errors: 0
- Format violations: 0
- Unused dependencies: 0
- Bundle size violations: 0
- Performance budget violations: 0

All gates enforced in CI. No manual overrides except with technical lead approval.

### Documentation Standards
- Every MCP tool MUST have usage examples
- Every public API MUST have JSDoc comments
- README files MUST be current with actual functionality
- Architecture decisions documented in ADR format
- Breaking changes documented in CHANGELOG

## Governance

### Constitutional Authority
This constitution supersedes conflicting documentation, conventions, or practices. When unclear, constitution takes precedence. Amendments require:
1. Documented rationale for change
2. Impact analysis on existing code
3. Migration plan for affected components
4. Approval from technical lead

### Version Control
**Version**: 1.0.0 | **Ratified**: 2025-09-30 | **Last Amended**: 2025-09-30

Version history:
- 1.0.0 (2025-09-30): Initial constitution ratified

### Compliance and Review
- All PRs MUST verify constitutional compliance
- Quarterly review of principles for relevance
- Violations tracked and remediated within one sprint
- New principles added only when pattern emerges across 3+ features

### Amendment Process
1. Propose amendment with rationale and impact analysis
2. Review against existing codebase for conflicts
3. Update all dependent templates (plan, spec, tasks)
4. Increment version per semantic versioning rules
5. Document in version history
6. Communicate to all contributors

For runtime development guidance, use CLAUDE.md which complements but does not override this constitution.
