# Trainer Log — Development roadmap

Last updated: 2026-12-18 (1.2.7 released; 1.2.8 combined release planned)

## 1.6.0, interactive 3D exercise demonstrations (release candidate in final review, 2026-12-30)

719 movements in 831 exercises and variations; 831 are approved in correct form, 0 corrected or new ones wait for the owner (D-055 to D-059). The three blockers of ChatGPT's final review (2027-01-02) are fixed: D-060 to D-062. Open: the owner's authorization of the 13 exercises without a demonstration, the iPhone check. Order: release review (ChatGPT, owner), release. Then the review queue (2 to decide, 2 without a motion). Details: docs/1.6.0-3d-player/README.md.

## 1.4.1, next update after 1.4.0: larger on-device storage (asked for by the owner 2026-12-22, design not approved yet)

Problem: all app data and recovery copies sit in localStorage. WebKit allows 5 MB per site and counts two bytes per character once a value holds one character outside Latin-1, so an account stops saving on an iPhone near 2.5M characters. PR 35 (D-032) packs large recovery copies and removes the immediate failure; it does not raise the limit.

Proposed direction: move the data and the recovery copies of both apps to IndexedDB.

Must hold:
- One-time move that is verified by reading everything back. The localStorage original stays until the new copy is proven, and a failed or interrupted move leaves the app working on the old data.
- Saving before the phone closes or suspends the app is as safe as today. localStorage writes are immediate and IndexedDB writes are not.
- Coach app and client app stay separate, and accounts stay separate. Backup file format, restore, cloud data and workout data are unchanged. No SQL.
- Two open tabs, an old cached version next to a new one, and rollback after new workouts were logged each have a defined result.
- "Not saved" warning and backup export keep working if the new storage is unavailable.

Order: after PR 33, PR 34 and PR 35 are settled, because they touch the same save code.
Split: ChatGPT reviews the design first and the finished PR last; Claude writes the design note, builds and tests, also in real WebKit. The owner approves the storage change before it is built and the release before it is published.

## Library 1.2.8 — combined major feature release (owner direction, 2026-12-18)

1.2.7 is live and stays unchanged. Everything below ships together as **one** release, 1.2.8. Nothing is published in between.
Integration branch: `release/1.2.8` (from `main` at the 1.2.7 release). Each workstream opens its own PR **into `release/1.2.8`**, gets an independent ChatGPT review, and is merged by Claude 1 only after the combined automated gate passes. Nothing goes to `main` until the combined release is approved by the owner.

| Scope | Owner |
|---|---|
| 17 approved exercise mapping corrections (D1); custom-exercise muscle tracking (`mus()`) | Claude 3 (exercise library) |
| Phase 22A workout experience, 22B mobile layout and accessibility, 22C swipe gestures and phone back navigation (gestures off by default, with a setting) | Claude 2 (Phase 22, from the approved prototype) |
| Phase 23A–C exercise animation and media | Requirements: main Claude (coordinator) with ChatGPT design consultation; data and media mapping: Claude 3 |
| Integration, stability, combined regression, sync/compatibility/data-protection gate, end-to-end harness | Claude 1 |
| Independent review of each workstream and of the combined release | ChatGPT |

Gate for every merge into `release/1.2.8` (Claude 1, automated, no manual staging): full regression suite, `lib127_test` (sync), database suites and the end-to-end run with the real apps on real PostgREST (`sql/e2e127/`, extended for 1.2.8 features as they land), client app regenerated from the coach app, and data-protection checks (existing workout history, client data, custom exercises and settings, backups and restore unchanged unless a reviewed migration says otherwise).
Exit: all scope merged and green, ChatGPT approval of the combined release, owner approval, then one publish.

## Library 1.2.7 — correctness first (released 2026-12-18)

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
