# Trainer Log — Coordination changelog

This file summarizes known milestones; it is not a replacement for the detailed release notes or Git history. Dates are snapshot dates unless a release date is independently verified.

## Unreleased — Library 1.2.7

- Proposed corrective release: investigate outstanding workout synchronization correctness findings.
- Evaluate revision semantics and legacy-function retirement.
- No completed code, tests, deployment or migration is claimed here.

## Unreleased — Library 1.2.8 data (exercise D1)

- 17 logged exercise names point at the right library definition (for example split squat now shows the rear-foot-elevated (Bulgarian) split squat instead of a hamstring stretch; lateral cable raise shows a standing cable lateral raise). Only the name → definition table changes; no stored data, names, history or PRs change.
- 2026-12-17: owner confirmed split squat, cable bench press, assisted pull up (bands), clap push up; lateral cable raise corrected. Tested on the 1.2.7 candidate round 2: 1,530 passed, 0 failed. Ships after 1.2.7. Details: docs/LIBRARY_128_D1.md.

## Unreleased — Library 1.2.8 custom-exercise muscles

- Muscle chips, charts and the muscle map now count all muscles picked for a custom exercise (before, 8 of 13 choices were dropped, for example quads and hamstrings). Built-in exercises unchanged.
- Built 2026-12-17; tested on 1.2.7 candidate r2 + D1: 1,538 passed, 0 failed. Not published. Details: docs/LIBRARY_128_MUS.md.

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
