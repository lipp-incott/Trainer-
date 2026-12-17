# Isolated database test (not for Supabase)
Runs the REAL Trainer Log SQL (`original/`, unmodified copies of phase 0, 2, 3, 4, 5, 6) plus the Library 1.2.6 migration on a throw-away PostgreSQL, using stand-ins for Supabase (`00_supabase_stubs.sql`).
Needs a PostgreSQL 14+ server you can create databases on, and Python with `psycopg2`.
    export PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres      # a superuser on a scratch server
    bash run_sandbox.sh                                       # builds database tl_sandbox and runs test_migration.py
Never point it at your Supabase project: it drops and recreates a database named `tl_sandbox` and truncates its tables.
