# Product Management Workflow Templates

## User Story Refinement Template

### Pre-Refinement Analysis
```
Original Request: "[USER INPUT]"

Product Manager Analysis:
1. User Persona Identification:
   - Primary: [AI Startup Founder / Enterprise AI Lead / Developer]
   - Secondary: [Additional personas affected]

2. Business Context:
   - Problem: [Specific pain point being addressed]
   - Opportunity: [Market opportunity or competitive advantage]
   - Impact: [Business metrics that will be affected]

3. User Journey Stage:
   - [ ] Awareness (discovering the platform)
   - [ ] Onboarding (creating first MCP server)
   - [ ] Adoption (regular platform usage)
   - [ ] Expansion (upgrading tiers, team features)
   - [ ] Advocacy (recommending to others)

4. Value Proposition:
   - User Value: [Direct benefit to the user]
   - Business Value: [Impact on platform metrics]
   - Technical Value: [System improvements enabled]
```

### Story Enhancement Framework
```
Enhanced User Story:
"As a [SPECIFIC PERSONA with context],
I want to [SPECIFIC CAPABILITY with constraints],
So that I can [MEASURABLE OUTCOME with timeline]."

Acceptance Criteria:
□ Given [INITIAL STATE], when [ACTION], then [EXPECTED OUTCOME]
□ Given [EDGE CASE], when [ACTION], then [FALLBACK BEHAVIOR]
□ Given [ERROR CONDITION], when [ACTION], then [ERROR HANDLING]

Success Metrics:
- User Metric: [% users complete task within X timeframe]
- Business Metric: [Impact on conversion/retention/satisfaction]
- Technical Metric: [Performance/quality standard maintained]

Out of Scope (Future Releases):
- [Related capability deferred to later]
- [Edge case handling for advanced scenarios]
- [Integration with systems not yet available]
```

## Feature Prioritization Framework

### RICE Scoring Worksheet
```
Feature: [FEATURE NAME]
Evaluation Date: [DATE]
Evaluator: Product Manager

Reach (1-10): [Score] - [Justification]
- How many users will this impact per quarter?
- 1-2: Very few users (<100)
- 3-4: Small segment (100-500)
- 5-6: Moderate segment (500-2000)
- 7-8: Large segment (2000-5000)
- 9-10: Most/all users (5000+)

Impact (1-10): [Score] - [Justification]
- What's the impact per user?
- 1-2: Minimal impact (nice-to-have)
- 3-4: Small impact (minor improvement)
- 5-6: Medium impact (noticeable improvement)
- 7-8: High impact (significant improvement)
- 9-10: Critical impact (game-changing)

Confidence (0.5-1.0): [Score] - [Justification]
- How confident are we in the reach and impact estimates?
- 0.5: Low confidence (many assumptions)
- 0.7: Medium confidence (some validation)
- 0.8: High confidence (strong data)
- 1.0: Very high confidence (proven data)

Effort (1-20+): [Score] - [Justification]
- Person-weeks of development effort
- Include: Development, testing, documentation, deployment
- 1-2: Trivial (configuration change, copy update)
- 3-5: Small (single component, minimal testing)
- 6-10: Medium (multiple components, integration testing)
- 11-15: Large (cross-component, significant testing)
- 16-20+: Very large (architectural changes, extensive testing)

RICE Score: [(Reach × Impact × Confidence) / Effort] = [CALCULATED SCORE]
```

### Constitutional Compliance Assessment
```
Constitutional Principle Review:

1. Monorepo Architecture: [Compliant / Minor Issues / Major Issues]
   - Assessment: [How does this feature fit the monorepo structure?]
   - Action: [Any required changes to maintain compliance]

2. Test-Driven Development: [Compliant / Minor Issues / Major Issues]
   - Assessment: [Are tests specified before implementation?]
   - Action: [Test strategy definition required]

3. Contract Testing: [Compliant / Minor Issues / Major Issues]
   - Assessment: [New APIs need contract test coverage?]
   - Action: [Contract specifications required]

4. Edge-First: [Compliant / Minor Issues / Major Issues]
   - Assessment: [Compatible with Cloudflare Workers constraints?]
   - Action: [Any runtime compatibility issues to address]

5. Type Safety: [Compliant / Minor Issues / Major Issues]
   - Assessment: [TypeScript strict mode compatibility?]
   - Action: [Type definitions required]

6. Observability: [Compliant / Minor Issues / Major Issues]
   - Assessment: [Structured logging and monitoring included?]
   - Action: [Logging/monitoring requirements definition]

7. Performance: [Compliant / Minor Issues / Major Issues]
   - Assessment: [Meets performance budgets?]
   - Action: [Performance requirements specification]

Constitutional Multiplier: [1.0 / 0.8 / 0.5 / 0.2]
Final Priority Score: [RICE Score × Constitutional Multiplier] = [FINAL SCORE]
```

## Epic Planning Template

### Epic Definition
```
Epic Name: [DESCRIPTIVE NAME]
Epic ID: [TRACKING NUMBER]
Quarter: [Q# YYYY]
Business Owner: Product Manager
Technical Owner: [ENGINEERING LEAD]

Problem Statement:
[PRIMARY PERSONA] struggles with [SPECIFIC PROBLEM] because [ROOT CAUSE].
This impacts [BUSINESS METRIC] and prevents [DESIRED BUSINESS OUTCOME].

Current State:
- Users currently [WORKAROUND/MANUAL PROCESS]
- Business impact: [QUANTIFIED CURRENT PAIN]
- Technical debt: [SYSTEM LIMITATIONS]

Desired Future State:
- Users will be able to [IDEAL EXPERIENCE]
- Business improvement: [QUANTIFIED EXPECTED GAIN]
- Technical improvement: [SYSTEM CAPABILITIES]

Success Hypothesis:
By building [PROPOSED SOLUTION], we enable [USER OUTCOME] which will
result in [BUSINESS OUTCOME] measured by [SPECIFIC METRICS] within [TIMEFRAME].
```

### Success Criteria & Metrics
```
Primary Success Metrics:
□ User Metric: [X% of target users adopt feature within 30 days]
□ Business Metric: [Y% improvement in conversion/retention/NPS]
□ Technical Metric: [Performance/quality standard maintained]

Secondary Success Metrics:
□ Engagement: [Feature usage frequency/depth]
□ Support: [Reduction in related support tickets]
□ Platform: [System health and reliability maintained]

Measurement Plan:
- Data Collection: [Analytics events, user surveys, system metrics]
- Review Schedule: [Weekly during rollout, monthly post-launch]
- Success Threshold: [Minimum acceptable performance]
- Iteration Plan: [How we'll respond to metrics]
```

### User Story Breakdown
```
Epic User Stories (Ordered by Priority):

□ Story 1: [CORE CAPABILITY]
  As a [persona], I want [core feature] so that [primary value]
  Effort: [S/M/L] | Value: [High/Medium/Low]

□ Story 2: [ESSENTIAL WORKFLOW]
  As a [persona], I want [workflow step] so that [workflow value]
  Effort: [S/M/L] | Value: [High/Medium/Low]

□ Story 3: [ERROR HANDLING]
  As a [persona], I want [error recovery] so that [reliability value]
  Effort: [S/M/L] | Value: [High/Medium/Low]

□ Story 4: [OPTIMIZATION]
  As a [persona], I want [performance improvement] so that [efficiency value]
  Effort: [S/M/L] | Value: [High/Medium/Low]

Dependencies:
- [Upstream]: [Required before this epic can start]
- [Downstream]: [Blocked by this epic]
- [Parallel]: [Coordination required with other teams]
```

## Product Review Checklist

### Pre-Development Review
```
Business Validation:
□ User personas clearly identified and validated
□ Problem statement based on user research/feedback
□ Success metrics defined and measurable
□ Business impact quantified and realistic
□ Competitive implications understood
□ Go-to-market strategy implications considered

Technical Validation:
□ Constitutional compliance verified (all 7 principles)
□ Technical feasibility confirmed by engineering
□ Performance impact assessed and budgeted
□ Security and privacy implications reviewed
□ Integration points identified and documented

Resource Validation:
□ Effort estimate realistic and justified
□ Resource allocation aligns with business priorities
□ Dependencies identified and owners confirmed
□ Timeline realistic for quality delivery
□ Risk assessment completed with mitigation plans
```

### Post-Specification Review
```
Specification Quality:
□ Requirements are testable and unambiguous
□ User scenarios are realistic and comprehensive
□ Edge cases and error conditions addressed
□ Success criteria align with business objectives
□ Implementation scope clearly bounded

Market Alignment:
□ Feature addresses validated user need
□ Competitive positioning implications understood
□ Business model alignment confirmed
□ Pricing/monetization strategy implications considered
□ User adoption strategy defined

Technical Excellence:
□ Follows established architectural patterns
□ Includes comprehensive test strategy
□ Performance requirements specified
□ Observability requirements included
□ Documentation requirements defined
```

## Roadmap Planning Templates

### Quarterly OKR Template
```
Quarter: [Q# YYYY]
Theme: [STRATEGIC FOCUS]

Objective 1: [BUSINESS OBJECTIVE]
□ KR1: [Measurable Result] - Target: [X] | Current: [Y]
□ KR2: [Measurable Result] - Target: [X] | Current: [Y]
□ KR3: [Measurable Result] - Target: [X] | Current: [Y]

Objective 2: [USER OBJECTIVE]
□ KR1: [Measurable Result] - Target: [X] | Current: [Y]
□ KR2: [Measurable Result] - Target: [X] | Current: [Y]
□ KR3: [Measurable Result] - Target: [X] | Current: [Y]

Objective 3: [PLATFORM OBJECTIVE]
□ KR1: [Measurable Result] - Target: [X] | Current: [Y]
□ KR2: [Measurable Result] - Target: [X] | Current: [Y]
□ KR3: [Measurable Result] - Target: [X] | Current: [Y]

Major Initiatives:
□ [Epic 1]: [Business Justification] - [Effort: X weeks]
□ [Epic 2]: [Business Justification] - [Effort: X weeks]
□ [Epic 3]: [Business Justification] - [Effort: X weeks]

Risks & Dependencies:
- Risk: [Description] - Mitigation: [Strategy]
- Dependency: [Description] - Owner: [Team] - Due: [Date]
```

### Feature Release Planning
```
Feature: [FEATURE NAME]
Release Type: [MVP / Enhancement / Bug Fix]
Target Release: [DATE]

Release Strategy:
□ Internal Testing (Week 1)
□ Beta Users (Week 2-3) - [X beta users selected]
□ Phased Rollout (Week 4) - [10% / 50% / 100%]
□ Full Release (Week 5)

Go-to-Market:
□ Documentation Updated
□ Release Notes Prepared
□ User Communication Plan
□ Support Team Training
□ Analytics Tracking Configured

Success Monitoring:
- Day 1: [Immediate health metrics]
- Week 1: [User adoption metrics]
- Month 1: [Business impact metrics]
- Quarter 1: [Long-term success metrics]

Rollback Plan:
- Trigger Conditions: [When to rollback]
- Rollback Procedure: [Technical steps]
- User Communication: [How to notify users]
- Data Migration: [How to handle user data]
```

## Competitive Analysis Framework

### Competitor Evaluation Template
```
Competitor: [COMPANY NAME]
Analysis Date: [DATE]
Analyst: Product Manager

Business Model:
- Pricing: [Free tier / Paid tiers / Enterprise pricing]
- Target Market: [Primary user segments]
- Revenue Model: [Subscription / Usage-based / One-time]
- Funding Status: [Bootstrap / Series A/B/C / Public]

Product Capabilities:
□ Core MCP Server Generation: [Yes/No] - [Quality Assessment]
□ Multi-Collection Support: [Yes/No] - [Collections Available]
□ Team Collaboration: [Yes/No] - [Feature Completeness]
□ Analytics Dashboard: [Yes/No] - [Sophistication Level]
□ API Access: [Yes/No] - [API Coverage]
□ Enterprise Features: [Yes/No] - [SSO, Compliance, SLA]

Technical Architecture:
- Runtime Platform: [AWS / GCP / Azure / Cloudflare / Other]
- Performance: [Response times, uptime, global presence]
- Scalability: [Known limitations or advantages]
- Security: [Certifications, compliance, data handling]

Competitive Position:
Strengths:
- [Advantage 1]: [Impact on our strategy]
- [Advantage 2]: [Impact on our strategy]

Weaknesses:
- [Gap 1]: [Our opportunity]
- [Gap 2]: [Our opportunity]

Differentiation Strategy:
- [How we differentiate]: [Specific advantage]
- [Market positioning]: [Our unique value prop]
- [Feature focus]: [Where we invest to stay ahead]
```

### Market Positioning Canvas
```
MCPaaS Platform Positioning:

Target Users:
- Primary: [Specific persona with pain points]
- Secondary: [Additional personas we serve]

Category Definition:
- We are: [MCP-as-a-Service Platform]
- We are not: [Traditional documentation / Generic hosting]

Value Proposition:
"The only platform that transforms any website into a production-ready MCP server in minutes, not weeks, with global edge performance and enterprise-grade reliability."

Key Differentiators:
1. [Universal MCP Server]: [Supporting multiple documentation collections]
2. [Developer Experience]: [Minutes to deployment vs weeks of engineering]
3. [Edge Performance]: [Global distribution, <500ms response times]
4. [Integrated Workflow]: [Crawl → Generate → Deploy in one platform]

Competitive Advantages:
- vs. FastMCP Cloud: [Better UX, Universal server, Performance]
- vs. Cloudflare MCP: [End-to-end workflow, Non-technical users]
- vs. Custom Solutions: [Time-to-market, Maintenance reduction]
- vs. Documentation Platforms: [AI-native, Protocol expertise]

Market Messaging:
- Problem: "Setting up MCP servers is complex and time-consuming"
- Solution: "Transform any docs into AI-accessible knowledge in minutes"
- Proof: "Join [X] companies serving [Y] AI requests daily"
```

These templates provide a comprehensive framework for product management activities within the MCPaaS platform, ensuring strategic alignment with business objectives while maintaining constitutional compliance and technical excellence.
