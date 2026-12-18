# Trainer Log — Project status

Last updated: 2026-12-18 (1.2.7 approved; production release prepared)

## Current baseline

- Library 1.2.6 is live on GitHub Pages: `main` serves `index.html` SHA-256 `be8ca7ec…0c87` and `client/app.html` `c77f6598…f7af`, the 1.2.6 release hashes (checked 2026-12-17). Production Supabase state is reported by the owner (both acknowledgement functions installed), not independently queried.
- 1.2.6 results re-run independently in the 1.2.7 thread (Linux, Chromium, mocked Supabase): 1,473 checks passed, 0 failed, 41 runs; isolated PostgreSQL 16.15: 23/23.
- Real Supabase staging/production, Windows and mobile-device verification are not established by the review package.
- The synchronization issues found in review are reproduced on 1.2.6 and corrected in the 1.2.7 candidate (see the 1.2.7 row). Not resolved in production until 1.2.7 is verified in staging, approved and released.

## Workstreams

| Workstream | Owner | Status | Next deliverable |
| --- | --- | --- | --- |
| Library 1.2.7 correction | Main Claude implementation thread | **Approved** (ChatGPT approved round 3, commit 0cf2fb5; owner authorized production without staging, 2026-12-18). Release prepared: runbook `docs/RELEASE_1.2.7_RUNBOOK.md`, release PR into main; owner runs the SQL steps in the live project. Not yet released. Previously: ready for review, round 3 (PR #7, 2026-12-18): the two remaining issues (revision saved before re-check acknowledgement; exact rollback permissions) fixed with reproducing tests; full regression 1,524/0, DB 49/49, rollback permissions 8/8, end-to-end 44/44. Round 2 2026-12-17. Round 1 (PR #4): architecture accepted in principle, 4 blockers; all addressed. Added to PR #7: automated end-to-end run (real PostgreSQL + real PostgREST 12.2.3 + the unmodified apps with simulated coach/client accounts), 44/44; it replaces the staging device checks (plan steps 4, 5, 7). Full regression 1,520/0. Not in staging or production. | ChatGPT re-review of PR #7. Staging SQL step skipped by owner decision (D-012, 2026-12-18): after ChatGPT approval and the owner's final go, production migration with backups, read-only checks and rollback ready. Evidence: `docs/1.2.7-review/`, `sql/e2e127/` |
| Phase 22 mobile UX/navigation | Dedicated Claude planning thread | Audit + proposal done; open questions decided 2026-12-17 (D-008). Build waits for verified 1.2.7 | [Proposal](https://claude.ai/artifact/1JFo7YhD4ae2GPBoVrJX7V) |
| Phase 23 exercise animation/media | ChatGPT media workstream | Research/design may proceed | Asset specification, reviewed original demonstrations and integration proposal |
| Exercise catalog | Exercise-library research thread | Ready for review (2026-12-17): D1 with owner's mapping corrections, tested on 1.2.7 candidate r2 (1,530 passed, 0 failed); mus() custom-exercise fix built (separate patch, D-011), 1.2.7 r2 + D1 + fix: 1,538 passed, 0 failed | Re-run on approved 1.2.7; publish only after 1.2.7 is live, with owner approval |
| Independent verification | ChatGPT technical lead | Awaiting 1.2.7 deliverables | Findings and release recommendation |

## Release gates

1. Pin exact baseline branch, commit SHA and artifact checksum.
2. Reproduce the defect and verify the correction with regression, concurrency and data-integrity tests.
3. Review migration, rollback and compatibility; verify in staging with authorized test data.
4. Independently review evidence and record remaining limitations.
5. Obtain owner approval before production changes or deployment.

## Update convention

Update this file after a meaningful milestone. Use status values Proposed, In progress, Blocked, Ready for review, Verified in staging, Approved, Released. Include evidence and date; do not promote a status based on plans or unexecuted tests.
