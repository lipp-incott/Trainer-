# SQL migration for Library 1.2.6: exact install, staging verification, rollback

**What it is.** One new database function, `mark_log_imported(client, log, seen_updated_at)`. Library 1.2.6 acknowledges a client workout *only* through this function. It marks a workout "received" only if it is still the exact revision the app imported; if the client saved a newer revision in the meantime it marks nothing and returns `false`, so the newer revision stays in your list. It changes **no table, column, row, policy, trigger or existing function**. The old two-argument function stays in place, so older app builds keep working.

**Why it is required.** The old function sets `imported_at = now()` with no revision check; a client save between your fetch and the acknowledgement made the newer revision invisible. This was reproduced on a real PostgreSQL 16 (check S1 below). If the new function is missing, 1.2.6 does **not** fall back to the old one: workouts are saved on the device, nothing is marked received, they stay in the list, and the app says what to install. Nothing is lost or duplicated in that state.

## Files (all in `sql/`)
| File | Purpose | Run where |
|---|---|---|
| `migrations/lib126_mark_log_imported_revision_safe.sql` | the migration (safe to run twice) | staging, then production |
| `staging/lib126_verify_in_staging.sql` | 10 checks; **always ends with an error on purpose** so nothing is saved | **staging only** |
| `migrations/lib126_rollback.sql` | drops only the new function | if needed |
| `migrations/lib126_optional_disable_legacy.sql` | optional later hardening (+ undo inside the file) | production, much later |
| `sandbox/` | the isolated PostgreSQL test I ran (not for Supabase) | not needed by you |

## 0. Before you touch anything: backups (production)
Never send me the database password, service-role key or any secret. You do all of this yourself.
1. **Supabase backup.** Dashboard, your project, Database, Backups. On a paid plan confirm a recent daily backup exists (or note the Point-in-time recovery time). On the free plan there is no downloadable backup, so do step 2 as well.
2. **Export the tables that matter** (Table Editor, open each table, Export as CSV): `workout_logs`, `client_links`, `profiles`, `published_programs`, `prescribed_workouts`, `tl_docs`. Keep the files somewhere safe. (Alternative on your own computer: `pg_dump "<your connection string>" --schema=public -f trainerlog-before-126.sql`. Use the connection string from Supabase settings; keep the password to yourself.)
3. **App backup.** On every coach device use the app's existing backup export and keep the file. The app also takes its own automatic backup before risky steps.
4. **Keep the current GitHub Pages files** (the 1.2.5 or earlier you have live now): download a copy of the repository (Code, Download ZIP) before replacing anything.

## 1. Staging (a separate Supabase project that has the same phase 0 to 6 SQL as production)
If you have no staging project: create a free Supabase project, run the existing SQL files in order (`phase0_client_app.sql`, `phase2_publish.sql`, `phase3_logs.sql`, `phase4_solo.sql`, `phase5_autosync.sql`, `phase6_hardening.sql`; copies are in `sql/sandbox/original/`). Do **not** reuse your production keys.
1. SQL Editor, new query, paste `lib126_mark_log_imported_revision_safe.sql`, Run. Expect "Success. No rows returned".
2. New query, paste `lib126_verify_in_staging.sql`, Run. It **will show an error: that is intended** (it makes the database undo its own test rows). Read the message. You need:
   `RESULT: 10 passed, 0 failed. ALL CHECKS PASSED`
3. If it says anything else, **stop**. Send me the whole message (it contains no secrets).
4. Optional app test against staging: see `docs/PUBLICATION_RUNBOOK_1.2.6.md` (real-device checks).

## 2. Production
Only after the staging result above and the real-device checks in the runbook:
1. Do section 0 again for production.
2. SQL Editor (production), paste and run `lib126_mark_log_imported_revision_safe.sql`.
3. Confirm in the SQL Editor: `select proname, pg_get_function_identity_arguments(oid) from pg_proc where proname='mark_log_imported';` returns **two** rows: `(p_client_id uuid, p_log_id text)` and `(p_client_id uuid, p_log_id text, p_seen_updated_at timestamp with time zone)`.
4. Only now upload the 1.2.6 app files (runbook).
(Do not run the staging verification script in production.)

## 3. Rollback
- **Database:** run `lib126_rollback.sql`. It removes only the new function. No data was ever changed, so no data restore is needed. After this, 1.2.6 is in its safe failure state (see above) until you re-run the migration.
- **App:** put the previous GitHub Pages files back (the copy from step 0.4). 1.2.5 and 1.2.4 also work with the migration installed or not installed (1.2.5 uses the new function when present and falls back to a re-read check when absent).
- **Optional hardening undo:** `grant execute on function public.mark_log_imported(uuid, text) to authenticated;`
- If anything looks wrong with data (it should not): restore from the backups in section 0.

## What was verified, where (see `docs/LIBRARY_126_CHANGES.md` for the full list)
Independently verified here on **PostgreSQL 16.15 with the real, unmodified phase 0, 2, 3, 4, 5, 6 SQL** on Supabase stand-ins (roles `anon`/`authenticated`, `auth.uid()`): `sql/sandbox/test_migration.py`, 23 checks, 0 failed. It includes: the old function's bug reproduced (S1); the migration applying twice; nothing else changing (functions, policies, triggers, rows identical); privileges; acknowledgement of the exact revision with a PostgREST-style timestamp string (S5); the race (S6, S7); true concurrency where the acknowledgement waits for the client's in-flight save and then refuses (S17); other coach / the client / anonymous refused; unfinished and unknown workouts; both call shapes; rollback restoring the exact prior state; the optional hardening and its undo.

**Not verified here (needs you):** the same script on a real Supabase project (`lib126_verify_in_staging.sql`), because I have no access to your Supabase and must not use it. Differences between Supabase and my stand-ins (extra triggers on `auth.users`, the exact `auth.uid()` source) are the reason the staging run is mandatory. If your project has a trigger on `auth.users` that creates profiles automatically, the staging script's test inserts may fail with a duplicate profile error; that only means the script needs a small change, nothing is saved either way.
