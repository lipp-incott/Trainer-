# Library 1.2.7 production release runbook

Approved: ChatGPT approved round 3, commit `0cf2fb5`. The owner authorized production without staging (D-012, 2026-12-18).
Who runs it: the owner, in the Supabase dashboard of the **LIVE** project `clcgjcjitukirxtwhpay` and on GitHub. Check the
project address in the browser bar, not only the PRODUCTION badge. Never share the database password or the service_role key.
Time needed: about 20 minutes. Pick a quiet time when no client is logging a workout, for example late evening.

Every SQL file is in this repository. Open it on GitHub, choose "Raw", select all, copy, and paste it into
**SQL Editor → New query** in the live project, then click **Run**.

## 1. Backups (before anything else)
1. **Database:** Supabase → Database → Backups. Note the time of the latest daily backup. If your plan has no backups, do the export in 1.2 anyway.
2. **Tables:** Table Editor → open each table → Export → CSV: `workout_logs`, `client_links`, `profiles`, `published_programs`, `prescribed_workouts`, `tl_docs`. Keep the six files.
3. **Coach app data:** on each coach phone, use the coach app's backup (the **Backup** button) to save a backup file (.json).
4. **App files:** nothing to do. The current 1.2.6 files stay in GitHub history (commit `6f8299f` on `main`), and they are also in `Trainer-Log-Library-1.2.6.zip`.

## 2. Permission check (read-only)
Run `sql/production/lib127_grants_check_readonly.sql`.
- Expected: the first row says **`unexpected: 0`**.
- Anything else: **STOP. Do not migrate.** Send the whole result to Claude. Nothing has changed yet.

## 3. Preflight (read-only)
Run `sql/production/lib127_preflight_readonly.sql`. **Save the result** (screenshot), because step 5 compares against it.
- Expected: the row `1.2.6 function mark_log_imported(uuid,text,timestamptz)` shows the function name, and `1.2.7 already installed?` says `no`.
- `MISSING` on the 1.2.6 function line: **STOP**, and send the result to Claude.

## 4. Migration (the only step that changes the database)
Run `sql/migrations/lib127_revision_guard.sql`.
- Expected: **"Success. No rows returned"**.
- Any error: **STOP**. Don't publish, and send the error to Claude before doing anything else. The migration is safe to run again, and the rollback in step 5 restores the earlier state.

## 5. Postflight (read-only)
Run `sql/production/lib127_postflight_readonly.sql`.
- Every value in the `ok` column is **true**.
- `fingerprint` is **identical** to the one from step 3, which means no workout data or time changed.
- `rows marked re-check (imported_rev 0)` **equals** `acked` from step 3. It can be lower only if a client saved a workout in between.

**If any of these fails, this is the rollback point:**
1. Run `sql/migrations/lib127_rollback.sql`. Expect "Success".
2. Run the preflight (step 3) again. The `fingerprint` must equal the first one, and the result must say `1.2.7 already installed? no`.
3. Do **not** publish the app. Send both results to Claude. The live 1.2.6 app keeps working throughout.

## 6. Publish the app (only after step 5 passed)
Merge the release pull request named in the hand-over message (`main` ← `claude/project-thread-101udd`). It changes `index.html` and `client/app.html` to the approved builds. `client/index.html`, `ex/` and `gv/` are unchanged. GitHub Pages updates within a few minutes.
If you prefer uploading by hand: use `release-1.2.7/index.html` and `release-1.2.7/client/app.html` from the project files, with the same paths in the repository.
Expected SHA-256 values:
```
1c684d707ef3cdeea337532b2e51d6cbc549907c183ccf49f3ad4daa9a2607ec  index.html
5313faf47236c26a9576452683fed5c0fe76308a59bd87c5abdcb56819194ed3  client/app.html
f8ad3dcac4ce28b0abd3c49537e98cf4f86e9e56fdbf31d01917e537be5b2474  client/index.html (unchanged)
```

## 7. Confirm
1. Tell Claude it is merged. Claude checks the files on `main` against the hashes above and updates the project documents.
2. On the coach phone: open the app and reload once. The first sync re-checks older workouts. Most are confirmed silently. Any it cannot confirm appear in "Updates needing review", which is expected and loses nothing.
3. On a client phone: finish or edit one workout, then sync the coach app. The workout should arrive once.

## If something is wrong after publishing
- **App problem:** revert the release pull request on GitHub (the "Revert" button), or upload the 1.2.6 files again. The 1.2.6 app works with the 1.2.7 database, so the database can stay as it is.
- **Database problem:** run `sql/migrations/lib127_rollback.sql`. It restores the exact 1.2.6 functions and permissions. The 1.2.7 app falls back automatically (tested).
