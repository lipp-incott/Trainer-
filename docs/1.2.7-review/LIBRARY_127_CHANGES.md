# Library 1.2.7 (proposed corrective update): findings, changes, evidence

**Status: Ready for independent review (round 3: the two remaining issues fixed). Not published, not installed in any Supabase project, Phase 22 not started.**
Baseline: Library 1.2.6 as published (`app/index.html` SHA-256 `be8ca7ec…0c87`, repository `main` at `2cd693b`).
Environment for every result below: Linux container, PostgreSQL 16.15 (throw-away local server with Supabase stand-ins and the unmodified phase 0–6 SQL), Python 3.13, Playwright 1.63 with Chromium 158, mocked Supabase API. No real Supabase, iPhone or Windows run.

## Review round 3 (two remaining issues): changes
| # | Issue | Reproduced on the round-2 candidate | Change | Tests after the fix |
|---|---|---|---|---|
| 1 | Re-check of pre-1.2.7 acknowledgements acknowledged a confirmed revision without first saving that revision on the device | `lib127_test`: REC9–REC12 fail (`raw/round3/lib127_test_before_fix_on_round2_candidate.txt`, 51 checks, 4 failed). REC10 shows the impact: an outdated 120 lb revision arriving later was **accepted** over the confirmed 100 lb one | `clgRecon` (engine127.js): for a confirmed row (revision recorded / same content / same dismissed content) the exact revision time is recorded as the newest accepted for that workout (`imAccept`, never moves backwards), saved, and **read back** (`clgRecSave`) before `mark_log_imported_rev` is called. If the save or read-back fails, nothing is acknowledged and the row stays "check again" for the next sync. Held items were already saved and checked first. No data-structure change (uses the existing `imu` record). | REC9–REC12 pass; `lib127_test` 51/51 |
| 2 | Rollback restored only the legacy function's "granted/revoked" state, not every permission | `sql/sandbox127/test_rollback_permissions.py`: RP3–RP7 fail (`raw/round3/rollback_permissions_before_fix.txt`, 8 checks, 5 failed): hand-changed or default permissions on `guard_logs()` and both `mark_log_imported` overloads came back wrong | The migration saves each affected function's exact permission list (`acl:<function>` rows in `tl_schema_backup`, `DEFAULT` when never changed) together with the definitions on the first run only. The rollback removes every current grant on those functions and grants the saved list back (grantee, right, grant option). Older installs without saved lists keep the previous behaviour. Grants are re-issued by the role running the rollback (in Supabase, the project owner), so the "granted by" field can differ from the original; the rights themselves are identical. | RP1–RP8 pass (normal, hand-changed, run-twice, default list, migrate-rollback-migrate-rollback); DB suite 49/49 (U7 now also checks the saved lists) |

Candidate SHA-256 changed (see below). Run 1 of the DB suite after the fix failed only U7, whose expected list of backup rows did not yet include the new permission rows; the check was extended (it now also compares each saved list with the original) and passed (`raw/round3/test_migration_127_round3_run1_U7_old_expectation.txt`, unedited).

## Review round 2 (ChatGPT initial review of PR 4): changes
| # | Finding | Change | Tests |
|---|---|---|---|
| 1 | Backfill trusted pre-1.2.7 acknowledgements it cannot verify | Backfill now marks **every** row that looks acknowledged `imported_rev = 0` (unverified). The 1.2.7 app re-checks each against the device: exact revision recorded / identical content / identical dismissed content → verified by revision number with no device change; otherwise held in "Updates needing review" (saved first), never auto-applied, never resurrecting a workout deleted on the device. A client edit of a `0` row becomes an ordinary waiting revision. Old app copies see exactly what they saw before. | DB U8, U8b, U9, U10b, U10c, R5; app REC1–REC8 |
| 2 | Legacy function left callable during an observation period | **Retired at release** (`execute` revoked in the migration). If re-enabled in an emergency, its acknowledgements are recorded as unverified (`0`) and re-checked. Rollback restores the exact previous permission. Compatibility tested with the real 1.2.4 and 1.2.5 files. | DB C4, C5, D1–D3, R0, R1; app L1, L2 |
| 3 | `clgVerRun` discarded entries on an older cloud time or an empty (possibly RLS-filtered) read | An entry is removed only on: exact same revision; newer revision imported, saved and acknowledged; **confirmed deletion** (client visible to this trainer and row absent); or **ambiguous history** (cloud older than recorded) after that cloud revision is saved in "Updates needing review" (or is identical content). Unreadable cloud, client not visible, client not in the app, unreadable stored time, failed save: kept. | V1–V10, V3b |
| 4 | Wheel gesture flag never cleared; shared debounce let one wheel cancel the other | Each wheel has its own timer and gesture state. Gesture = pointer/touch down until 1.5 s after release (momentum), or 1.5 s after a mouse-wheel/key step; then it ends. The value is read at save time. | T1–T12 |
| — | Also found while fixing: `imConflict` compared revision times with `Date.parse` (milliseconds) | uses the exact comparison | P-series, full suite |
| 6 | Completed full regression; staging plan | Round 1: 1,501 passed, 0 failed (42 runs). Round 2: see Test results. Staging plan: `SQL_MIGRATION_1.2.7.md` → "Staging verification plan". | `raw/` |

## Answers to the eight review items (round 1; item 4 superseded above)

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Transaction timestamp race in `guard_logs()` | **Confirmed and reproduced.** A client save whose transaction began before a coach acknowledgement but reached the row after it gets `updated_at` (= `now()`, transaction start) earlier than `imported_at`; the new revision is hidden. In a 120-round randomized stress (2 concurrent client writers, delayed row locks) 1.2.6 hid an unseen revision **13 times**; 1.2.7 **0 times**, on both the 1.2.6 and the 1.2.7 acknowledgement path. | `docs/raw/repro_on_126.txt` R1; `docs/raw/compare_options.txt` S1, S2; `test_migration_127.py` B14–B17 |
| 2 | Monotonic revision mechanism | Compared three variants under the same scenarios. `now()`→`clock_timestamp()` alone fixes the race and the stress, but **still hides an edit when the clock steps back** (simulated by an acknowledgement time 2 s ahead) and does nothing about item 5. Chosen: **both** a per-row strictly increasing `updated_at` (protects every app version that compares timestamps, including cached 1.2.6 copies) **and** an explicit integer revision `rev`/`imported_rev` with compare-and-set (used by 1.2.7; exact in JavaScript, no text/precision dependence). | `docs/raw/compare_options.txt` (table below) |
| 3 | Microsecond precision in JavaScript | **Confirmed.** `imTs` used `Date.parse` (milliseconds). Affected: `imAccept`, `imAcc` (also rebuilt the time as a millisecond string), `imNewer` (same), `imNewest`, `clgDo` older-revision check (used `Date.parse` directly), the dismissed-revision check, `imResolve` and `clgPersist` checks, `clgVerRun`, and the 1.2.5 `clgAck1` (dead code in 1.2.6). The coach list filter compared the two times as text. Found in round 2: `imConflict` also used `Date.parse` (fixed). `clgSt` (client profile sync, not workout revisions) compares server text of the same format, which orders correctly. Demonstrated on 1.2.6: two revisions in the same millisecond compare equal, and an **older** revision from the same millisecond **replaced** the newer accepted workout (P2, P5). The 1.2.6 acknowledgement itself was safe: it sends the server text unchanged (C2/C3 show a millisecond copy would never match). Unaffected: `tl_docs` sync (`REV`) compares server text in the request filter. | `docs/raw/lib127_test_on_126.txt` P2, P3, P5 fail; `lib127_test_on_127.txt` P1–P5 pass |
| 4 | Retiring the legacy two-argument function | **Revised in round 2: retired at release** (see below). | `test_migration_127.py` C4, C5, D1–D3, R0; `lib127_test.py` L1, L2 |
| 5 | Direct trainer UPDATE on `workout_logs` | **Confirmed bypass on 1.2.6.** RLS policy `p_logs_coach_upd` plus a `guard_logs` coach branch that only froze the workout data: a coach session could set `imported_at` (even a day ahead, hiding the next edit too) and rewrite `updated_at`. No published app version does this (all use the RPC), but the API allows it. 1.2.7: coach-side changes to the acknowledgement columns are refused unless made inside `mark_log_imported*`. | `repro_on_126.txt` R2, R2b, R2c; `test_migration_127.py` B11–B13 |
| 6 | Pending `tl_clgver` entries from 1.2.5 | **Confirmed abandoned.** 1.2.6 redefined `clgAuto` without calling `clgVerRun`, so entries written by 1.2.5 (a newer revision that could not be confirmed after a legacy acknowledgement) were never checked again. 1.2.7 checks them first on every sync, using exact times, and removes an entry only when the row is gone, is the revision already held, or the newer revision was imported, saved and acknowledged. Unreadable cloud or a client not in the app: entry kept. | `lib127_test_on_126.txt` V1–V5 fail; `lib127_test_on_127.txt` V1–V6 pass |
| 7 | Timer off/on and rest preferences | **Partly confirmed.** In Chromium, opening the Rest window, turning the timer off and on did **not** change saved times or remove the prescribed rest on 1.2.6 (T1–T5, T7 pass on both), although the app's own scrolling does call `whS` (2 calls per opening). Real gap on 1.2.6: while the timer is off, a wheel event still saved new times (T6). Because `whS` would delete the prescribed override on any `w` wheel scroll, 1.2.7 saves only after a real touch, drag, mouse wheel or key on that wheel, never while the timer is off, and only if the value actually changed. iOS Safari momentum scrolling not tested. | T1–T8 |
| 8 | Preserve RPE, history, variations, media, client app | No change to workout calculations, exercise catalog, media, backup/restore, localStorage keys or their formats (one existing key, `tl_clgver`, is now read and emptied as intended). Full regression suite below. | `docs/raw/` full-suite results |

### Item 2 comparison (same scenarios, same database build)
| Scenario | 1.2.6 | `clock_timestamp()` only | 1.2.7 |
|---|---|---|---|
| S1 transaction-start race hides the newer revision | yes | no | no |
| S2 stress: unseen revision hidden (of 120 rounds) | 13 | 0 | 0 |
| S3 clock stepped back after an acknowledgement: next edit hidden | yes | **yes** | no |
| S4 coach direct UPDATE of `imported_at` | allowed | allowed | refused |

## Candidate app files (not in this branch; reproducible)
The app files are deliberately not committed, so GitHub Pages keeps serving 1.2.6. Reproduce them exactly from this repository's 1.2.6 files: `patch index.html < docs/1.2.7-review/app-code/1.2.6-to-1.2.7-coach-app.diff` and `patch client/app.html < docs/1.2.7-review/app-code/1.2.6-to-1.2.7-client-app.diff` (checked: the results match the SHA-256 below). Or, from the published 1.2.6 release folder: `python3 tools/lib127_patch.py && python3 tests/build_client_app.py`. Expected SHA-256:

```
1c684d707ef3cdeea337532b2e51d6cbc549907c183ccf49f3ad4daa9a2607ec  app/index.html
5313faf47236c26a9576452683fed5c0fe76308a59bd87c5abdcb56819194ed3  app/client/app.html
f8ad3dcac4ce28b0abd3c49537e98cf4f86e9e56fdbf31d01917e537be5b2474  app/client/index.html
```
`client/index.html` is unchanged from 1.2.6.

## Files changed
| File | Change |
|---|---|
| `app/index.html` | via `tools/lib127_patch.py` (7 anchored edits + `tools/engine127.js`); refuses to run on anything but the published 1.2.6 file |
| `app/client/app.html` | rebuilt by `tests/build_client_app.py` (never hand-edited) |
| `sql/migrations/lib127_revision_guard.sql`, `lib127_rollback.sql`, `lib127_legacy_emergency_reenable.sql` | new (round 1 had `lib127_disable_legacy.sql`; removed in round 2) |
| `sql/staging/lib127_verify_in_staging.sql` | new, 13 checks, ends with an intentional error |
| `sql/sandbox127/` | `repro_126.py`, `compare_options.py`, `test_migration_127.py` |
| `tests/lib127_test.py` | new suite (47 checks); `tests/p121_backend.py` mock gains the revision columns/function only when a test sets `M.revdb`, and an optional `TL_PORT`; `tests/run_all.py`, `tests/expected_counts.json` register the suite |
| `docs/LIBRARY_127_CHANGES.md`, `docs/SQL_MIGRATION_1.2.7.md`, `docs/raw/*` | new |

## Test results (round 2; raw output in `docs/1.2.7-review/raw/`, unedited)
| Run | Result |
|---|---|
| 1.2.6 database sandbox, re-run here (`sql/sandbox/test_migration.py`) | 23 passed, 0 failed (round 1) |
| Problems reproduced on unmodified 1.2.6 database (`repro_126.py`) | 4 of 4 reproduced (`repro_on_126.txt`) |
| Variant comparison (`compare_options.py`, re-run with the round-2 migration) | table above (`compare_options.txt`) |
| 1.2.7 database (`test_migration_127.py`): upgrade, unverified backfill, reconciliation marker, behaviour, race, concurrency, stress, old-app compatibility, legacy retired at release, emergency re-enable, rollback incl. permission, re-install | **49 passed, 0 failed** (`test_migration_127.txt`) |
| `lib127_verify_in_staging.sql` / `lib126_verify_in_staging.sql` on a local 1.2.7 database | **13/13** and **10/10** (`staging_scripts_on_local_127.txt`) |
| `lib127_test.py` on the 1.2.7 app | **47 passed, 0 failed** (`lib127_test_on_127.txt`) |
| `lib127_test.py` on the unmodified 1.2.6 app (shows the defects) | 27 failed as expected: P1–P5, R2, R6, REC1–REC7, V1–V5, V3, V7, V8, V10, T6, T8, T9, T10, T12 (`lib127_test_on_126.txt`) |
| Full regression, 1.2.6 baseline here | 1,473 passed, 0 failed, 41 runs (`full_suite_126_here.txt`) |
| Full regression, 1.2.7 round 1 | 1,501 passed, 0 failed, 42 runs (`full_suite_127_round1.txt`) |
| **Round 3: full regression** (`raw/round3/full_suite_127_round3.txt`) | **1,524 passed, 0 failed, 42 runs; 0 unmocked Supabase requests** |
| **Round 3: 1.2.7 database suite / rollback permissions / staging scripts / production read-only checks** | **49/49**, **8/8**, **13/13 and 10/10** (now run as the non-superuser owner), fingerprints identical and all checks true (`raw/round3/`) |
| **Round 3: app suite `lib127_test`** | **51/51** (`raw/round3/lib127_test_on_127_round3.txt`) |
| **Round 3: end-to-end, real PostgREST + real apps** | **44/44** (`raw/round3/e2e_round3.txt`) |
| **Full regression, 1.2.7 round 2** | **1,520 passed, 0 failed, 42 runs; 0 unmocked Supabase requests** (`full_suite_127_round2.txt`) |
| **End-to-end, real PostgREST + real apps** (`sql/e2e127/run_e2e.py`, added after round 2) | **44 passed, 0 failed** (`e2e_run2_44of44.txt`). The first run was 43/44: E35 compared permission lists as ordered text and PostgreSQL listed the same grants in another order after rollback; the check now compares them as sets (`e2e_run1_43of44_test_bug.txt`, unedited). No app, SQL migration or test-suite file changed between the runs. |
| PostgREST error codes the 1.2.7 fallback relies on (real PostgREST 12.2.3, 1.2.6 database) | missing column `42703` (HTTP 400), missing function `PGRST202` (HTTP 404) (`postgrest_error_codes.txt`) |

## End-to-end run (added after round 2; replaces the manual staging device checks)
`sql/e2e127/` runs the unmodified apps in Chromium against real PostgreSQL 16 + real PostgREST 12.2.3, with all SQL run by a non-superuser owner and Supabase's default grants reproduced. Simulated accounts: two coaches, two clients. It covers staging-plan steps 4, 5 and 7 and the first real-device check: sign-in, invite, publish, client workouts and edits, coach import and acknowledgement on 1.2.6; the migration (no data or time changed; acknowledged rows marked 0); 1.2.4/1.2.5/1.2.6 copies on the 1.2.7 database; the 1.2.7 apps on the same devices (1.2.5 entry resolved, identical rows confirmed silently, the hidden revision held for review); a real race through the apps; API security with real tokens (coach direct updates refused, client cannot set revisions or acknowledge, legacy refused, private tables and counter function unreachable, clients isolated, anonymous reads nothing, private notes never reach the client); rest-timer settings across two devices; rollback (data unchanged, exact 1.2.6 functions and permissions back, the 1.2.7 app falls back, 1.2.6 works); re-apply (no new review items, every workout exactly once). Result: 44/44.

## Not verified (needs the owner)
- Real Supabase itself: the SQL steps of the staging plan in `SQL_MIGRATION_1.2.7.md` and the production read-only count. What the end-to-end run cannot reproduce: Supabase Auth (GoTrue) and its triggers on `auth.users`, the exact PostgREST version and settings the project runs, the real `tl_docs` definition, Supabase's own event triggers and role setup, and the real data.
- Real iPhone / Safari (wheel momentum scrolling, Home Screen app), Windows test run, two real devices end to end.
- Whether any 1.2.5 device actually has `tl_clgver` entries (only that device's storage can tell; the 1.2.7 app will process them).
- The reconciliation on real data: how many rows will be held for review depends on what each coach device holds; staging plan step 4 measures it.
- Real iOS touch/momentum for the rest wheels (Chromium events are simulated).
- The custom-exercise muscle mapping (`mus()`) fix is NOT in this candidate.
- (Resolved after round 2) PostgREST's error for the missing column is `42703` and for the missing function `PGRST202`, measured on PostgREST 12.2.3; the end-to-end rollback checks (E36) show the app falling back. The version Supabase runs may differ.
- Safari/WebKit: not run. Only Chromium is installed in this test environment.
