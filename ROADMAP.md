# Trainer Log — Development roadmap

Last updated: 2026-12-17

## Library 1.2.7 — correctness first

- Investigate and reproduce outstanding synchronization findings in an isolated test environment.
- Compare compatible corrective approaches and review server/client consistency.
- Evaluate migration, rollback and legacy compatibility in the private engineering review.
- Cover concurrency, stale/duplicate imports, conflict handling, client generation and historical-data preservation.
- Deliver reviewable patch, regression evidence and staging verification plan; do not deploy without approval.

Exit: defect reproduced or disproven with evidence, chosen architecture justified, independent review complete, staging and owner approval recorded before release.

## Phase 22 — mobile UX and navigation

Planning may run in parallel, read-only:
- Audit trainer and client flows, navigation, responsive layout, touch interactions, accessibility and unnecessary steps.
- Prioritize essential improvements; document affected files and dependencies.
- Prepare mobile acceptance criteria and a device-testing checklist.

Implementation waits for a stable, verified 1.2.7 baseline and approved scope. Do not change sync semantics or exercise identities as incidental UX work.

Exit: approved UX scope delivered, trainer/client regression tests and real-device verification documented, owner sign-off.

## Phase 23 — exercise animation integration

Asset design can run in parallel:
- Research scalable original demonstrations, clear movement technique, camera standards, file size and mobile rendering.
- Define stable exercise-ID-to-asset mappings and manifest; leave exercise identities unchanged.
- Review asset quality and accessibility; define fallback for missing media.
- Deliver integration proposal before modifying app.

Exit: owner-approved asset standard, validated manifest, performance and offline/fallback behavior verified, integration tested on stable app baseline.

## Ongoing exercise catalog

Maintain separate research/quality workstream. Propose catalog changes with provenance, stable IDs, migration implications and independent review. Avoid duplicate implementation work.

## Prioritization

Data loss/security/correctness > release blockers > trainer/client usability > optional polish. Scope changes require a recorded decision.
