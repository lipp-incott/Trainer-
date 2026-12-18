# Library 1.2.8 — rollback procedure and post-deployment smoke tests

## Rollback target (verified 2026-12-18)
- Commit: `main` at `c7d5e41` (Library 1.2.7 release + docs), live today.
- Files: `index.html` 1c684d707ef3cdeea337532b2e51d6cbc549907c183ccf49f3ad4daa9a2607ec, `client/app.html` 5313faf47236c26a9576452683fed5c0fe76308a59bd87c5abdcb56819194ed3, `client/index.html` f8ad3dcac4ce28b0abd3c49537e98cf4f86e9e56fdbf31d01917e537be5b2474 (unchanged by 1.2.8).
- Spare copies with the same hashes: project files `release-1.2.7/` (index.html, client/app.html, SHA256SUMS.txt).
- **No database change in 1.2.8, so rollback needs no SQL.** 1.2.7 apps already run on today's database.

## Rollback steps
1. On GitHub, revert the release merge commit on `main` (Claude can open the revert PR; the owner merges it), **or** upload the three files above over the 1.2.8 ones.
2. Wait for the GitHub Pages deployment to finish (Actions tab, ~1 min), then up to 10 minutes for the browser cache.
3. Run the smoke tests below. Data logged with 1.2.8 stays valid in 1.2.7 (same stored shapes; device-only settings such as swipes or the video cache are ignored by 1.2.7).

## Post-deployment smoke tests (after publish, and after any rollback)
1. GitHub: `main` shows the expected commit; the Pages deployment for it succeeded.
2. File hashes on `main` match the release report (Claude checks via the GitHub API).
3. Test coach signs in on a phone; client list loads; no error toast.
4. Test client signs in; prescribed workout opens; log one set; finish.
5. Coach sees that workout once, with the right values.
6. Settings: swipes are off by default; the how-to video plays for an approved exercise (if any are included); other exercises show their usual pictures.
7. Phone Back closes a sheet and stays in the app.
If 3–5 fail, roll back.
