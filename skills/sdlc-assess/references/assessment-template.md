# Assessment: <feature title>

## Metadata

- Feature ID: <id>
- Artifact version: 1
- Status: <draft | complete> (see the artifact contract)
- Source revision: <revision or none>
- Dependencies: definition.md v<n>
- Deliberate skips: <none, or phase, reason>
- Model tier: <tier, one-line reason, applied | not applied>

## Observations

- O1: <what was inspected or run> | source: <file or command> | result: <observed fact>

## Affected areas and impact

- <area or consumer>: <impact> | supported by: O<n>

## Risks

- <risk, for example security or data integrity>: <why, supported by O<n>> | affected: <yes | no | unknown>

## Unknowns

- <fact not observed> | would be settled by: <observation or answer> | limitation: <what this leaves unproven>

## Risk and complexity

- Definition said: risk <value>, complexity <value>
- Observed: risk <low | medium | high | unknown>, complexity <trivial | simple | moderate | complex>, because <observations>
- Change from definition: <none | raised | lowered, with observation>

## Required checks

- <check, from a project command or an impact-driven test> | covers: <requirement or risk> | availability: <runnable | unavailable, so unverified>

## Routing

- Routing status: <final | provisional, with the unresolved item that makes it so>
- Skips still valid: <none | list> ; invalidated: <none | list>
- Strategy: <required | skip>
- Review: <standard | risk-specific review for: affected risks | to be determined from observed risk>
- Definition revision needed: <yes, what | no>
- Next phase: <phase, or stop and ask the user>
