# MCPaaS UI/UX Designer Workflow Templates

This document provides standardized workflow templates for common UI/UX design and implementation tasks in the MCPaaS dashboard package.

## Component Design & Implementation Workflow

### Template: New Component Design
```markdown
# Component Design Workflow

## 1. Requirements Analysis (with Product Manager)
- [ ] Gather user needs and business requirements
- [ ] Define component purpose and scope
- [ ] Identify target user personas
- [ ] Review existing similar components

## 2. Accessibility-First Design
- [ ] Define semantic HTML structure
- [ ] Plan keyboard navigation flow
- [ ] Ensure WCAG 2.1 AA compliance
- [ ] Design focus states and indicators

## 3. Visual Design & Specification
- [ ] Create component wireframe/mockup
- [ ] Define visual hierarchy and typography
- [ ] Specify color usage and contrast ratios
- [ ] Design responsive breakpoint behavior

## 4. Technical Specification
- [ ] Document Handlebars template structure
- [ ] Define required props and data schema
- [ ] Specify HTMX interaction patterns
- [ ] Plan Tailwind CSS utility classes

## 5. Storybook Story Creation
- [ ] Create component stories (default, states, variants)
- [ ] Document component props and usage
- [ ] Add accessibility testing with axe-core
- [ ] Set up visual regression testing

## 6. Implementation Handoff
- [ ] Review technical feasibility with Dashboard Frontend Engineer
- [ ] Provide implementation guidance and assets
- [ ] Define acceptance criteria and quality gates
- [ ] Schedule design review checkpoints

## 7. Quality Assurance
- [ ] Verify ChromeDevTools MCP compliance
- [ ] Test accessibility with screen readers
- [ ] Validate cross-browser compatibility
- [ ] Measure performance impact
```

### Template: Accessibility Audit & Remediation
```markdown
# Accessibility Audit Workflow

## 1. Automated Testing
- [ ] Run axe-core accessibility tests
- [ ] Use Storybook accessibility addon
- [ ] Check color contrast ratios
- [ ] Validate HTML semantic structure

## 2. Manual Testing
- [ ] Test keyboard-only navigation
- [ ] Use screen reader (NVDA/VoiceOver)
- [ ] Test high contrast mode
- [ ] Verify focus management

## 3. Issue Documentation
- [ ] Categorize issues by severity (critical/major/minor)
- [ ] Document current behavior vs expected behavior
- [ ] Provide specific remediation guidance
- [ ] Estimate implementation effort

## 4. Remediation Implementation
- [ ] Prioritize critical accessibility barriers
- [ ] Update semantic HTML structure
- [ ] Add/fix ARIA attributes and labels
- [ ] Improve keyboard navigation

## 5. Validation & Testing
- [ ] Re-test with automated tools
- [ ] Validate manual testing scenarios
- [ ] Get feedback from accessibility users
- [ ] Document improvements made

## 6. Documentation Updates
- [ ] Update component documentation
- [ ] Add accessibility usage notes
- [ ] Update Storybook stories with examples
- [ ] Share learnings with team
```

## Design System Evolution Workflow

### Template: Design Token Management
```markdown
# Design Token Update Workflow

## 1. Token Analysis
- [ ] Audit existing token usage across components
- [ ] Identify inconsistencies and redundancies
- [ ] Review accessibility compliance of current tokens
- [ ] Plan migration strategy for changes

## 2. Token Definition
- [ ] Define semantic naming convention
- [ ] Create token hierarchy (global → component → variant)
- [ ] Ensure accessibility compliance (contrast, sizing)
- [ ] Document token purpose and usage

## 3. Tailwind Configuration Update
- [ ] Update tailwind.config.js with new tokens
- [ ] Create custom CSS properties if needed
- [ ] Test token compilation and output
- [ ] Validate bundle size impact

## 4. Component Migration
- [ ] Update component templates to use new tokens
- [ ] Test component rendering with new tokens
- [ ] Update Storybook stories
- [ ] Validate cross-component consistency

## 5. Documentation
- [ ] Update design system documentation
- [ ] Create token usage guidelines
- [ ] Provide migration guide for developers
- [ ] Add examples and best practices
```

### Template: Component Library Enhancement
```markdown
# Component Library Evolution Workflow

## 1. Component Audit
- [ ] Review existing 24 dashboard components
- [ ] Identify inconsistencies and improvements
- [ ] Plan component composition strategy
- [ ] Define enhancement priorities

## 2. Design System Integration
- [ ] Ensure component follows design tokens
- [ ] Validate accessibility compliance
- [ ] Check responsive design implementation
- [ ] Review performance impact

## 3. Template Enhancement
- [ ] Improve Handlebars partial structure
- [ ] Add proper ARIA attributes and semantics
- [ ] Optimize HTMX interaction patterns
- [ ] Enhance Tailwind CSS utility usage

## 4. Storybook Integration
- [ ] Update existing stories
- [ ] Add new interaction examples
- [ ] Include accessibility testing
- [ ] Document component variants

## 5. Quality Assurance
- [ ] Test component in isolation and composition
- [ ] Validate accessibility with multiple tools
- [ ] Check cross-browser compatibility
- [ ] Measure performance benchmarks

## 6. Documentation & Guidelines
- [ ] Update component documentation
- [ ] Provide usage examples and patterns
- [ ] Create migration guide if breaking changes
- [ ] Share with development team
```

## Performance Optimization Workflow

### Template: CSS Performance Optimization
```markdown
# CSS Performance Optimization Workflow

## 1. Performance Audit
- [ ] Measure current CSS bundle size
- [ ] Analyze critical vs non-critical CSS
- [ ] Identify unused CSS with PurgeCSS
- [ ] Review Tailwind utility usage

## 2. Optimization Strategy
- [ ] Plan critical CSS inlining
- [ ] Identify CSS that can be loaded async
- [ ] Review component-specific optimizations
- [ ] Consider CSS-in-JS for dynamic styles

## 3. Implementation
- [ ] Update Tailwind configuration for better tree-shaking
- [ ] Optimize Handlebars templates for minimal CSS
- [ ] Remove unused utility classes
- [ ] Implement efficient animation patterns

## 4. Validation
- [ ] Measure new bundle size (target: <50KB)
- [ ] Test rendering performance (<16ms)
- [ ] Validate visual consistency
- [ ] Check loading performance

## 5. Monitoring
- [ ] Set up performance budgets
- [ ] Create performance regression tests
- [ ] Document optimization techniques
- [ ] Share learnings with team
```

## Cross-Browser Testing Workflow

### Template: Browser Compatibility Validation
```markdown
# Cross-Browser Testing Workflow

## 1. Test Environment Setup
- [ ] Chrome (latest 2 versions)
- [ ] Firefox (latest 2 versions)
- [ ] Safari (latest 2 versions)
- [ ] Edge (latest 2 versions)

## 2. Visual Validation
- [ ] Compare component rendering across browsers
- [ ] Test responsive breakpoints
- [ ] Validate CSS feature support
- [ ] Check font rendering and typography

## 3. Interaction Testing
- [ ] Test HTMX functionality in all browsers
- [ ] Validate form interactions and validation
- [ ] Check keyboard navigation consistency
- [ ] Test JavaScript fallbacks

## 4. Accessibility Testing
- [ ] Test screen reader compatibility
- [ ] Validate focus management
- [ ] Check ARIA support
- [ ] Test high contrast mode

## 5. Issue Documentation
- [ ] Document browser-specific issues
- [ ] Prioritize issues by impact and usage
- [ ] Provide fallback solutions
- [ ] Create progressive enhancement plan

## 6. Resolution & Validation
- [ ] Implement fixes and fallbacks
- [ ] Test fixes across all browsers
- [ ] Document workarounds and patterns
- [ ] Update browser support documentation
```

## MCP Documentation Integration

### Using MCP Tools in UI/UX Workflows
```bash
# Before starting component design
mcp__dev-docs__docs_search({
  collection: "htmx",
  question: "Best practices for accessible form interactions",
  context: "comprehensive"
})

# For technical implementation guidance
mcp__dev-docs__docs_api({
  collection: "handlebars",
  api_name: "registerHelper",
  include_related: true
})

# For design system patterns
mcp__dev-docs__docs_guide({
  collection: "cloudflare-docs",
  task: "optimizing CSS for edge deployment",
  experience_level: "intermediate"
})
```

## ChromeDevTools MCP Verification

### UI Change Verification Template
```bash
# 1. Component Development
cd packages/dashboard && pnpm storybook

# 2. Take screenshots for visual validation
mcp__chrome-devtools__take_screenshot()

# 3. Check for console errors
mcp__chrome-devtools__list_console_messages()

# 4. Test in running application
cd packages/dashboard && pnpm dev

# 5. Navigation and interaction testing
mcp__chrome-devtools__navigate_page("http://localhost:8787/dashboard")
mcp__chrome-devtools__take_snapshot()

# 6. Accessibility validation
# Use axe-core integration in Storybook
# Manual keyboard testing
# Screen reader testing
```

## Quality Gates Checklist

### Every UI/UX Deliverable Must Pass:

#### Accessibility ✅
- [ ] WCAG 2.1 AA compliance verified
- [ ] Semantic HTML structure validated
- [ ] Keyboard navigation tested
- [ ] Screen reader compatibility confirmed
- [ ] Color contrast meets standards (4.5:1 minimum)

#### Performance ✅
- [ ] CSS bundle size < 50KB compressed
- [ ] Component render time < 16ms
- [ ] No layout thrashing or reflow issues
- [ ] Animations use GPU acceleration
- [ ] Critical CSS inlined, non-critical async

#### Cross-Browser Compatibility ✅
- [ ] Chrome, Firefox, Safari, Edge tested
- [ ] Responsive design validated
- [ ] Fallbacks implemented
- [ ] Progressive enhancement working

#### Visual Design ✅
- [ ] Design system consistency maintained
- [ ] Typography hierarchy clear
- [ ] Color usage semantic and accessible
- [ ] Visual hierarchy supports task completion

#### Technical Implementation ✅
- [ ] Handlebars templates optimized
- [ ] HTMX interactions working correctly
- [ ] Tailwind utilities used efficiently
- [ ] ChromeDevTools MCP verification complete

---

These workflow templates ensure consistent, high-quality UI/UX implementation while maintaining accessibility standards, performance requirements, and design system governance across the MCPaaS dashboard package.
