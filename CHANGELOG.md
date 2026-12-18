# Trainer Log — Coordination changelog

This file summarizes known milestones; it is not a replacement for the detailed release notes or Git history. Dates are snapshot dates unless a release date is independently verified.

## Unreleased — Phase 22 (planning only, no app change)

- 2026-12-17: interactive prototype of the approved Phase 22 design (PR 6, `prototype/phase22/`); revision 2 fixes six review findings, 49 + 24 automated checks pass; approved by independent review.
- 2026-12-17: implementation and test plan against the 1.2.7 candidate (`prototype/phase22/IMPLEMENTATION-PLAN.md`). No app files changed.
- 2026-12-17: owner approved D-010.1–.4 after ChatGPT review; Phase 22 design decisions renumbered D-008 → D-011 (duplicate ID); plan adds the deferred-rendering/sync design (§5a), the not-verifiable list and the 1.2.7 recheck step (§8). Thread 2 complete, awaiting authorization.

## Unreleased — Library 1.2.7

- Proposed corrective release: investigate outstanding workout synchronization correctness findings.
- Evaluate revision semantics and legacy-function retirement.
- No completed code, tests, deployment or migration is claimed here.

## Library 1.2.6 — reviewed release candidate

From the supplied review package, `docs/LIBRARY_126_CHANGES.md`:
- Required revision-checked acknowledgement path; coach app does not call the old two-argument fallback.
- Safe pending state when the acknowledgement function is unavailable; idempotent import and retry handling.
- Rest timer off/on control and RPE preference controls.
- Exercise catalog (924 definitions), variation tracking and media reported unchanged from 1.2.5.
- Reported regression result: 1,473 checks across 41 runs, no failures; isolated PostgreSQL: 23 checks, no failures.
- Reported release limitations: real Supabase, Windows, real-device and GitHub deployment verification outstanding in the package.
- Subsequent review raised an additional synchronization finding; see PROJECT_STATUS.md.

Deployment status and actual release date: not independently confirmed.

## Changelog practice

For each accepted change, record date, version/phase, commit or PR, user-visible change, migration/compatibility effects, test evidence and release status. Keep unreleased changes distinct from deployed releases.
