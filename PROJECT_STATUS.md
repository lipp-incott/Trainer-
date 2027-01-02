# Trainer Log — Project status

Last updated: 2026-12-22 (1.4.0 Axis ready for review; program import + standard names, week grid and Day labels: approved by the owner and released with PR 27, D-027, D-028)

**1.6.0 interactive 3D exercise demonstrations: RELEASE CANDIDATE for final review 2026-12-30** (D-045 to D-062), PR 50, branch claude/project-thread-jauddr. Not merged, not deployed, no SQL. Both apps say 1.6.0. Contains 1.5.1. 2027-01-01: 831 of 831 exercises and variations are on, 762 of 775 selectable ones have a demonstration (13 exceptions wait for the owner's authorization), 0 corrected or new ones wait for the owner (D-055 to D-059). Before that: On: 3D for 244 exercises and variations in correct form, 25 mistakes; most approved by the owner on Claude's check, without watching them (D-053). Imported on 2026-12-30 and 31, reconciled with the owner's private priority list: 207 movements with 601 mistakes (docs/1.6.0-3d-player/BULK_IMPORT.md), correct forms all approved, 576 mistakes off; review pages (docs/1.6.0-3d-player/OWNER_REVIEW.md). ChatGPT's findings on a53d2be are done: approvals also cover other names, ids and variation meanings; cleanup with stacked sheets; 23 thumbnails taken again (D-051). Lat Pulldown Neutral grip and Close grip are one variation (D-046, records not rewritten). ChatGPT's three technical corrections are in. Thumbnails open the demonstration and all sheet removals share one cleanup (D-049). ChatGPT's final review of c535a76 passed except for the approval carry-over, which is fixed (D-054). TalktoFit's written confirmation is with the owner. Waiting for: the owner's go. Rollback: main d9c4df0 (1.5.1). Tests: docs/1.6.0-3d-player/gate.txt. Not tested on a real iPhone (docs/1.6.0-3d-player/IPHONE_CHECKLIST.md).

**1.5.0 smart exercise search and first steps LIVE 2026-12-29** (D-043, D-044), PR 47, main d7ad639, approved by ChatGPT's final review (5fe3747) and the owner. No SQL. Rollback: main caa374e (1.4.9). After publishing: the served files of both apps are identical to main, both report 1.5.0, and the onboarding (90) and search (215) checks passed on the files from the live address with a pretend cloud and invented accounts. Not checked: a real iPhone, Safari, VoiceOver, a real account on the live database. Evidence before release: docs/1.5.0-search/gate.txt.

**1.4.9 exercise search redesign 2026-12-25** (D-042), PR 46, released with the owner's approval after an iPhone preview. Requested as "1.4.2"; that number was already live. No SQL. Rollback: main b6bdf8e. Not tested on a real iPhone. Evidence: docs/1.4.9-search/gate.txt.

**1.4.8 light charcoal thumbnails 2026-12-25** (D-041): new pictures, larger thumbnails, charcoal edge, smaller muscle badge, both apps. Released with the owner's advance approval once the focused checks passed. Display only. Rollback: main 78af0e3, no SQL. Not tested on a real iPhone. Evidence: docs/1.4.8-thumbnails/gate.txt.

**1.4.7 isometric holds and answered names 2026-12-24** (D-038, D-040): both holds as a time-based variation of their machine. The owner ran the 1.4.4 clean-up in the app (about 47 names); the two holds and nine names the owner has now answered are the remaining merges (D-040). Rollback: main fee5f5f, no SQL. Not tested on a real iPhone. Evidence: docs/1.4.7-holds/gate.txt.

**1.4.6 exercise thumbnails 2026-12-24** (D-039): 181 exercises and 11 variations show the owner's new pictures, 8 keep the old one. Released with the owner's advance approval once the focused checks passed. Display only, no SQL. Not tested on a real iPhone. Evidence: docs/1.4.6-thumbnails/gate.txt.
**1.4.4 exercise consolidation 2026-12-24** (D-037): standard names, variations and one reviewed merge screen. Released with the owner's advance approval once the checks passed. The merges in the owner's account run only when the owner confirms them in the app. No SQL. Evidence: docs/1.4.4-consolidation/gate.txt.
**1.4.3 variations in the Exercise Library 2026-12-24** (D-036, PR 39 finished): view, count, search and add variations in the Library, both apps. Released with the owner's advance approval once the targeted checks passed. Rollback: main b665bbd, no SQL. Not tested on a real iPhone. Evidence: docs/1.4.3-library-variations/gate.txt.

**1.4.2 UI hotfix 2026-12-24** (D-035): one rest-timer switch, exercise search in Strength progression, keyboard and row selection in exercise searches, denser menus. Released with the owner's advance approval once the checks passed. Rollback: main c0fe597, no SQL. Not tested on a real iPhone; the owner is checking. Evidence: docs/1.4.2-ui/gate.txt.

**1.4.1 navigation hotfix 2026-12-23** (D-034), released with the owner's advance approval once the targeted checks passed. Rollback: main e91d658, no SQL. Not tested on a real iPhone; the owner is checking. The IndexedDB storage move, planned as 1.4.1, needs the next version number.

**1.4.0 release candidate, ready for ChatGPT's review 2026-12-22:** PR 33 + PR 34 + PR 35 on branch `claude/project-thread-vca9ab`, one integrated PR into `main`. It replaces the three separate PRs for merging. Not merged, not published, no SQL. Evidence: docs/1.4.0-rc/. Rollback: main c8d3669.

**Ready for ChatGPT's final review 2026-12-22: 1.4.0 Axis redesign** (D-030), branch `claude/project-thread-p6r9lq` (continues `release/1.4.0-axis`), draft PR into `main`. Not merged, not published. No SQL. Tests: docs/1.4.0-axis/gate.txt. Not tested: a real iPhone, live Supabase, Windows. Rollback after a release: main c8d3669.

**Waiting for ChatGPT's review, not released: PR 34, personal profile and sync safety** (D-033). Data-loss fix and release blocker for 1.4.0. No SQL. Evidence: docs/data-safety/.

**Ready for the owner's approval: merge backup on a large account** (D-032). Based on main c8d3669, not merged, not published.

**Released 2026-12-22 with the owner's approval: start a program in any week** (assign and Change week). Rollback: main 083e9ed, no SQL.

**Released 2026-12-22 with the owner's approval: PR 29** (exercise merge as a variation, shorter catalog, one muscle model) with the review corrections. Rollback: main 414bc9f, no SQL.

**Live now: Library 1.2.9** (released 2026-12-18, PR 21) + 2026-12-21 heat-map updates: front image hotfix (fdc7e36), then the real 3D character (D-022; HANDOFF 2026-12-21). Rollback for the 3D update: main fdc7e36, no SQL. Not verified on real phones.

**Released 2026-12-21 with the owner's approval: new heat-map character from model202.blend** (D-025, PR 25). Rollback: main 9f18093, no SQL. Not tested on a real iPhone. Evidence: docs/1.2.9-heatmap-model202/.

**Live since 2026-12-21: 1.2.9 owner feedback** (main 9f18093), PR 23 into `main` (includes PR 24): one gesture arbiter with swipes on by default (D-023), card reordering, Records in History, no global search bars, new client Home and Profile tab (D-024). Combined regression 2,012 passed, 0 failed (docs/1.2.9-owner-feedback/gate_combined.txt). Not tested on a real iPhone. Rollback: main 9c7ca53, no SQL.

The sections below are the earlier history.

## Current baseline

- Library 1.2.6 is live on GitHub Pages: `main` serves `index.html` SHA-256 `be8ca7ec…0c87` and `client/app.html` `c77f6598…f7af`, the 1.2.6 release hashes (checked 2026-12-17). Production Supabase state is reported by the owner (both acknowledgement functions installed), not independently queried.
- 1.2.6 results re-run independently in the 1.2.7 thread (Linux, Chromium, mocked Supabase): 1,473 checks passed, 0 failed, 41 runs; isolated PostgreSQL 16.15: 23/23.
- Real Supabase staging/production, Windows and mobile-device verification are not established by the review package.
- The synchronization issues found in review are reproduced on 1.2.6 and corrected in the 1.2.7 candidate (see the 1.2.7 row). Not resolved in production until 1.2.7 is verified in staging, approved and released.

## Workstreams

| Workstream | Owner | Status | Next deliverable |
| --- | --- | --- | --- |
| Library 1.2.8 integration | Claude 1 (main implementation thread) | **Released 2026-12-18 by owner authorization (PR 16)**; animations held (no clip enabled). Live smoke test not run before release (owner override); runs post-release. | Post-release smoke test with test accounts; owner phone checklist; 1.2.9 deferrals (zero-weight quirk, cross-tab cache) |
| Library 1.2.7 correction | Main Claude implementation thread | **Released 2026-12-18.** App: PR #8 merged at 01:17 UTC (merge 8a3acf9); `main` serves index.html 1c684d70…07ec and client/app.html 5313faf4…4ed3, the approved round-3 builds (checked through the GitHub API; the GitHub Pages site itself could not be fetched from Claude's environment). Database: the owner ran the migration ("Success. No rows returned") and the postflight; postflight output (`docs/1.2.7-review/raw/production/postflight_2026-12-18.csv`): all 11 checks true, 1 workout_logs row, 1 marked for re-check, rollback backup 7 rows (definitions + permission lists + legacy grant), fingerprint 26cacbf2…. The owner confirmed in words (2026-12-18 01:23 UTC, not by screenshot) that this was the live project. Not recorded: the preflight output (no fingerprint to compare; the migration changes no workout data, as tested). | Owner's first coach sync on the phone (re-checks the one existing workout). Then Library 1.2.8 verification (PR #5). Evidence: `docs/1.2.7-review/`, `docs/RELEASE_1.2.7_RUNBOOK.md` |
| Phase 22 mobile UX/navigation | Claude 2 (Phase 22 thread) | **22A merged into release/1.2.8 (PR 11); 22B ready for review (PR 13); 22C ready for review (stacked on PR 13)** (2026-12-18). 22A: Built from the approved prototype on the released 1.2.7 files: rest timer docked in the logging sheet with a top-bar mini timer, finish check, RIR wording, "x of y exercises · a of b sets", keep screen on (Settings switch), background redraws wait while a set field is typed in. Sync code byte-identical to 1.2.7 (84 definitions). Phase 22 suite 58 checks, 0 failed (8 pending = tracks B/C); full regression results in HANDOFF. 22B and 22C next, each its own PR. Prototype PR #6 stays a draft and is never merged. | ChatGPT review of the 22A PR; then 22B |
| Phase 23 exercise animation/media | ChatGPT (assets, standards, review); Claude 3 (technical: PR 5) | Clips: first batches in review (PR 10 merged, PR 12 open). Technical 23A-C built on PR 5 (gate, player, cache), no clip approved yet | Coach review + owner D-007 approval per clip, then media/approvals.json; real-phone checks |
| Program spreadsheet import (app side) | Claude (app), ChatGPT (engine 0.1.0) | **Released 2026-12-22 with the owner's approval** (PR 27, including PR 28: names, week grid, Day labels). Rollback main febb673, no SQL | Check on the live app with a test client (share, start, recalculate, share again). docs/program-import/RELEASE.md |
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
