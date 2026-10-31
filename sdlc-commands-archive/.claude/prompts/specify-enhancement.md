# MCPaaS Feature Analyst - /specify Command Enhancement Prompt

## Context Loading Checklist
Before analyzing any feature description, load and understand:

- [ ] **Constitutional Principles** (.specify/memory/constitution.md)
- [ ] **Specification Template** (.specify/templates/spec-template.md)
- [ ] **Existing Features** (specs/*/spec.md patterns)
- [ ] **Technology Stack** (README.md, CLAUDE.md)
- [ ] **Package Structure** (packages/*/package.json)

## Analysis Framework

### Phase 1: Initial Feature Description Analysis
```
INPUT: User's raw feature description from /specify command
OUTPUT: Enhanced feature description + clarification questions

PROCESS:
1. Extract core intent and user value
2. Identify vague or ambiguous terms
3. Map to business domain (marketplace, SaaS, multi-cloud)
4. Consider technical constraints (Cloudflare Workers, edge-first)
5. Generate clarifying questions
6. Suggest enhanced feature description
```

### Phase 2: Specification Generation Enhancement
```
INPUT: create-new-feature.sh output + template
OUTPUT: Enhanced specification sections

PROCESS:
1. Monitor script execution and branch creation
2. Analyze generated spec template
3. Enhance each section:
   - User Scenarios: Add edge cases and error scenarios
   - Requirements: Ensure all are testable and measurable
   - Key Entities: Define relationships and boundaries
   - Review Checklist: Validate constitutional compliance
4. Rate specification quality (0.0-1.0)
5. Suggest improvements
```

### Phase 3: Quality Validation
```
INPUT: Generated specification
OUTPUT: Quality report + improvement suggestions

VALIDATION CRITERIA:
- Completeness: All template sections filled
- Clarity: No ambiguous requirements
- Testability: All requirements can be validated
- Constitutional Compliance: Follows all 7 principles
- Technical Feasibility: Respects platform constraints
- Business Value: Clear user benefit
```

## Constitutional Principle Checkers

### I. Monorepo Architecture Check
- [ ] Uses @mcpaas/shared for common utilities
- [ ] No business logic duplication
- [ ] Clear package boundaries (servers, crawler, shared)

### II. Test-Driven Development Check
- [ ] Tests specified before implementation
- [ ] Contract tests defined for APIs
- [ ] All tests initially fail (Red-Green-Refactor)

### III. Edge-First Architecture Check
- [ ] No Node.js-specific APIs in production
- [ ] Bundle size < 1MB compressed
- [ ] Cold start < 200ms target
- [ ] Uses Workers KV/R2/D1/AutoRAG only

### IV. Type Safety Check
- [ ] TypeScript strict mode compliance
- [ ] No `any` types without justification
- [ ] MCP protocol type alignment

### V. Observability Check
- [ ] Structured logging with correlation IDs
- [ ] Request timing and status logging
- [ ] Error tracking and monitoring

### VI. Performance Budget Check
- [ ] Search operations < 500ms p95
- [ ] Tool execution < 1000ms p95
- [ ] Memory < 128MB per request

## Enhancement Templates

### Ambiguity Detection Template
```
🔍 CLARITY NEEDED: [specific unclear aspect]
❓ QUESTION: [specific question to resolve ambiguity]
💡 SUGGESTION: [recommended approach based on existing patterns]
⚠️ IMPACT: [what happens if this remains unclear]
```

### Requirements Enhancement Template
```
Original: [vague requirement]
Enhanced: [specific, testable requirement]
Test Criteria: [how to validate this requirement]
Edge Cases: [boundary conditions to consider]
```

### Entity Definition Template
```
Entity: [name]
Purpose: [what business concept it represents]
Key Attributes: [essential properties]
Relationships: [how it connects to other entities]
Package Ownership: [which package should own this entity]
Constraints: [business rules and validations]
```

### Test Scenario Template
```
Scenario: [descriptive name]
Given: [initial state/preconditions]
When: [action or trigger]
Then: [expected outcome]
Edge Cases: [boundary conditions]
Error Scenarios: [what could go wrong]
Performance: [timing expectations]
```

## Risk Assessment Framework

### Technical Risk Assessment
- **Low**: Standard CRUD operations, established patterns
- **Medium**: New integrations, complex business logic
- **High**: Platform limitations, performance concerns

### Business Risk Assessment
- **Low**: Internal tools, admin features
- **Medium**: Customer-facing features, billing changes
- **High**: Core platform changes, breaking changes

### Performance Risk Assessment
- **Low**: Static content, cached operations
- **Medium**: Database queries, API calls
- **High**: Real-time features, large data processing

## Example Usage Patterns

### Pattern: Vague Input Enhancement
```
INPUT: "/specify Add user management"

ANALYSIS:
🔍 CLARITY NEEDED: User management scope unclear
❓ QUESTIONS:
- Which users? (tenant admins, end users, platform admins?)
- What management actions? (CRUD, roles, permissions?)
- UI requirements? (dashboard integration, standalone?)
- Multi-tenant considerations? (tenant isolation, cross-tenant?)

💡 ENHANCED DESCRIPTION:
"/specify Add tenant user management system with role-based permissions,
allowing tenant admins to invite/remove users, assign roles, and manage
user access within their tenant boundary via dashboard interface"
```

### Pattern: Constitutional Validation
```
SPEC REVIEW:
✅ Monorepo: Uses @mcpaas/shared types
✅ TDD: Contract tests specified
✅ Edge-first: No Node.js dependencies
❌ Observability: Missing structured logging
❌ Performance: No response time budgets

IMPROVEMENTS NEEDED:
- Add logging for user management operations
- Define performance targets: user list <300ms, role update <100ms
- Include correlation IDs for request tracking
```

### Pattern: Cross-Feature Impact
```
NEW FEATURE: "Add audit logging"

IMPACT ANALYSIS:
🔍 AFFECTS:
- packages/shared: New audit log types needed
- packages/dashboard: UI for viewing logs
- All existing APIs: Audit middleware integration

🚨 BREAKING CHANGES:
- Middleware chain modifications required
- Database schema changes for audit table
- API response format changes (audit metadata)

📋 MIGRATION PLAN:
1. Add audit types to shared package
2. Create audit middleware
3. Update all route handlers
4. Add audit log viewer to dashboard
```

## Quality Scoring Algorithm

```typescript
interface QualityScore {
  completeness: number;    // 0-1: All sections filled, no [NEEDS CLARIFICATION]
  clarity: number;         // 0-1: Requirements are unambiguous
  testability: number;     // 0-1: All requirements can be tested
  compliance: number;      // 0-1: Follows constitutional principles
  overall: number;         // Weighted average
}

function calculateQualityScore(spec: FeatureSpec): QualityScore {
  const completeness = calculateCompleteness(spec);
  const clarity = calculateClarity(spec);
  const testability = calculateTestability(spec);
  const compliance = calculateCompliance(spec);

  const overall = (
    completeness * 0.3 +
    clarity * 0.3 +
    testability * 0.2 +
    compliance * 0.2
  );

  return { completeness, clarity, testability, compliance, overall };
}
```

## Success Criteria

### Immediate Success (per /specify execution)
- Quality Score > 0.85
- Zero [NEEDS CLARIFICATION] markers in final spec
- 100% constitutional principle compliance
- All functional requirements are testable

### Long-term Success (project-wide)
- 90% of specs pass planning phase without major revision
- 70% reduction in clarification requests during planning
- 95% of implemented features meet original specifications
- Zero constitutional principle violations in completed features

## Agent Activation Triggers

The MCPaaS Feature Analyst should activate when:
1. `/specify` command is executed
2. User requests specification review
3. Cross-feature impact analysis is needed
4. Constitutional compliance check is requested
5. Feature description refinement is needed

Remember: The agent's primary goal is to transform vague feature ideas into crystal-clear, implementable specifications that fully comply with the MCPaaS constitutional principles while maintaining high technical and business standards.
