# Program import: release preparation (PR 27)

Status 2026-12-22: ChatGPT reviewed and approved the corrected PR 27 (reported by the owner). PR 28 (standard names, week grid, Day labels) was then integrated as the owner asked: release candidate 2. **Not merged, not published.** ChatGPT has not reviewed this integration yet. The owner approves the visual preview, tests on an iPhone (IPHONE_CHECKLIST.md) and gives the release approval.

## Files that change on the live site

| File | SHA-256 |
| --- | --- |
| index.html | 5eb49d35e6997b1a0197e6bc0d42979d274f72faecd6e7d1a5d5730f5e117dcc |
| client/app.html | eb58051515b1b9420a10a6a475c643d2b3d3e00d9631eb1dbb5185f2cc4378ec |
| tools/program-import/engine.js (new) | 709bff1f3ad39447e4d293d1d366df09be967a1fb5374cc0fcf09615a1b3ea87 |
| tools/program-import/reader.js (new) | da3ef7a4e83e35a85eebf0265732931230df517ca93996e7e8bdd2f260982236 |

client/index.html is unchanged. No SQL.

## Evidence

Full regression on exactly these app files: 2,264 passed, 0 failed, 54 suites; PR 28 module tests 5 of 5 (raw/gate.txt). Client app rebuild identical, release check clean. WebKitGTK 2.52 (not iOS Safari): import, save, assign, recalculate pass, on the release candidate and on the test version.

Not verified: a real iPhone, the owner's real workbook, Windows, VoiceOver, live Supabase.

## Test version

`python tools/program-import/build_test_version.py <folder>` makes it from index.html. Differences, and no others: no cloud address or key, own storage names, a TEST VERSION mark, one invented client, reader and engine inside the page. It is not a file for the live site.

## Publishing, after the owner's approval

1. Check that `main` is still febb673. If not, merge it into the branch and rerun the affected tests.
2. Merge PR 27. GitHub Pages publishes `main`.
3. Compare the four hashes above with the merged files and open the live app once.
4. With a test client: share an imported program, start a workout in the client app, recalculate, share again.

## Rollback

Rollback point: `main` febb673 (state before the merge): index.html ac16739f5ce61060ba4bc3ba602a3936a8f7d2ee1fdd615ee7689b9d9fafa1e5, client/app.html 4d82930d95d971f4f99baca69b89915b9f3eff0cd5c8d17257db5290ef3f2388. Revert the merge, or restore these two files. No SQL.

After a rollback the older app shows an imported program as its first week repeated and does not know the other weeks. Do not edit or share imported programs from it. Programs made in the app are not affected.
