# SQL migration for Library 1.2.7: install, staging verification, legacy retirement, rollback

**Status: proposed. Not installed anywhere except a throw-away local PostgreSQL 16.15. Do not run in production without the owner's approval.**

## What it changes (`sql/migrations/lib127_revision_guard.sql`)
| Change | Kind |
|---|---|
| `workout_logs.rev bigint not null default 1` and `workout_logs.imported_rev bigint` | 2 new columns (constant default, no table rewrite). Existing rows: `rev=1`; `imported_rev=1` only where the row was already acknowledged and not edited since. No other column of any row changes. |
| `guard_logs()` | replaced: same rules, plus server-owned `rev`, strictly increasing `updated_at` (`greatest(clock_timestamp(), previous updated_at + 1µs, imported_at + 1µs)`), and a coach may change `imported_at`/`imported_rev` only through the acknowledgement functions. |
| `mark_log_imported_rev(client, log, seen_rev)` | new: compare-and-set on the integer revision (used by the 1.2.7 app). |
| `mark_log_imported(client, log, seen_updated_at)` (1.2.6) and `mark_log_imported(client, log)` (legacy) | replaced with the same behaviour; they also set `imported_rev`, pass the new guard, and are counted. |
| `tl_schema_backup`, `tl_ack_calls`, `tl_ack_note()` | new private objects: RLS on, no grants to `anon`/`authenticated`. The backup holds the exact previous definitions for rollback; `tl_ack_calls` shows which acknowledgement each trainer account still uses (`legacy`, `seen_updated_at`, `rev`). |

Policies, other triggers, other functions and all grants are unchanged (checked: `test_migration_127.py` U3, U4, U5).

## Order of work
0. **Backups**, exactly as in `SQL_MIGRATION_1.2.6.md` section 0 (Supabase backup or CSV export of `workout_logs`, `client_links`, `profiles`, `published_programs`, `prescribed_workouts`, `tl_docs`; app backup on every coach device; ZIP of the current GitHub Pages files). Never share the database password or service-role key.
1. **Staging** (project `yrwreiwxaptqrupeolbs`, check the address bar, not only the badge):
   1. SQL Editor, new query: paste `lib126_mark_log_imported_revision_safe.sql` only if staging does not have it yet. Then paste `lib127_revision_guard.sql`, Run. Expect "Success. No rows returned". Run it a second time (it must also succeed).
   2. New query: paste `sql/staging/lib127_verify_in_staging.sql`, Run. It **ends with an error on purpose** (undoes its test rows). You need `RESULT: 11 passed, 0 failed. ALL CHECKS PASSED`.
   3. Run `lib126_verify_in_staging.sql` again too; it should still report 10 passed (it does on the local PostgreSQL 16.15 with 1.2.7 installed; not yet run on Supabase).
   4. Load the 1.2.7 STAGING app build against staging and do the device checks in "Real-device checks" below.
2. **Production**, only with the owner's approval and after step 1 passed:
   1. Run `lib127_revision_guard.sql` in production.
   2. Confirm: `select column_name from information_schema.columns where table_name='workout_logs' and column_name in ('rev','imported_rev');` returns 2 rows, and `select to_regprocedure('public.mark_log_imported_rev(uuid,text,bigint)');` is not empty.
   3. Then publish the 1.2.7 app files.
   The 1.2.6 app keeps working before and after the migration, and the 1.2.7 app works before and after it (it falls back to the 1.2.6 acknowledgement automatically), so the order is forgiving. Database first is still recommended: it closes the race for the 1.2.6 app copies that are still open.

## Real-device checks (need the owner)
- Coach phone + client phone on staging: client finishes a workout, coach imports it once; client edits it within 48 h, coach gets it again once.
- Coach opens Rest timer during a workout with a prescribed rest; close; confirm the prescribed rest still shows. Turn timer off and on; confirm saved times. Then move the wheel by hand and confirm it saves (iOS Safari momentum scrolling is not covered by the automated tests).

## Retiring the legacy two-argument function (item 4)
Who still calls it: only Library **1.2.4 or older** app copies (1.2.5 uses it only when the 1.2.6 function is missing; 1.2.6 and 1.2.7 never call it).
1. After 1.2.7 is live, open and reload the app on every trainer device.
2. Check weekly: `select fn, calls, first_call, last_call from public.tl_ack_calls order by fn;` (SQL Editor; this table is not reachable from the app).
3. When there has been **no `legacy` row activity for 14 days after the 1.2.7 release date** and `rev` calls are appearing, run `lib127_disable_legacy.sql` (staging first).
4. Effect on a forgotten old copy: its acknowledgement gets "permission denied". 1.2.4 then shows "Imported. Run phase3_logs.sql…" and keeps the workout locally; nothing is marked received in the cloud, so the newest app still sees it. Nothing is deleted.
5. Undo is inside the file (`grant execute … to authenticated`). Re-running the 1.2.7 migration does **not** silently re-enable it (checked, D2).

## Rollback
- **Database:** `lib127_rollback.sql` restores the three saved definitions exactly, and drops the new function, columns, helper and private tables. Workout data is untouched (`updated_at` values written meanwhile are ordinary timestamps). Checked: R1–R5 (catalog identical to before 1.2.7; rows identical; re-install works afterwards).
- **App:** put the 1.2.6 files back. 1.2.7 also works on a rolled-back database (falls back to the 1.2.6 function; checked R1, R4 in `lib127_test.py`).
- Order for a full rollback: app first (or either), then database.
