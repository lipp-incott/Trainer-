#!/bin/bash
# Builds the throw-away database tl_sandbox on the server named by PGHOST/PGPORT/PGUSER and runs the migration test.
set -e
: "${PGHOST:?set PGHOST}" "${PGPORT:?set PGPORT}" "${PGUSER:?set PGUSER}"
cd "$(dirname "$0")"
psql -qc "drop database if exists tl_sandbox" -d postgres; psql -qc "create database tl_sandbox" -d postgres
for f in 00_supabase_stubs.sql original/phase0_client_app.sql original/phase2_publish.sql original/phase3_logs.sql original/phase4_solo.sql original/phase5_autosync.sql original/phase6_hardening.sql; do
  psql -q -v ON_ERROR_STOP=1 -d tl_sandbox -f "$f" >/dev/null 2>&1 || { echo "setup failed in $f"; exit 1; }
done
python3 test_migration.py
