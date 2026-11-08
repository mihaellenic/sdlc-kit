---
name: sdlc-assess
description: Use when a definition needs repository impact assessment, especially for unverified risk labels, unknown risk, authentication, access control, data, or shared code.
---

# Assess

Write only `assessment.md` and automatic tracking; never change source or the definition. Follow [lifecycle](../../contracts/lifecycle.md), [artifacts](../../contracts/artifacts.md), and [safety](../../contracts/safety.md). Use the [assessment template](references/assessment-template.md) as a compact content guide.

## Steps

1. **Check the definition.** Read requirements and scope. Treat complexity and risk labels as claims to verify, not facts.
2. **Discover impact.** Search affected code, callers, consumers, configuration, tests, and docs. Record observations with file or command references; never invent facts or validation commands.
3. **Estimate again.** Record affected areas, risks, unknowns, and observed complexity/risk with reasons. Observed impact overrides the original label. Re-route using [routing](../../contracts/lifecycle.md#routing); identify invalidated skips and risk-specific review for each affected risk.
4. **Name validation.** List repository checks and impact-driven tests needed to cover requirements and risks. Unavailable checks stay unverified; this phase does not claim validation passed.
5. **Resolve uncertainty.** Follow [unknown risk](../../contracts/lifecycle.md#unknown-risk) and [unresolved definitions](../../contracts/lifecycle.md#unresolved-definitions). Keep provisional or unresolved assessments draft; do not greenlight execution. If scope or routing contradicts the definition, request its revision rather than editing it.
6. **Report.** State the artifact path, changed estimates/routing, unresolved items, and next phase using [chat reports](../../contracts/lifecycle.md#chat-reports).

## Tracking

Automatically record this phase using the [tracking procedure](../sdlc-status/references/status-tracking.md#automatic-phase-recording) under the [Tracking write exception](../../contracts/lifecycle.md#tracking-write-exception), including drafts and early exits. The [record contract](../../contracts/artifacts.md#feature-status-tracking) defines events and fields.

## Stop and ask

Stop for a missing definition, ambiguous feature, unresolved user-owned question or risk, conflicting scope/routing, or missing authorization.
