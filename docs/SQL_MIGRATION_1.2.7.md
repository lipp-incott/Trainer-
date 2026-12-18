# SQL migration for Library 1.2.7: install, staging verification, legacy retirement, rollback

**Status: proposed. Not installed anywhere except a throw-away local PostgreSQL 16.15. Do not run in production without the owner's approval.**

## What it changes (`sql/migrations/lib127_revision_guard.sql`)
| Change | Kind |
|---|---|
| `workout_logs.rev bigint not null default 1` and `workout_logs.imported_rev bigint` | 2 new columns (constant default, no table rewrite). Existing rows: `rev=1`; `imported_rev=0` ("acknowledged before 1.2.7, not verified") for every row that looks acknowledged; `NULL` for rows that are waiting. No other column of any row changes. |
| `guard_logs()` | replaced: same rules, plus server-owned `rev`, strictly increasing `updated_at` (`greatest(clock_timestamp(), previous updated_at + 1µs, imported_at + 1µs)`), and a coach may change `imported_at`/`imported_rev` only through the acknowledgement functions. |
| `mark_log_imported_rev(client, log, seen_rev)` | new: compare-and-set on the integer revision (used by the 1.2.7 app). |
| `mark_log_imported(client, log, seen_updated_at)` (1.2.6) | replaced with the same behaviour; also sets `imported_rev`, passes the new guard, is counted. |
| `mark_log_imported(client, log)` (legacy) | **retired at release**: `execute` revoked from `authenticated`. Its body is replaced so that if it is ever re-enabled (`lib127_legacy_emergency_reenable.sql`) its acknowledgements are recorded as unverified (`imported_rev 0`). The previous permission is saved and restored by the rollback. |
| `tl_schema_backup`, `tl_ack_calls`, `tl_ack_note()` | new private objects: RLS on, no grants to `anon`/`authenticated`. The backup holds the exact previous definitions for rollback; `tl_ack_calls` shows which acknowledgement each trainer account still uses (`legacy`, `seen_updated_at`, `rev`). |

Policies, other triggers, other functions and all grants are unchanged (checked: `test_migration_127.py` U3, U4, U5).

## Order of work
0. **Backups**, exactly as in `SQL_MIGRATION_1.2.6.md` section 0 (Supabase backup or CSV export of `workout_logs`, `client_links`, `profiles`, `published_programs`, `prescribed_workouts`, `tl_docs`; app backup on every coach device; ZIP of the current GitHub Pages files). Never share the database password or service-role key.
1. **Staging** (project `yrwreiwxaptqrupeolbs`, check the address bar, not only the badge):
   1. SQL Editor, new query: paste `lib126_mark_log_imported_revision_safe.sql` only if staging does not have it yet. Then paste `lib127_revision_guard.sql`, Run. Expect "Success. No rows returned". Run it a second time (it must also succeed).
   2. New query: paste `sql/staging/lib127_verify_in_staging.sql`, Run. It **ends with an error on purpose** (undoes its test rows). You need `RESULT: 13 passed, 0 failed. ALL CHECKS PASSED`.
   3. Run `lib126_verify_in_staging.sql` again too; it should still report 10 passed (it does on the local PostgreSQL 16.15 with 1.2.7 installed; not yet run on Supabase).
   4. Load the 1.2.7 STAGING app build against staging and do the device checks in "Real-device checks" below.
2. **Production**, only after ChatGPT approval and the owner's final go (staging skipped by D-012). LIVE project `clcgjcjitukirxtwhpay`; check the address bar.
   - **A. Read-only check before:** paste `sql/production/lib127_preflight_readonly.sql`, Run, save the result. Stop if the 1.2.6 function line says MISSING.
   - **B. Migration:** paste `sql/migrations/lib127_revision_guard.sql`, Run. Expect "Success. No rows returned".
   - **C. Read-only check after:** paste `sql/production/lib127_postflight_readonly.sql`, Run. Every `ok` is true; `fingerprint` equals A's (no workout data or time changed); `rows marked re-check` equals A's `acked` (it can be lower only if a client saved in between). If anything is off: run `lib127_rollback.sql`, then A again (its fingerprint must equal the first one).
   - **D.** Publish the 1.2.7 app files (index.html, client/app.html; client/index.html unchanged), then check their SHA-256 on GitHub Pages.
   Both read-only scripts were run here around the migration and the rollback inside read-only transactions as a non-superuser owner: fingerprints identical, all checks true (`docs/1.2.7-review/raw/round3/production_scripts_on_local.txt`, `sql/production/test_production_scripts.py`).
   The 1.2.6 app keeps working before and after the migration, and the 1.2.7 app works before and after it (it falls back to the 1.2.6 acknowledgement automatically), so the order is forgiving. Database first is still recommended: it closes the race for the 1.2.6 app copies that are still open.

## Staging verification plan (in this order; record each result in PROJECT_STATUS.md)
**Owner decision 2026-12-18 (DECISIONS.md D-012): the staging SQL step is skipped for 1.2.7.** Go from step 0 (backups) straight to step 2 (production), after ChatGPT approval and the owner's final go. In production, before the migration, run the read-only count in plan step 1 and keep the number; after it, run the read-only query in plan step 3 (the `0` count must equal that number) and the two confirmation queries in step 2.2. If anything is off: `lib127_rollback.sql` (section Rollback). Never run `lib127_verify_in_staging.sql` in production (it writes test rows).

**Automated since round 2:** steps 4, 5 and 7 and the first real-device check below are covered by `sql/e2e127/run_e2e.py` (real PostgREST, the real apps, simulated coach and client accounts; 44/44, see `docs/1.2.7-review/LIBRARY_127_CHANGES.md`). What still needs the real staging project is the SQL on Supabase itself: steps 1-3 (three SQL editor pastes and two read-only queries, no phones). Whether that remains a release gate is the owner's decision; the project rule today is "test database changes on staging first".
1. Read-only, staging and production: `select count(*) filter (where imported_at is not null and updated_at<=imported_at) as acked, count(*) filter (where imported_at is null or updated_at>imported_at) as waiting from public.workout_logs where status='finished';` (tells how many rows the re-check will cover).
2. Staging: migration twice → `lib127_verify_in_staging.sql` (13/13) → `lib126_verify_in_staging.sql` (10/10).
3. Staging, read-only: `select imported_rev, count(*) from public.workout_logs group by 1;` → the `0` count equals `acked` from step 1.
4. Staging app (1.2.7 STAGING build), coach device that already holds the staging workouts: first sync → no review items for workouts it holds; `select count(*) from workout_logs where imported_rev=0;` falls to the number of workouts belonging to clients not in that app.
5. Staging, hidden-revision drill with test accounts: before migrating staging, have the client edit a finished workout and acknowledge it with an old (1.2.4) copy so the edit is hidden; after migrating, the 1.2.7 coach app must show it in "Updates needing review".
6. Real-device checks below.
7. Rollback drill on staging: `lib127_rollback.sql`, confirm the 1.2.7 app falls back (still imports, no errors), re-apply the migration.

## Real-device checks (need the owner)
- Coach phone + client phone on staging: client finishes a workout, coach imports it once; client edits it within 48 h, coach gets it again once.
- Coach opens Rest timer during a workout with a prescribed rest; close; confirm the prescribed rest still shows. Turn timer off and on; confirm saved times. Flick each wheel (momentum) and confirm the value where it stops is saved; move both wheels quickly one after the other and confirm both save. (Automated tests simulate pointer and scroll events in Chromium; real iOS Safari touch and momentum are not covered.)

## Reconciliation of acknowledgements made before 1.2.7
A pre-1.2.7 acknowledgement proves nothing about which revision the trainer saw (the race, the legacy function, direct updates). The database cannot tell a genuine acknowledgement from one that hid a revision, so the migration trusts **none** of them: every row that looks acknowledged gets `imported_rev = 0`. On each sync the 1.2.7 coach app re-checks those rows against what the device actually holds:
- the device recorded exactly that revision, or holds exactly that content, or dismissed exactly that content → verified by revision number; nothing changes on the device;
- anything else (the revision may never have reached the device) → held in **"Updates needing review"** (saved and checked on the device first) and then verified; never applied automatically, never used to bring back a workout deleted on the device;
- client not in this app → left for later.
A new client edit of a `0` row becomes an ordinary waiting revision. Old app copies (timestamp rule) see exactly what they saw before the migration.
What this cannot do: if the only device that ever held a workout is gone, the re-check runs on whichever 1.2.7 device syncs first, and anything that device lacks is held for review there (nothing is lost; the trainer decides).

## Legacy two-argument function: retired at release (item 4, revised after review)
Who called it: only Library **1.2.4 or older** app copies (1.2.5 only when the 1.2.6 function is missing; 1.2.6 and 1.2.7 never).
Compatibility consequences, tested with the real 1.2.4 and 1.2.5 files against a mocked 1.2.7 database (`lib127_test.py` L1, L2):
- **1.2.4 or older copy:** its acknowledgement gets "permission denied". The workout is still saved on that device (once); nothing is marked received in the cloud; it shows its old "run phase3_logs.sql" notice. A 1.2.7 device later imports it normally. Update that device.
- **1.2.5 copy:** unaffected (uses the 1.2.6 function).
- **1.2.6 copy:** unaffected.
- Emergency only: `lib127_legacy_emergency_reenable.sql` (and how to retire it again). Re-running the migration retires it again.
`tl_ack_calls` still shows which acknowledgement each trainer account uses (`seen_updated_at` = 1.2.5/1.2.6 copies still open, `rev` = 1.2.7).

## Rollback
- **Database:** `lib127_rollback.sql` restores the three saved definitions and their exact permission lists (round 3; `sql/sandbox127/test_rollback_permissions.py` 8/8), and drops the new function, columns, helper and private tables. Workout data is untouched (`updated_at` values written meanwhile are ordinary timestamps). Checked: R1–R5 (catalog identical to before 1.2.7; rows identical; re-install works afterwards).
- **App:** put the 1.2.6 files back. 1.2.7 also works on a rolled-back database (falls back to the 1.2.6 function; checked R1, R4 in `lib127_test.py`).
- Order for a full rollback: app first (or either), then database.
