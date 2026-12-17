# Library 1.2.7 (proposed corrective update): findings, changes, evidence

**Status: Ready for independent review. Not published, not installed in any Supabase project, Phase 22 not started.**
Baseline: Library 1.2.6 as published (`app/index.html` SHA-256 `be8ca7ec…0c87`, repository `main` at `2cd693b`).
Environment for every result below: Linux container, PostgreSQL 16.15 (throw-away local server with Supabase stand-ins and the unmodified phase 0–6 SQL), Python 3.13, Playwright 1.63 with Chromium 158, mocked Supabase API. No real Supabase, iPhone or Windows run.

## Answers to the eight review items

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Transaction timestamp race in `guard_logs()` | **Confirmed and reproduced.** A client save whose transaction began before a coach acknowledgement but reached the row after it gets `updated_at` (= `now()`, transaction start) earlier than `imported_at`; the new revision is hidden. In a 120-round randomized stress (2 concurrent client writers, delayed row locks) 1.2.6 hid an unseen revision **13 times**; 1.2.7 **0 times**, on both the 1.2.6 and the 1.2.7 acknowledgement path. | `docs/raw/repro_on_126.txt` R1; `docs/raw/compare_options.txt` S1, S2; `test_migration_127.py` B14–B17 |
| 2 | Monotonic revision mechanism | Compared three variants under the same scenarios. `now()`→`clock_timestamp()` alone fixes the race and the stress, but **still hides an edit when the clock steps back** (simulated by an acknowledgement time 2 s ahead) and does nothing about item 5. Chosen: **both** a per-row strictly increasing `updated_at` (protects every app version that compares timestamps, including cached 1.2.6 copies) **and** an explicit integer revision `rev`/`imported_rev` with compare-and-set (used by 1.2.7; exact in JavaScript, no text/precision dependence). | `docs/raw/compare_options.txt` (table below) |
| 3 | Microsecond precision in JavaScript | **Confirmed.** `imTs` used `Date.parse` (milliseconds). Affected: `imAccept`, `imAcc` (also rebuilt the time as a millisecond string), `imNewer` (same), `imNewest`, `clgDo` older-revision check (used `Date.parse` directly), the dismissed-revision check, `imResolve` and `clgPersist` checks, `clgVerRun`, and the 1.2.5 `clgAck1` (dead code in 1.2.6). The coach list filter compared the two times as text. Demonstrated on 1.2.6: two revisions in the same millisecond compare equal, and an **older** revision from the same millisecond **replaced** the newer accepted workout (P2, P5). The 1.2.6 acknowledgement itself was safe: it sends the server text unchanged (C2/C3 show a millisecond copy would never match). Unaffected: `tl_docs` sync (`REV`) compares server text in the request filter. | `docs/raw/lib127_test_on_126.txt` P2, P3, P5 fail; `lib127_test_on_127.txt` P1–P5 pass |
| 4 | Retiring the legacy two-argument function | Only 1.2.4-or-older app copies call it. 1.2.7 counts every acknowledgement per function in a private table, so you can see when `legacy` calls stop; then `lib127_disable_legacy.sql` (with undo). Re-running the migration does not re-enable it. | `SQL_MIGRATION_1.2.7.md`; `test_migration_127.py` C4–C5c, D1–D3 |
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
The app files are deliberately not committed so nothing can be served by GitHub Pages. Reproduce them exactly from this repository's 1.2.6 files: `patch index.html < docs/1.2.7-review/app-code/1.2.6-to-1.2.7-coach-app.diff` and `patch client/app.html < docs/1.2.7-review/app-code/1.2.6-to-1.2.7-client-app.diff` (checked: the results match the SHA-256 below). Or from the published 1.2.6 release folder: `python3 tools/lib127_patch.py && python3 tests/build_client_app.py` (the patch refuses any other starting file). Expected SHA-256:

```
a72603e712b14401efb33db1c91f469cffb4ede937d068bfaf405d14709f1dc4  app/index.html
828b30e1c64096a97df52b11535a7b7a400cae6dc363fc5101c28737d4a115e9  app/client/app.html
f8ad3dcac4ce28b0abd3c49537e98cf4f86e9e56fdbf31d01917e537be5b2474  app/client/index.html
```
`client/index.html` is unchanged from 1.2.6.

## Files changed
| File | Change |
|---|---|
| `app/index.html` | via `tools/lib127_patch.py` (7 anchored edits + `tools/engine127.js`); refuses to run on anything but the published 1.2.6 file |
| `app/client/app.html` | rebuilt by `tests/build_client_app.py` (never hand-edited) |
| `sql/migrations/lib127_revision_guard.sql`, `lib127_rollback.sql`, `lib127_disable_legacy.sql` | new |
| `sql/staging/lib127_verify_in_staging.sql` | new, 11 checks, ends with an intentional error |
| `sql/sandbox127/` | `repro_126.py`, `compare_options.py`, `test_migration_127.py` |
| `tests/lib127_test.py` | new suite (28 checks); `tests/p121_backend.py` mock gains the revision columns/function only when a test sets `M.revdb`, and an optional `TL_PORT`; `tests/run_all.py`, `tests/expected_counts.json` register the suite |
| `docs/LIBRARY_127_CHANGES.md`, `docs/SQL_MIGRATION_1.2.7.md`, `docs/raw/*` | new |

## Test results
| Run | Result |
|---|---|
| 1.2.6 database sandbox, re-run here (`sql/sandbox/test_migration.py`) | 23 passed, 0 failed |
| Problems reproduced on unmodified 1.2.6 database (`repro_126.py`) | 4 of 4 reproduced |
| Variant comparison (`compare_options.py`) | table above |
| 1.2.7 database (`test_migration_127.py`): upgrade, backfill, behaviour, race, concurrency, stress, old-app compatibility, legacy retirement, rollback, re-install | **45 passed, 0 failed** |
| `lib127_verify_in_staging.sql` on local 1.2.7 database | 11 passed, 0 failed |
| `lib126_verify_in_staging.sql` on local 1.2.7 database | 10 passed, 0 failed |
| `lib127_test.py` on 1.2.7 app | **28 passed, 0 failed** |
| `lib127_test.py` on 1.2.6 app (shows the defects) | 14 failed as expected (P1–P5, R2, R6, V1–V5, T6, T8); R1, R3–R5, R7, V6, T1–T5, T7, Z0, Z1 pass |
| Full regression, 1.2.6 baseline in this environment | 1,473 passed, 0 failed across 41 runs; 0 unmocked Supabase requests (same as the published 1.2.6 report) |
| Full regression, 1.2.7 | running when this package was built; result to follow (replaces this line) |

## Not verified (needs the owner)
- Real Supabase staging (`lib127_verify_in_staging.sql`), and production read-only checks. Supabase differs from the stand-ins (auth triggers, PostgREST version).
- Real iPhone / Safari (wheel momentum scrolling, Home Screen app), Windows test run, two real devices end to end.
- Whether any 1.2.5 device actually has `tl_clgver` entries (only that device's storage can tell; the 1.2.7 app will process them).
- PostgREST's handling of the new column error (`42703`) is assumed from its documented behaviour; the app falls back on either that code or the message.
