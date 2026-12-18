# Library 1.2.7 end-to-end test (automated stand-in for the manual staging checks)

This runs the real coach and client apps, unmodified, in Chromium against a real database API, signed in as simulated
coach and client accounts. No Supabase project is touched, and nothing leaves the machine.

## What runs
| Piece | What it is | How close to Supabase |
|---|---|---|
| Database | PostgreSQL 16, throw-away database `tl_e2e` | Same SQL files as live: `sandbox/original/phase0…6`, the 1.2.6 migration, then the 1.2.7 migration, rollback and re-apply. All of them run as `supa_postgres`, a **non-superuser** owner with BYPASSRLS, like Supabase's `postgres` role in the SQL editor. Supabase's default grants (new tables and functions open to `anon`/`authenticated` unless revoked) are reproduced, so every revoke in our SQL is tested for real. |
| API | Real **PostgREST 12.2.3** (`db-max-rows 1000`, schema reload by `NOTIFY pgrst`, as Supabase does) | Same program Supabase runs for `/rest/v1`. Real JWT checks, real roles, real row level security. |
| Sign-in | Small stand-in for Supabase Auth (`stack.py`) | Issues HS256 tokens with `sub`, `role=authenticated`, `exp`, like Supabase. Password sign-in, refresh, invite-only (sign-up refused). |
| Apps | Unmodified 1.2.4, 1.2.5, 1.2.6 and 1.2.7 files | Every request to `https://clcgjcjitukirxtwhpay.supabase.co` is answered locally: `/auth/v1` by the stand-in, `/rest/v1` forwarded byte for byte to PostgREST. Any other request fails the run (E42). |
| `tl_docs` | `02_tl_docs_standin.sql` | The real table predates the repository SQL; the stand-in has the columns and conflict key the app uses and owner-only row level security. |

## The story it checks (44 checks, `run_e2e.py`)
1. **Live today (1.2.6 DB + 1.2.6 apps):** the coach signs in through the app's sign-in sheet and adds the device data; creates an invite; shares the program; the client opens the invite link, signs in, is linked; the client finishes workouts in the client app; the coach app imports and acknowledges them; a client edit after import comes through once. A hidden revision (the 1.2.6 race outcome, reproduced for real in `sandbox127/repro_126.py`) is placed on one workout, a Library 1.2.5 "check again" entry on the coach device, and a second coach and client are linked.
2. **1.2.7 migration:** no workout data or times change; acknowledged rows marked "check again"; the old 1.2.6 client app keeps saving and editing; Library 1.2.4 and 1.2.5 coach copies and the 1.2.6 coach app keep working (1.2.4 can no longer mark workouts received, by design).
3. **1.2.7 apps on the same devices:** the 1.2.5 entry is resolved; reconciliation confirms identical workouts silently and holds the hidden revision for review (never overwrites silently); normal import by revision number; a real **race** (the coach app's acknowledgement is parked while the client edits the workout in the client app) ends with the newer revision imported and acknowledged once; security through the real API with real tokens; rest timer settings survive the cloud round trip.
4. **Rollback:** data unchanged; the exact 1.2.6 functions and permissions restored; the 1.2.7 coach app falls back automatically; the 1.2.6 app works.
5. **Re-apply:** data unchanged; reconciliation runs again without new review items; every workout is on the coach device exactly once.

## Run it (Linux)
```
# PostgreSQL 16 superuser on a scratch server (PGHOST/PGPORT/PGUSER), Python 3 + playwright with Chromium
curl -LO https://github.com/PostgREST/postgrest/releases/download/v12.2.3/postgrest-v12.2.3-linux-static-x64.tar.xz && tar xf postgrest-*.tar.xz
# app copies: TL_WWW/v127 = 1.2.7 app folder (index.html, client/), v126 = 1.2.6 app folder,
#             v125/index.html and v124/index.html = baseline125/index.html and baseline124/index.html from the release ZIP
PGRST_BIN=./postgrest TL_WWW=/path/to/www python3 sql/e2e127/run_e2e.py
```
It exits 0 only if every check passed. It drops and recreates the database `tl_e2e` and creates roles `authenticator` and `supa_postgres` on that server; never point it at Supabase.

## What this cannot show (needs the real Supabase project or a real device)
See "Not verified" in `docs/1.2.7-review/LIBRARY_127_CHANGES.md`.

## 1.2.8 candidate

`TL_NEW=v128` runs every "newest app" step with the app in `$TL_WWW/v128/` (a checkout of `release/1.2.8`: `index.html`, `client/`). 1.2.8 has no database change so far, so this is the real deployment case: 1.2.8 apps on the 1.2.7 database, alongside 1.2.4–1.2.6 apps. Use `PGHOST=127.0.0.1`, not a socket folder (PostgREST's connection string is built from it).
