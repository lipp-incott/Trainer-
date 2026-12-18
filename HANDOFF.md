# Trainer Log — AI workstream handoff

## Start of every session

1. Read PROJECT_STATUS.md, ROADMAP.md, CHANGELOG.md, DECISIONS.md and this file.
2. Check the latest relevant Git branch and exact commit; confirm the workstream scope with the owner.
3. Identify parallel work and avoid editing another thread's files without coordination.
4. State any capability, access or test limitations explicitly. Never imply a live deployment or test occurred if it did not.

## Roles

- Product owner: final scope, design and production approvals.
- ChatGPT technical lead: independent code review, QA, architecture and copy-ready implementation prompts; no production modifications without approval.
- Main Claude developer: approved implementation, isolated fixes, tests, migrations, release artifacts.
- Dedicated UX thread: read-only Phase 22 audit and plan until scope/baseline approved.
- ChatGPT media thread: original exercise media and animation standards, mapping and integration design.
- Exercise research thread: catalog consistency, definitions and identity-safe proposals.

## Workstream handoff template

Copy this block for every milestone or transfer:

- Date/time:
- Workstream / phase:
- Status:
- Baseline branch + commit SHA:
- Scope and acceptance criteria:
- Completed changes:
- Changed files / proposed files:
- Tests executed (commands, environment, passed/failed counts):
- Evidence / artifact links / checksums:
- Tests not executed and why:
- Risks, migration and rollback:
- Open questions / approval needed:
- Dependencies / overlapping work:
- Recommended next task:
- Review owner:

## Coordination rules

- Use one canonical set of these files, kept with the GitHub project; update only facts supported by evidence.
- Prefer small reviewable branches/PRs, and don't overwrite another workstream's changes.
- Preserve exercise IDs, workout history and client compatibility unless a migration has been explicitly reviewed and authorized.
- No real client data, API secrets, private keys or production credentials in handoffs.
- Do not deploy, run live database migrations, or merge unreviewed changes without explicit owner approval.
- If documentation conflicts with actual code or Git history, flag the discrepancy and confirm the latest evidence rather than guessing.

## Handoff log

### 2026-12-17, exercise library audit (Thread 3)

- Date/time: 2026-12-17, 2:15 PM PT
- Workstream / phase: Exercise catalog research
- Status: Ready for review. Read-only; nothing implemented.
- Baseline branch + commit SHA: main 2cd693b (index.html be8ca7ec…0c87, client/app.html c77f6598…f7af, matching the 1.2.6 release hashes)
- Scope and acceptance criteria: audit the 924 definitions and the 1.2 catalog overlay; propose identity-safe fixes; no code, data or schema change.
- Completed changes: audit document (Claude Doc "Trainer Log — Exercise library audit (Thread 3)", https://claude.ai/artifact/6Zoqnha6nWCtnkC2jNuDhQ); decisions D1–D12 settled at the owner's request (DECISIONS.md D-009); D1 change spec (audit section 10).
- Changed files / proposed files: this branch changes only PROJECT_STATUS.md, DECISIONS.md, HANDOFF.md. D1, when approved, changes the XM block in index.html and regenerates client/app.html via tests/build_client_app.py.
- Tests executed: Node extraction of LX/XM/EXCAT/GM from index.html at 2cd693b, rerunning lxFind with the catalog override and hidden-picture redirect: 924 definitions (876 base + 48 additions), 186 XM keys, 141 GM keys; all 17 D1 rows confirmed (current vs target, equipment, weight step, barbell flag). XM/GM/EXCAT blocks identical in index.html and client/app.html.
- Tests not executed and why: tests/run_all.py and Windows quick run not run, because no app file changed and tests/ is not in the GitHub repo.
- Risks, migration and rollback: D1 changes how-to, muscles (past charts recalculate), weight step for 3 names and the hero picture for 7 names that today show the owner's gv picture. No stored data changes; rollback = previous index.html.
- Open questions / approval needed: owner go-ahead to implement D1 after 1.2.7; owner may overrule D4–D7 and D9 from gym knowledge.
- Dependencies / overlapping work: none with 1.2.7 or Phase 22. D2 waits for the 1.2.7 mus() fix and Phase 23.
- Recommended next task: implement D1 on a branch with the test plan in audit section 10.
- Review owner: product owner

### 2026-12-17, Library 1.2.8 data, decision D1 (exercise research thread)

- Status: Ready for review. Not published. Owner approved D1 ("go").
- Baseline: main 6f8299f; index.html = 1.2.6 release (be8ca7ec…). D1 also applies cleanly after the 1.2.7 coach-app diff (checked).
- Changed files: index.html and client/app.html (XM table only; client rebuilt by tests/build_client_app.py); tools/lib128_d1_patch.py; tests/lib128_test.py, tests/fixtures/lib126_resolution.json, tests/lib11_regress_test.py (D1 exemption), tests/run_all.py, tests/expected_counts.json; docs/LIBRARY_128_D1.md.
- Tests: full run_all on the 1.2.6 package with D1: 1,469 passed, 4 failed (all lib11_regress_test G1, D1 names only, intended). After the exemption: lib11_regress_test 18/18, lib128_test 9/9, isolation_audit 7/7. 0 unmocked Supabase requests.
- Not run: Windows quick run, real phone, live Supabase (not touched).
- Rollback: restore previous index.html and client/app.html. No data to undo.
- Next: owner checks a few of the 17 names on a phone; after 1.2.7 ships, rerun the patch script on the 1.2.7 index.html, rebuild the client app, run the suite, then publish with approval.

### 2026-12-17 (update), D1 corrections on the 1.2.7 candidate

- Owner corrections applied (D-010): lateral cable raise → Standing Low-Pulley Deltoid Raise; others confirmed.
- App files removed from the PR: apply with tools/lib128_d1_patch.py on the approved 1.2.7 files, then rebuild the client app.
- Baseline: 1.2.7 candidate r2 (PR 7, 0151ce4; index.html 65e0827f…). Full run_all incl. lib127_test: 1,530 passed, 0 failed, 43 runs; lib128_test 10/10 after adding D10.
- Next: when 1.2.7 is approved, re-run the patch + full suite on the approved files; then owner approval to publish.

### 2026-12-17, mus() custom-exercise muscle fix (exercise research thread)

- Status: Ready for review, not published. Independent of D1 (tools/lib128_mus_patch.py).
- Bug: custom exercises store app muscle keys; musD() read them via the library-word table, dropping 8 of 13. Reproduced on 1.2.7 r2 (quads+hams main scored glutes 0.5 only).
- Tests: lib128_mus_test 7/7 (4/7 fail on unfixed code). Full run_all on 1.2.7 r2 + D1 + fix: 1,538 passed, 0 failed, 44 runs, 0 unmocked Supabase requests. All 924 built-in definitions give identical muscles.
- Not run: Windows quick run, real phone. Rollback: previous index.html and client/app.html.
- Release order: approved 1.2.7 -> lib128_d1_patch.py -> lib128_mus_patch.py -> build_client_app.py -> full suite -> owner approval.
### 2026-12-17, Library 1.2.7 correction, review round 2 (main implementation thread)

- Date/time: 2026-12-17, about 3:30 PM PT
- Workstream / phase: Library 1.2.7 corrective update
- Status: Ready for review (round 2). Not in staging, not in production, app not published.
- Baseline branch + commit SHA: main 6f8299f (serves 1.2.6: index.html be8ca7ec…0c87, client/app.html c77f6598…f7af). Round 1 = PR #4 (docs/SQL only, merged). Round 2 = branch `claude/lib127-review-r2`.
- Scope and acceptance criteria: ChatGPT round-1 findings 1–7: reconcile pre-migration acknowledgements, retire the legacy function at release, no silent discards in clgVerRun, independent bounded wheel gestures, tests, full regression and staging plan, coordination docs.
- Completed changes: see "Review round 2" in docs/1.2.7-review/LIBRARY_127_CHANGES.md. App files are not committed; the diffs reproduce them (SHA-256 in that file: index 65e0827f…23bc9, client/app 0ad9798b…23dd).
- Changed files: sql/migrations/lib127_revision_guard.sql, lib127_rollback.sql, lib127_legacy_emergency_reenable.sql (lib127_disable_legacy.sql removed); sql/staging/lib127_verify_in_staging.sql; sql/sandbox127/test_migration_127.py; docs/SQL_MIGRATION_1.2.7.md; docs/1.2.7-review/*; PROJECT_STATUS.md, CHANGELOG.md, DECISIONS.md (D-005), HANDOFF.md.
- Tests executed (Linux container; PostgreSQL 16.15 with Supabase stand-ins; Playwright 1.63/Chromium 158, mocked Supabase): DB 49/49; staging scripts on local DB 13/13 and 10/10; app suite lib127_test 47/47 (27 of them fail on 1.2.6, as expected); full regression `python tests/run_all.py` 1,520 passed, 0 failed, 42 runs, 0 unmocked requests. Raw output: docs/1.2.7-review/raw/.
- Tests not executed and why: real Supabase staging/production (no access; owner runs the staging plan); iPhone/Safari touch and momentum (no device); Windows run-tests.ps1 (no Windows); two real devices end to end.
- Risks, migration and rollback: migration is additive except replacing guard_logs and the acknowledgement functions and revoking the legacy function; first-run backup of exact previous definitions and permission; rollback restores them and drops the new objects. The re-check may hold some old workouts in "Updates needing review" on the first 1.2.7 sync (by design; count measured in staging plan step 4).
- Open questions / approval needed: independent re-review; owner approval to run the staging plan; later, owner approval for production and publication.
- Dependencies / overlapping work: Phase 22 build waits for 1.2.7 (D-002). Exercise audit D1/D2 mention a 1.2.7 `mus()` fix: it is NOT in this candidate; decide whether it joins 1.2.7 or ships separately.
- Recommended next task: ChatGPT re-review of the round-2 PR; then staging plan in docs/SQL_MIGRATION_1.2.7.md.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-17, Library 1.2.7 correction, automated end-to-end run (main implementation thread)

- Date/time: 2026-12-17, about 3:40 PM PT
- Workstream / phase: Library 1.2.7 corrective update, release verification
- Status: Ready for review (added to PR #7). Not in staging, not in production, app not published.
- Baseline branch + commit SHA: main 6f8299f (serves 1.2.6); PR #7 branch `claude/lib127-review-r2` (round 2 at 0151ce4). Apps under test: 1.2.6 release files (index be8ca7ec…0c87, client/app c77f6598…f7af), 1.2.7 candidate (index 65e0827f…23bc9, client/app 0ad9798b…23dd), baseline 1.2.4 and 1.2.5 coach files from the release ZIP.
- Scope and acceptance criteria: owner direction to replace manual staging with automated verification (isolated databases, browser automation, simulated coach/client accounts), without bypassing release safeguards; list what cannot be automated.
- Completed changes: `sql/e2e127/` (stack.py: isolated PostgreSQL + real PostgREST 12.2.3 + Supabase-Auth stand-in, every Trainer Log SQL file run as a non-superuser owner with Supabase default grants reproduced; run_e2e.py: 44 checks; README). Docs: LIBRARY_127_CHANGES.md, README_FOR_REVIEWER.md, SQL_MIGRATION_1.2.7.md, PROJECT_STATUS.md, CHANGELOG.md, this entry.
- Changed files: the above only. No app file, migration, rollback or test-suite file changed.
- Tests executed (Linux container; PostgreSQL 16.15; PostgREST 12.2.3; Playwright 1.63/Chromium): `PGRST_BIN=… TL_WWW=… python3 sql/e2e127/run_e2e.py` run 1: 43 passed, 1 failed (E35, a test bug: permission lists compared in order; fixed to compare as sets); run 2: 44 passed, 0 failed. Real PostgREST error codes for the app's fallback: 42703 (missing column), PGRST202 (missing function). Full regression not re-run: no app or test-suite file changed since 1,520/0. Raw: docs/1.2.7-review/raw/e2e_run*.txt, postgrest_error_codes.txt.
- Tests not executed and why: anything that needs the real Supabase project (Auth/GoTrue and auth.users triggers, its PostgREST version/settings, the real tl_docs definition, real data volume): staging plan steps 1-3 in the SQL editor; production. iPhone/Safari touch and momentum, VoiceOver (no device, no WebKit here); Windows run-tests.ps1 (no Windows).
- Risks, migration and rollback: unchanged from round 2; the end-to-end run executed migration, rollback and re-apply with the apps running and found no data change.
- Open questions / approval needed: (2026-12-18) owner chose to skip the staging SQL step (D-012); remaining: ChatGPT approval of PR #7, then the owner's final go for production and publication.
- Dependencies / overlapping work: none new. `mus()` stays out of 1.2.7 (exercise thread).
- Recommended next task: ChatGPT re-review of PR #7 including `sql/e2e127/`.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-18, Library 1.2.7 correction, review round 3: two remaining issues (main implementation thread)

- Date/time: 2026-12-17, about 4:40 PM PT (2026-12-18 UTC)
- Workstream / phase: Library 1.2.7 corrective update
- Status: Ready for review (round 3, PR #7). Not in production; staging skipped by owner decision (D-012).
- Baseline branch + commit SHA: main 6f8299f (serves 1.2.6); PR #7 branch `claude/lib127-review-r2`.
- Scope and acceptance criteria: owner-reported issues 1 (re-check must save and verify revision information before acknowledging) and 2 (rollback must restore all original function permissions), each reproduced by a failing test first.
- Completed changes: engine127.js `clgRecon` + new `clgRecSave`; `lib127_revision_guard.sql` saves `acl:` rows; `lib127_rollback.sql` restores them; new `sql/sandbox127/test_rollback_permissions.py`; `lib127_test.py` REC9–REC12; `test_migration_127.py` U7 extended; e2e stand-in lets the owner role write auth.users (as in Supabase) so the staging scripts run as that role. Candidate SHA-256: index 1c684d70…07ec, client/app 5313faf4…4ed3, client/index unchanged.
- Tests executed (Linux; PostgreSQL 16.15; PostgREST 12.2.3; Playwright 1.63/Chromium): before the fix, REC9–REC12 fail (4 of 51) and RP3–RP7 fail (5 of 8). After: lib127_test 51/51; rollback permissions 8/8; DB 49/49 (run 1 failed U7 on the old expected row list; extended and passed); staging scripts 13/13, 10/10; production read-only checks pass; full regression 1,524 passed, 0 failed, 42 runs, 0 unmocked; end-to-end 44/44. Raw: docs/1.2.7-review/raw/round3/.
- Tests not executed and why: real Supabase (staging skipped by D-012; production only after approval); iPhone/Safari, VoiceOver; Windows run-tests.ps1.
- Risks, migration and rollback: rollback re-issues grants as the role running it, so "granted by" may differ; rights identical. Saved permission lists come only from the first run.
- Open questions / approval needed: ChatGPT approval of PR #7, then the owner's final go for production and publication.
- Dependencies / overlapping work: Library 1.2.8 (PR #5) and Phase 22 follow 1.2.7.
- Recommended next task: ChatGPT re-review of PR #7 (round 3).
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-18, Library 1.2.7 production release prepared (main implementation thread)

- Date/time: 2026-12-17, about 4:55 PM PT (2026-12-18 UTC)
- Workstream / phase: Library 1.2.7 release
- Status: Approved; release prepared, not yet run. The owner runs the SQL steps (Claude has no Supabase access, by design).
- Baseline branch + commit SHA: approved commit 0cf2fb5 (PR #7). Release branch `claude/project-thread-101udd` = 0cf2fb5 + the two app files + read-only grants check + runbook.
- Scope and acceptance criteria: backups, grants check, preflight, migration, postflight, stop and rollback rule, publish the exact approved builds, confirm.
- Completed changes: `docs/RELEASE_1.2.7_RUNBOOK.md`; `sql/production/lib127_grants_check_readonly.sql` and `test_grants_check.py`; index.html (1c684d70…07ec) and client/app.html (5313faf4…4ed3) committed on the release branch only; copies in project files `release-1.2.7/`. The e2e tl_docs stand-in now grants signed-in users only select/insert/update/delete.
- Tests executed: grants check on the local 1.2.6 build gives 0 unexpected; 3 planted mistakes are reported as 4 rows (run 1 of the test expected 3; the PUBLIC grant also gives anon the right, so the test was corrected; raw kept). End-to-end re-run after the stand-in change: 44/44. App files on the branch match the approved hashes.
- Tests not executed and why: production itself (owner runs it); iPhone/Safari, Windows.
- Risks, migration and rollback: see the runbook's stop and rollback point. The real tl_docs grants are unknown; if the grants check flags them, the release stops for review.
- Open questions / approval needed: none. The release is authorized; the owner merges the release PR only after postflight passes.
- Recommended next task: after the owner reports a merge, verify the files on main and record the release; then Library 1.2.8 verification.
- Review owner: product owner

### 2026-12-18, Library 1.2.7 released (main implementation thread)

- Date/time: 2026-12-17, about 5:20 PM PT (2026-12-18 01:20 UTC)
- Workstream / phase: Library 1.2.7 release
- Status: Released. App verified on main. Database postflight: all checks true (raw CSV in docs/1.2.7-review/raw/production/); live project confirmed by the owner in words (not by screenshot).
- Baseline branch + commit SHA: main 8a3acf9 (PR #8 merge). PR #7 was also merged (same content as PR #8 without the app files).
- Completed changes: index.html 1c684d70…07ec, client/app.html 5313faf4…4ed3, client/index.html unchanged f8ad3dca…74; checked on main through the GitHub API after the merge.
- Tests executed: hash check of the three files on main (match). All pre-release results in docs/1.2.7-review/raw/round3/.
- Tests not executed and why: live GitHub Pages fetch (host not reachable from Claude's environment); live database queries (no access by design; the owner's postflight output is the evidence and is still to be recorded); iPhone/Safari, Windows.
- Risks, migration and rollback: docs/RELEASE_1.2.7_RUNBOOK.md, "If something is wrong after publishing".
- Open questions / approval needed: none.
- Recommended next task: record the postflight output; then Library 1.2.8 verification (PR #5), then Phase 22.
- Review owner: product owner

### 2026-12-18, Library 1.2.8 integration branch (Claude 1)

- Date/time: 2026-12-17, about 5:40 PM PT (2026-12-18 UTC)
- Workstream / phase: Library 1.2.8 integration
- Status: In progress.
- Baseline branch + commit SHA: `release/1.2.8` from main c7d5e41 (1.2.7 live: index.html 1c684d70…07ec, client/app.html 5313faf4…4ed3).
- Scope and acceptance criteria: ROADMAP.md "Library 1.2.8"; D-013.
- For other threads: open workstream PRs with base `release/1.2.8`, not `main`. Rebase open PRs (#5 Thread 3, #6 Thread 2) onto it. Claude 1 merges after ChatGPT review and the combined gate. Keep `client/app.html` generated from `index.html` (tests/build_client_app.py), never hand-edited.
- Tests executed: none yet on this branch (no code change; identical to main).
- Recommended next task: Claude 1 adds the automated suite to the repository for the gate.

### 2026-12-18, automated test kit in the repository (Claude 1)

- Workstream / phase: Library 1.2.8 integration (gate)
- Status: Done. `testkit/` on `release/1.2.8` holds the release-package suite (tests, mocked backend, network guard, runner, expected counts, fixtures, data, baseline124/125, patch tools). See `testkit/README.md`.
- Changed from the package copy: path lookup only (paths.py, build_client_app.py, p20_common.py find the app at the repository root; lib127_test finds baselines in testkit/; lib12_diff_test and lib12_screens put their temporary `_before11.html` next to the app via ROOT). No check or count changed. App files unchanged.
- Tests executed (Linux, Chromium, from the repository checkout, app = 1.2.7 live hashes): full run 1,505 passed, 0 failed, 41 of 42 suites; `lib12_diff_test` failed to start (0/19) on the old fixed `app/` path; after the path fix, re-ran only that suite: 19/19. Total 1,524, matching 1.2.7. 0 unmocked Supabase requests. Raw: `docs/1.2.8-integration/raw/gate-00-baseline/`.
- Not run: Windows `run-tests.ps1` from the new folder (no Windows here); database suites and the end-to-end run (they already live in `sql/`; next step points them at the repository app).
- For other threads: run `python testkit/tests/run_all.py` before asking for review; add new suites + expected counts with the feature.
- Recommended next task: point `sql/e2e127` at the repository app as the 1.2.8 target; merge PRs #5/#6 once retargeted and reviewed.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-18, Library 1.2.8 Thread 3: D1 + muscle fix on released 1.2.7, Phase 23A foundation

- Status: Ready for review on PR 5 (base release/1.2.8). Not published.
- App files on the branch: index.html = 1.2.7 release + tools/lib128_d1_patch.py + tools/lib128_mus_patch.py + tools/lib128_media_patch.py; client/app.html rebuilt by testkit/tests/build_client_app.py.
- Tests moved into testkit/tests (one suite, one runner): lib128_test 10, lib128_mus_test 7, lib128_media_test 15, media_manifest_test 7; lib11_regress_test 18 (D1 exemption). Expected total 1,564.
- Evidence: D1 + muscle fix on 1.2.7 release: 1,542/1,542; end-to-end (real Postgres + PostgREST) with the 1.2.8 apps 44/44; with 23A: 1,563 passed + audit fix re-run 121/121.
- Phase 23: docs/PHASE_23_REQUIREMENTS.md (draft), docs/PHASE_23A_FOUNDATION.md (built). Waiting on ChatGPT's asset-format answers before 23B/23C. Questions and owner decisions: /mnt/project-files/phase23/asset-questions-and-owner-decisions.md.
- Coordination: the workout row thumbnail (xth) and the library detail hero still use 1.2.7 pictures; wiring them touches Phase 22 screens, so it waits for Claude 2's changes.

### 2026-12-18, Library 1.2.8 Thread 3: Phase 23A finished, 23B player, 23C caching

- Status: Ready for ChatGPT review on PR 5 (base release/1.2.8). Not published. Nothing visible changes until clips are approved.
- Follows ChatGPT's phase23/docs/INTEGRATION.md (PR #10): H.264 MP4 480x400 + JPEG poster, tap to play, no preloading, versioned names. Decision D-016.
- Quality gate: media/approvals.json (coach + owner D-007, pinned SHA-256) → python tools/media_allowlist.py → media/manifest.json v2. Shipped empty. The app re-checks the review record and exact id/name/equipment.
- Wired: workout row thumbnail (xth) and library detail hero, via two exact-once edits in tools/lib128_media_patch.py (Claude 2 confirmed 22A/22B don't touch those lines; 22C swipes ignore [data-gesture="own"]).
- Config in media/manifest.json: autoplay false, offline "http" (option "cache": Cache API, played clips only, LRU), cache_mb 20. Owner decisions still open; each is a one-line change.
- Tests: media_manifest_test 16, lib128_media_test 37 (real clips, coach + client apps). Expected total 1,595. Raw output: docs/lib128-raw/full_suite_23abc.txt.
- To enable a clip after review: add its approval line, run the builder, run python testkit/tests/run_all.py, commit both JSON files.
- Not verified: real iOS/Android phones, VoiceOver/TalkBack, slow-network timing, memory. Details: docs/PHASE_23BC_PLAYER_CACHE.md.
- Note for the integrator: PR #11 uses D-014/D-015; my variation rule is renumbered D-017 to avoid the clash.
