# Library 1.2.7 review package (proposed corrective update; NOT published, NOT installed in Supabase)

Round 2 (after the first ChatGPT review): see "Review round 2" at the top of `LIBRARY_127_CHANGES.md`. Start with `LIBRARY_127_CHANGES.md` (answers to the eight review items, evidence table, what was not verified).

- `../../sql/migrations/lib127_revision_guard.sql` the migration; `lib127_rollback.sql`; `lib127_legacy_emergency_reenable.sql` (emergency only; the legacy function is retired at release)
- `../../sql/staging/lib127_verify_in_staging.sql` 13 self-reverting checks for the STAGING project
- `../SQL_MIGRATION_1.2.7.md` install order, staging, legacy retirement, rollback
- `app-code/` the patch script, the new engine, and the full 1.2.6 -> 1.2.7 diffs of both apps (the app files themselves are not in this package)
- `tests/lib127_test.py` new browser suite (47 checks); `p121_backend.diff` mock changes
- `../../sql/sandbox127/` database scripts: `repro_126.py` (problems on unmodified 1.2.6), `compare_options.py` (item 2), `test_migration_127.py` (49 checks). They run as-is next to `../../sql/sandbox/` (Supabase stand-ins and the unmodified phase 0-6 SQL): `PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres python3 sql/sandbox127/test_migration_127.py` on a scratch PostgreSQL 14+ (never Supabase).
- `../../sql/e2e127/` **end-to-end run** (44 checks): real PostgreSQL + real PostgREST 12.2.3 + a local Supabase-Auth stand-in, the unmodified 1.2.4/1.2.5/1.2.6/1.2.7 apps in Chromium with simulated coach and client accounts: 1.2.6 usage, migration, old copies, reconciliation, a real race, API security, rollback, re-apply. See its README.
- `raw/` unedited output of every run quoted in the report.

Also included because the repository lacked them and the 1.2.6 app's error message points to them: the 1.2.6 migration, rollback, optional hardening and staging check, and `docs/SQL_MIGRATION_1.2.6.md`.
No secrets, no client data, no service_role key.
