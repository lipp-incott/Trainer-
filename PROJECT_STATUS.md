# Trainer Log — Project status

Last updated: 2026-12-18 (1.2.7 released; 1.2.8 integration branch created; Phase 22A ready for review)

## Current baseline

- Library 1.2.6 is live on GitHub Pages: `main` serves `index.html` SHA-256 `be8ca7ec…0c87` and `client/app.html` `c77f6598…f7af`, the 1.2.6 release hashes (checked 2026-12-17). Production Supabase state is reported by the owner (both acknowledgement functions installed), not independently queried.
- 1.2.6 results re-run independently in the 1.2.7 thread (Linux, Chromium, mocked Supabase): 1,473 checks passed, 0 failed, 41 runs; isolated PostgreSQL 16.15: 23/23.
- Real Supabase staging/production, Windows and mobile-device verification are not established by the review package.
- The synchronization issues found in review are reproduced on 1.2.6 and corrected in the 1.2.7 candidate (see the 1.2.7 row). Not resolved in production until 1.2.7 is verified in staging, approved and released.

## Workstreams

| Workstream | Owner | Status | Next deliverable |
| --- | --- | --- | --- |
| Library 1.2.8 integration | Claude 1 (main implementation thread) | In progress: branch `release/1.2.8` created from main c7d5e41 (1.2.7 release + docs). Combined gate defined (ROADMAP). | Bring the automated test suite into the repository so every workstream PR runs the same gate; merge reviewed workstream PRs; extend the end-to-end run |
| Library 1.2.7 correction | Main Claude implementation thread | **Released 2026-12-18.** App: PR #8 merged at 01:17 UTC (merge 8a3acf9); `main` serves index.html 1c684d70…07ec and client/app.html 5313faf4…4ed3, the approved round-3 builds (checked through the GitHub API; the GitHub Pages site itself could not be fetched from Claude's environment). Database: the owner ran the migration ("Success. No rows returned") and the postflight; postflight output (`docs/1.2.7-review/raw/production/postflight_2026-12-18.csv`): all 11 checks true, 1 workout_logs row, 1 marked for re-check, rollback backup 7 rows (definitions + permission lists + legacy grant), fingerprint 26cacbf2…. The owner confirmed in words (2026-12-18 01:23 UTC, not by screenshot) that this was the live project. Not recorded: the preflight output (no fingerprint to compare; the migration changes no workout data, as tested). | Owner's first coach sync on the phone (re-checks the one existing workout). Then Library 1.2.8 verification (PR #5). Evidence: `docs/1.2.7-review/`, `docs/RELEASE_1.2.7_RUNBOOK.md` |
| Phase 22 mobile UX/navigation | Claude 2 (Phase 22 thread) | **22A ready for review** (2026-12-18): PR into `release/1.2.8` from `claude/phase22-a`. Built from the approved prototype on the released 1.2.7 files: rest timer docked in the logging sheet with a top-bar mini timer, finish check, RIR wording, "x of y exercises · a of b sets", keep screen on (Settings switch), background redraws wait while a set field is typed in. Sync code byte-identical to 1.2.7 (84 definitions). Phase 22 suite 58 checks, 0 failed (8 pending = tracks B/C); full regression results in HANDOFF. 22B and 22C next, each its own PR. Prototype PR #6 stays a draft and is never merged. | ChatGPT review of the 22A PR; then 22B |
| Phase 23 exercise animation/media | ChatGPT media workstream | Research/design may proceed | Asset specification, reviewed original demonstrations and integration proposal |
| Exercise catalog | Exercise-library research thread | Ready for review (2026-12-17): read-only audit done, D1–D12 settled by Claude at owner's request; nothing implemented | Owner go-ahead to implement D1 (definition-only repoints) after 1.2.7 ships |
| Independent verification | ChatGPT technical lead | Awaiting 1.2.7 deliverables | Findings and release recommendation |

## Release gates

1. Pin exact baseline branch, commit SHA and artifact checksum.
2. Reproduce the defect and verify the correction with regression, concurrency and data-integrity tests.
3. Review migration, rollback and compatibility; verify in staging with authorized test data.
4. Independently review evidence and record remaining limitations.
5. Obtain owner approval before production changes or deployment.

## Update convention

Update this file after a meaningful milestone. Use status values Proposed, In progress, Blocked, Ready for review, Verified in staging, Approved, Released. Include evidence and date; do not promote a status based on plans or unexecuted tests.
