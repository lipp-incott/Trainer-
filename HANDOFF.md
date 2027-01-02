# Trainer Log — AI workstream handoff

## Start of every session

1. Read PROJECT_STATUS.md, ROADMAP.md, CHANGELOG.md, DECISIONS.md and this file.
2. Check the latest relevant Git branch and exact commit; confirm the workstream scope with the owner.
3. Identify parallel work and avoid editing another thread's files without coordination.
4. State any capability, access or test limitations explicitly. Never imply a live deployment or test occurred if it did not.

## Roles

- Product owner: final scope, design and production approvals.
- ChatGPT technical lead: independent code review, QA, architecture and copy-ready implementation prompts; no production modifications without approval.
- Main Claude developer: approved implementation, isolated fixes, tests, migrations, release artifacts.
- Dedicated UX thread: read-only Phase 22 audit and plan until scope/baseline approved.
- ChatGPT media thread: original exercise media and animation standards, mapping and integration design.
- Exercise research thread: catalog consistency, definitions and identity-safe proposals.

## Workstream handoff template

Copy this block for every milestone or transfer:

- Date/time:
- Workstream / phase:
- Status:
- Baseline branch + commit SHA:
- Scope and acceptance criteria:
- Completed changes:
- Changed files / proposed files:
- Tests executed (commands, environment, passed/failed counts):
- Evidence / artifact links / checksums:
- Tests not executed and why:
- Risks, migration and rollback:
- Open questions / approval needed:
- Dependencies / overlapping work:
- Recommended next task:
- Review owner:

## Coordination rules

- Use one canonical set of these files, kept with the GitHub project; update only facts supported by evidence.
- Prefer small reviewable branches/PRs, and don't overwrite another workstream's changes.
- Preserve exercise IDs, workout history and client compatibility unless a migration has been explicitly reviewed and authorized.
- No real client data, API secrets, private keys or production credentials in handoffs.
- Do not deploy, run live database migrations, or merge unreviewed changes without explicit owner approval.
- If documentation conflicts with actual code or Git history, flag the discrepancy and confirm the latest evidence rather than guessing.

## Handoff log

### 2026-12-29, 1.6.0 3D exercise demonstrations, release candidate (D-045 to D-048)

- **Own and corrected movements (D-055, 2027-01-01):** change `tools/demo3d/motions/moves.py` (new ones for the priority list: `moves_p1*.py`, `moves_p2.py`, `moves_p3*.py`, `halting.py`, D-056; reused motions: `reused.json`), build a draft with `originals.py UPSTREAM --good --out FOLDER --only id`, look at it, then build with mistakes into `media/demo3d/`. List it under `own` in candidates.json, drop its approval, run assets.py, embed.py, `tools/thumbnails/from_motion.py --only id`, its embed.py and build_client_app.py. Movements ending in `-tl1` have no row in mapping.json.
- **200 movements (D-050, 2026-12-30):** read docs/1.6.0-3d-player/BULK_IMPORT.md. Never edit candidates.json by hand any more: change mapping.json or review-queue.json, run import_bulk.py, then embed.py, build_client_app.py and review_doc.py. The owner's priority list is private: no counts, dates or ranks in this public repository. It was reconciled on 2026-12-31 (with the owner's answers on lunges and Arnold Press); now 207 movements.
- **Names and approvals of 2027-01-01 (D-057):** exercise definitions added in 1.6.0 carry `since:"1.6.0"` in `EXCAT.additions` and `testkit/data/exercise-catalog-1.2.json` (956 entries, ids `tl:`). `cxSync()` lets an account's own exercise with the same name win. Doubtful movements are in `tools/demo3d/flags.json` and have no approval; `tools/demo3d/review/checked.json` holds what the owner approved on Claude's check. Tests: names160_test, review3d160_test, bulk3d160_test.
- **Owner's review (D-051, 2026-12-31):** read docs/1.6.0-3d-player/OWNER_REVIEW.md. The owner decides in a private page; `tools/demo3d/review/apply.py` takes the decisions over. Approvals have a second hash, `identity`; a change of XC, of a permanent id or of a variation label can end one, then embed.py says which. Never re-pin an approval by hand to get it through: ask the owner. New other names go to `aliases.json` only with the owner's words.
- **Stronger shoulder mistakes and the short list (D-052):** `tools/demo3d/motions/shoulders.py` changes only the named mistakes inside a clip. Whoever changes a clip after the owner began reviewing adds it to `tools/demo3d/review/carry.json` (`from`, `again`) and runs `python3 tools/demo3d/review/carry.py COMMIT motion`, or the owner's decisions on that movement are lost. It binds the entry to exactly that replacement and refuses if anything else changed (D-054); never write `to` or `kept` by hand.
- **Approvals and corrections of 2026-12-31 (D-053):** 190 movements came in with `apply.py --checked` from `review/checked.json`; do not add to that list without the owner's words. Corrected motions: `motions/squats.py`, `pulls.py`, `seated.py` (need the pinned upstream checkout and numpy; `--check` rebuilds the original files first). The owner approved them on the short page (`review/build.py OUTDIR --small FILE`) at 19:03 UTC; the other 11 squats followed the Squat, as the page said (`more` in checked.json). Every imported exercise is approved in correct form; 576 mistakes are not. Tests that need an unapproved movement use `D3ONE` in p20_common.py, whatever is approved today.
- **After ChatGPT's final review (2027-01-02, D-060 to D-062):** (1) Never write `pref.exmap` directly and never read a number from it: `exmPut(name,i)`, `exmGet(name)`; the ids are in `pref.exmid`. New library entries may only be added at the end, and `EXM_N=926` (what 1.5.1 had) never changes. (2) The exercise page is `libS()`; the figure in it comes from `d3Hero()`/`d3On()`/`d3Page()` in tools/demo3d/app.js. No other kind of demonstration may come back (`lib128_media_test` reads the code of both apps). `python tools/demo3d/coverage.py` fails when an entry without a movement is not in docs/1.6.0-3d-player/NO_DEMONSTRATION.json. (3) **After every change of index.html: `tools/demo3d/shown.py`, then `tools/demo3d/embed.py`, then build_client_app.py.** If embed.py then names an exercise, its displayed name, instructions or names changed: ask the owner, do not re-pin.
- Base and rollback: main 2e77d7d (1.5.1 with the Cable Step Down hotfixes, merged in). Read docs/1.6.0-3d-player/README.md first. The app code is tools/demo3d/app.js; index.html gets it from tools/demo3d/embed.py. Never edit that block in index.html.
- Approved: 244 exercises and variations, 25 mistakes. A motion appears only through tools/demo3d/approvals.json (coach, owner, hash over files and metadata, D-048). Do not add approvals without both; general praise is not an approval.
- Mistakes: `mi` rows in candidates.json (from upstream data/catalog.json), `d3Miss` / `d3Form` in app.js, `form()` in entry.ts. Production needs an entry with id, words, coach, owner and its own hash in `mistakes` of the approval row.
- `d3Find(name, variation)` is the only way to a motion: exact stored name, id and variation. No fallback to the base exercise.
- Rebuilding player.js changes the hash of every motion, so approvals given before have to be repeated. Settle the player first, then review motions.
- Owner, 2026-12-29: Close grip on Lat Pulldown means the V-handle. The long-bar motion is removed and listed under `rejected` in candidates.json; embed.py refuses it.
- Owner, 2026-12-29: Neutral grip and Close grip Lat Pulldown are the same (D-046). The `jv` entry of Lat Pulldown in the `XC` table maps `neutral` to `close` when reading; stored ids stay. New code that compares variations must use `eV(entry)` or `vc(name, id)`, never `e.v` directly. Tests: latgrip160_test (30). The sync code is unchanged on purpose (pinned by phase22_test): a client correction with the other id on a record the coach tagged waits for review.
- Seen, not changed: in the client app the history sheet lists every variation under each variation tab (also in 1.5.0; `hRows` there ignores the variation).
- After a public release, changed files need a new `snapshot` folder name in candidates.json.
- Thumbnails (D-049): a list that shows an exercise wraps its finished thumbnail in `d3Th(html, storedName, variation)`; without an approved motion the html comes back unchanged. Always `d3Open` for the player. Do not use a class that the app styles already (`x` is the close button).
- Sheets: remove them only with `shClose()` or `shDrop()`. A sheet that holds something sets `b.free`. `b.keep` = closing redraws nothing below; `R()` and `shR()` mark it `dirty` when they run meanwhile. Checked in the source by thumb3d160_test S1.
- Loading: `d.run` marks an attempt; nothing after an `await` in `d3Load` may act without `live()`. Cleanup: always through `d3Stop`.
- Tests: demo3d160_test (120; TL_APP=coach, client or rest runs a part), thumb3d160_test (98; TL_SHOTS=dir saves screenshots). Not covered: real iPhone, Safari, Android, VoiceOver, live Supabase.
- Deadlift corrected (D-047) and approved. To change it, edit WAY in tools/demo3d/motions/deadlift.py, run it with an upstream checkout, update the hash in REVIEW_SHEET.md. assets.py leaves motions listed under `own` alone.
- Next: the owner's go, then merge PR 50. Rollback: main d9c4df0 (1.5.1), no SQL. Old records stay readable by 1.5.1. Later motions one by one with REVIEW_SHEET.md.

### 2026-12-29, 1.5.0 smart exercise search (D-043)

- Base main caa374e (rollback, no SQL). Files: index.html, client/app.html (generated), tools/search/ (new), build_client_app.py, search150_test.py and fixtures/search150_cases.json (new), run_all.py, expected_counts.json. Read docs/1.5.0-search/IMPLEMENTATION.md first.
- New search surface: `xsF(rows,text,{n:row=>storedName,tie})`. Do not write another matcher. `exAlHit` and `vHit` are gone.
- New words: edit tools/search/vocabulary.json, run embed.py, then build_client_app.py. Exercise names do not belong there; they go into `XC` or the catalog.
- New acceptance case: one line in fixtures/search150_cases.json, no code.
- `PKH` = tier and named variation of the last picker search; `PSV` still holds the chosen variation of selected rows. `xsWarm` prepares the index when a search field gets the focus. The index is in memory only.
- Review corrections (ChatGPT, 2026-12-29): `eq` in `xsF` also checks variations, `par:1` puts an approved exercise before its separate variation entries, tables read by name use `bare`/`ownV`. New lookup tables keyed by a name have to do the same.
- Not covered: a real iPhone, the owner's account data, live Supabase, Windows.
- First steps (D-044): read docs/1.5.0-onboarding/ONBOARDING.md. A new way to log a set must call `obSet1(id, saved)`, with saved true only if an open set was completed and stored. Change the timer or effort setting only through `rtSet`/`rpeSet`: they record the time that decides sync conflicts. A new tour step is one line in `obSteps`. New test suites start as an established user (`netguard.ESTABLISHED`).
- Next: ChatGPT's follow-up review of the PR, then the owner's approval. Do not merge before both.

### 2026-12-25, 1.4.9 exercise search (D-042)

- Base main b6bdf8e (rollback, no SQL). Files: index.html, client/app.html (generated), search149_test.py (new, 76), run_all.py, expected_counts.json; axis140, axis140_fixes, edit, hotfix142, libvar143 and lib12 tests use the new controls.
- Picker state is unchanged: `PF`, `PM`, `PE`, `PQ`, `PSEL`, `PSV`, `PRV`. New: `PFD` (the choice inside the filter sheet until Apply), `pkL(f)` (the exercises for a set of filters), `PFV` (the list open inside the sheet), `pkFs` / `pkFh` (sheet), `pkFb` (button), `pkc` (chips), `pkFc` (after a change). `#pkt` and `pkTb` are gone; the Add button is `#pkft button.p`.
- `sheet()` results can carry `b.after` (run after a redraw) and `b.back` (run when it closes, for the focus).
- `body.kbo` = a field is in use and the screen is at least 120 px shorter than the tallest seen at this width (`kbO`, called from `vvFix`). Only the exercise search uses it.
- `gxStart`: a downward pull inside `.axpk .sb` does not close the sheet while the search field has the focus.
- Not covered: a real iPhone keyboard, VoiceOver, live Supabase, Windows. Layout follows the owner's Option B mockup; differences on purpose: the 1.4.8 pictures and their charcoal edge, the app's own muscle groups, and Review beside the Add button.

### 2026-12-25, 1.4.8 light charcoal thumbnails (D-041)

- New picture package: `python tools/thumbnails/refresh.py FOLDER` (takes the mapped pictures, zooms in where the background is large), then embed.py, then build_client_app.py. Always start from the package's originals, not from media/thumbs/, which already holds zoomed pictures.
- Sizes: `.xth` (workout), `.pkr .xth` and `#ll .lr .th` (picker, Library); edge colour `--thb`; badge `.xmi`.
- Tests: `thumbs146_test` Z1 to Z4 check sizes, edge, badge and row height; `hotfix142_test` P5 has the new picker size. Evidence: docs/1.4.8-thumbnails/gate.txt. Not tested: a real iPhone.

### 2026-12-24, 1.4.7 isometric holds (D-038)

- A variation can have its own tracking type: `vt` in the `XC` table fills `XVT`; `xtOf(n,v)`, `isWT(n,v)`, `unitsOf(n,v)`, `fmtSet(n,x,v)` take the variation. New code that has a workout entry must pass `e.v`. `xvOff(e)` = an entry left out of weight records and charts of its exercise.
- `emPlan` compares the tracking type of the entries with the type they get, so a hold can go into the hold variation and never into plain sets.
- `vSet` asks before logged numbers change meaning and clears planned reps; `vtApply` refuses it.
- Rolling back to 1.4.6 after the holds are merged keeps all data, but 1.4.6 reads those seconds as reps in totals: undo the holds merge first (Library tools > Merge history).
- Tests: `holds147_test` (24). Evidence: docs/1.4.7-holds/gate.txt. Not tested: a real iPhone, the owner's account data.

### 2026-12-24, 1.4.6 exercise thumbnails (D-039)

- Pictures: media/thumbs/*.webp (181, 512 px). Table `XTD` in index.html is generated: edit tools/thumbnails/mapping.json, run `python tools/thumbnails/embed.py`, then `python testkit/tests/build_client_app.py`. A new revision (`XTV`) follows from the files, so caches refresh by themselves.
- Lookup: `xtFile(name, variation)`; own alias, then the table, then the names in `XC`. New `XC` entries are picked up without work here. An empty picture means: keep the old one.
- Tests: testkit/tests/thumbs146_test.py (33). lib128_media_test compares the clip layer with thumbnails switched off.
- Not tested: a real iPhone, live Supabase, the owner's account data. Known picture limits: some equipment edges are cropped, single-arm machine row has a lighter background.
- Rollback: main 2d77efe, no SQL.

### 2026-12-24, 1.4.4 exercise consolidation (D-037)

- No SQL. Files: index.html, client/app.html (generated), build_client_app.py (client lists skip old names), media/exercise-ids.json, catalog.json, consolidation144_test.py (new), older suites that expected the old names.
- `XC` is the one table: `to` standard name, `same`, `vr` (variation id to names), `lab` (label made only when merged), `hold` (shown, never selected), `own` (owner's list, also used for typing, search and import). Add future duplicates there.
- `xcList` finds rows, `xcPlan` adds counts and reasons through `emPlan(...,{xc:1})`, `xcApply` runs `exMigApply` for each row inside one backup and one save, and puts everything back if `xcPrint` or a count differs. The journals share `bt`; `xcUndo` undoes them together.
- `xcUse` keeps an account that has not merged yet on its old logged name, so new workouts do not split the history. `EXOWN` gives an exercise its own id when it only borrows a catalog definition.
- The old "Exercise library update" screen is no longer linked; its journals can still be undone in Merge history.
- Known limits: records stamped by an earlier merge are skipped and named; a client's phone keeps the old name in its own history until it logs the new one.
- Evidence: docs/1.4.4-consolidation/gate.txt. Not tested: a real iPhone, the owner's account data.

### 2026-12-24, 1.4.3 variations in the Exercise Library (D-036)

- `libVarH` / `libVarNew` / `libVarCount` in the library page; `vHit(n,q)` is the variation search, used by `libF` and `pkl`. Data: the existing `vOpts` and `pref.vx`, nothing new is stored.
- Added on top of PR 39: words across name and label, search in the picker, labels without Latin letters (they counted as duplicates of each other), and a message instead of "added" when the device has no room.
- Limits: in the client app adding needs a personal profile, as in a workout. A label the coach adds reaches a client once a shared program or workout uses it. The Library lists logged exercises plus the catalog additions, so a standard exercise nobody logged is only in the picker (as before).
- Rollback: main b665bbd, no SQL. Labels added in 1.4.3 are read by 1.4.2 too.
- Evidence: docs/1.4.3-library-variations/gate.txt (43 suites, 1929 checks passed, 0 failed). Suite: libvar143_test. Not covered: a real iPhone, live Supabase.

### 2026-12-24, 1.4.2 UI hotfix (D-035)

- Base main c0fe597 (rollback, no SQL). Files: index.html, client/app.html (generated), hotfix142_test.py (new), lib126_test.py and lib127_test.py (the timer checks now expect one global switch), run_all.py, expected_counts.json.
- `rtIsOff()` takes no exercise any more; `rtSet(off)` is the only place that changes it. The wheels' "None" is still a rest time of zero for that exercise, not a switch.
- A new exercise search field gets the attribute `data-s`, and its result rows go into `KBR`; the keyboard then behaves like in the others.
- `strS` lists `anEx(c)`, the same series the chart draws. Density rules are one block at the end of the styles ("1.4.2 density").
- Evidence: docs/1.4.2-ui/gate.txt. Not covered: the real iOS keyboard.

### 2026-12-23, 1.4.1 navigation hotfix (D-034)

- Base main e91d658 (rollback, no SQL). Files: index.html, client/app.html (generated), nav141_test.py (new), dash129_test.py (L24 reads the body's height), run_all.py, expected_counts.json.
- The body is the page's scroller; `html` never scrolls. `scrollY`, `scrollTo` and `scrollBy` are mapped to the body, so existing code works as before. Read page height from `document.body`, not `document.documentElement`. `lockB` only stops scrolling, it no longer makes the body fixed.
- Evidence: docs/1.4.1-nav/gate.txt. Targeted checks only, as the owner asked; the full regression was not run. The iPhone fault itself could not be reproduced here.

### 2026-12-22, 1.4.0 release candidate: PR 33 + 34 + 35 (data safety thread)

- Branch `claude/project-thread-vca9ab`, merged from 463db4b (33), 161f4cf (34), d694bea (35). Further 1.4.0 fixes go on this branch, not on the three old ones.
- Every local save goes through `svTry`: `tabMerge` (another tab's version, compared with the last state both knew, `STH` and `tl_tab`), then `svRaw`. A new code path that saves must use `sv()` or `svTry()`, never write the data key itself. Code that builds a new state from `db` and hands it to `applyDb` calls `tabMerge()` first (see `impGo`).
- Status: `SVF` = not stored here, `ACKF` = cloud confirmation not recorded; `stat` never shows "Synced" with either set.
- `sv()` in the client app now returns the result, as in the coach app (build_client_app.py). Sync fingerprint re-pinned for `sbSub` and `impGo`.
- Evidence: docs/1.4.0-rc/gate.txt. Not tested: real iPhone, live Supabase, WebKit, Windows.
- Next: ChatGPT's review, owner's approval, then merge this PR only and close 33, 34 and 35. IndexedDB is 1.4.1. Rollback: main c8d3669, no SQL; the older app leaves `tl_del`, `tl_tab`, `ownId` and packed recovery copies alone.

### 2026-12-22, 1.4.0 Axis redesign (D-030)

- Status: ready for ChatGPT's final review. Do not merge or publish before it. Branch `claude/project-thread-p6r9lq`, which continues `release/1.4.0-axis` (a2466db). Baseline and rollback: main c8d3669, no SQL.
- Changed: index.html, client/app.html (generated), client/index.html (colours only). Styles: the block "1.4.0 Axis" at the end of the style sheet. Code: the block starting at `AXV`: `axScope` (which client is open), `axFocus` (is the workout screen showing), `axDock` (draws the bottom bar), `axWork` / `axX` (workout page), `axTrain`, `axDet`, `axNext`, `axMoreV`; the picker is `pickS`, `pkNew`, `pkRev`, `pkAdd`.
- For new code: read the open workout with `axOpen(c)`; call `axI(id,j)` before writing to a set, because an untouched exercise has no `sl` yet; count sets with `axCnt(s)`.
- Tests: new suite axis140_test (83; K1 to K12 use the picker by keyboard and read the browser's accessibility tree). Suites that named the old tabs, the old Finish button or one-tap adding were adapted: gestures129, phase22, dash129, p20_ux, pers, pers2, navv2, coachnav, workflow, edit, lib12, heatmap129, catalog_retirement.test.mjs. No check was removed. lib122_isolation_test now waits for a running background check; it failed now and then on main too.
- Review corrections (D-031): `RT`/`RP` are the timer and question of the client on screen; the others wait in `RQ` by client (`rtUse`, `rtSync` on every redraw, `rtEnd` on Finish, `rpX` finds the set again after a reorder). Pass an owner to `rt(n,label,{c,s,e,k})`. `axResume` goes through `axLeave`. New totals must use `cW(s,e)` / `cSets(e,s)`, never `e.sl.length` or `e.s`. New workout rows go through `exU`. Tests: axis140_fixes_test.
- Results: docs/1.4.0-axis/gate.txt. Screens: docs/1.4.0-axis/.
- The phase22_test failure noted under PR 29 (weight stored in the reps field) is explained and fixed: `fx()` selected the field 30 ms later and took the focus back.
- Not verified: a real iPhone (safe areas, keyboard over the bottom bar, swipe feel, home-screen app), VoiceOver, live Supabase, Windows.
- The design package with its README was attached in the earlier chat and is not in this repository or the project files. This thread worked from the owner's written list and the code on the branch.

### 2026-12-22: PR 34, personal profile and sync safety (Claude, data safety thread)

- Branch `fix/personal-profile-sync-safety` from main c8d3669. Files: `index.html`, `client/app.html` (generated), `testkit/tests/client_overrides.js`, `build_client_app.py`, new `data_safety_test.py`, `run_all.py`, `expected_counts.json`, phase 22 sync fingerprint (re-pinned for sbTok, sbReq, sbCol, sbOut, sbNow, sbS and the new sbAcct, sbFetch; all clg*/im* code unchanged).
- Read `docs/data-safety/INCIDENT_REMEDIATION.md`: findings, rules, stored additions, how to merge with PR 33.
- Tested: full regression, 70 new checks, end-to-end on local PostgreSQL + PostgREST, trial merge with PR 33. Not tested: real iPhone, live Supabase, Windows, WebKit.
- Next: ChatGPT review, owner approval, then integrate with PR 33 and rerun the full gate on the combined build. Rollback: main c8d3669, no SQL.

### 2026-12-22, merge backup on a large account (D-032)

- index.html: `zPack`/`zOpen` (packing), `snapD` (reads a plain or packed copy), `snapPut` (writes the list), `snapDrop` (frees the oldest copy when the merged data needs the room), `bkSafe` (full read-back check; `exMigApply` now uses it too). Read a recovery copy only through `snapD`, never `.d`.
- Test: testkit/tests/backup_quota_test.py (36), with WebKit's storage rule emulated in Chromium. The old build fails it with the owner's message. The same failure and the fix were also run once in real WebKit (WebKitGTK), see docs/backup-quota/gate.txt.
- PR 33: only testkit/tests/expected_counts.json conflicts (keep both sides). PR 34 changes `snapAuto` on the next line: keep both, then rebuild client/app.html.
- Rollback: main c8d3669, no SQL. After a rollback the older app cannot open packed copies ("That copy could not be read"); it leaves them in place and nothing else is affected.
- Not tested: the owner's iPhone and real data.


### 2026-12-22, start a program in any week (D-029)

- index.html: `pgRaw`, `pgAssign` (week grid + date), `pgCurS`/`pgCurGo` (Change week on the program card), `pgPut(..., wk)`. Client: `cxCur` in client_overrides.js.
- Test: testkit/tests/start_week_test.py (42). Copy to another client and "Use again" still start in week 1; use Change week afterwards.
- Rollback: main 083e9ed, no SQL. Not tested on a real iPhone.

### 2026-12-22, review of PR 29 (exercise merge, catalog, muscle model)

- Status: visuals and release approved by the owner on 2026-12-22, released with PR 29. Baseline main 414bc9f = rollback target, no SQL.
- Corrections on `claude/project-thread-vzav0o`, PR into the PR 29 branch. Code: `emPv` (reads a stored empty prescription as the merged variation, stored data untouched), `applyAlias` (finds the journal that made the alias), `exUndo`, `emValue`, `emReview`.
- Tests: docs/pr29-review/gate.txt. New suite exercise_merge_ui_test (80, real touch, both apps, 390 and 320 px). lib11_test U1 and lib11_regress_test G1 follow the new wording and the Legs category.
- Known limits: a client phone keeps the old name in its own history, so its Close Grip records there start fresh; a client correction to a workout holding both exercises waits for review; exercises with records stamped by an earlier merge or library update cannot be merged again.
- phase22_test sometimes stored the weight in the reps field on fast scripted typing. Cause found and fixed in 1.4.0 (D-030).
- Not verified: a real iPhone, VoiceOver, Windows, live Supabase, the owner's own data.

### 2026-12-22, standard names, week grid, Day labels (PR 28 into PR 27, D-028)

- Status: approved by the owner on 2026-12-22 and released with PR 27. No SQL.
- Where: index.html, client_overrides.js (client card), tools/catalog-display/ (ChatGPT's source plus embed.py). How it works: docs/program-import/APP_INTEGRATION.md, last section.
- Tests: final run 2,276 passed, 0 failed, 54 suites (docs/program-import/raw/gate.txt). New suite catalog_display_test. Tests that expected the old labels or timeline were adapted.
- Not verified: a real iPhone, the owner's workbook, Windows, VoiceOver, live Supabase.
- Rollback: main febb673.

### 2026-12-22, program spreadsheet import, app side (D-027)

- Status: approved by ChatGPT and the owner, released with PR 27 on 2026-12-22. Hashes, publishing steps and rollback: docs/program-import/RELEASE.md. Test version: tools/program-import/build_test_version.py. Branch `claude/project-thread-awzazc`, baseline main febb673 = rollback target (no SQL). Do not merge without the owner's approval.
- Changed: index.html (import block, `pgWx`/`pgAt`/`pgWd*` helpers for exact weeks, copy/assign/resize/publish/repair paths), client/app.html (generated, without the importer), build_client_app.py, new `tools/program-import/` (ChatGPT's engine 0.1.0, unmodified), new suite program_import_test.
- For new code: read a day with `pgAt(program, week, day)`, never `day.ex`, when the program may have exact weeks.
- Tests: full regression after the review corrections, 2,150 checks across 53 suites, 0 failed; 136 of them are the import suite (K: past dates, L: stale client state). docs/program-import/raw/gate.txt. Engine's own tests 15 of 15 (Node 22). WebKitGTK 2.52: import, save, assign and recalculation passed again on the corrected build (raw/webkit_check.py); this is Safari's engine family, not iOS Safari.
- Not run: the owner's real workbook (Claude does not have it), a real iPhone (file picker, keyboard, Files app), Windows, VoiceOver, sql/e2e127 (no SQL change).

### 2026-12-21, new heat-map character from model202.blend (D-025)

- Status: approved by the owner on 2026-12-21 (face kept, not blurred) and released with PR 25. Baseline main 9f18093 = rollback target (no SQL).
- Changed: index.html (renderer block, `HMF` picture and regions), client/app.html (generated), new media/heatmap/body-v2.glb and front-v2.webp, hm3d129_test (34, was 30), tools. Old body-v1 / front-v1 files are unused and can be deleted in the next release.
- Rebuild: `python tools/hm3d_build.py model202.blend media/heatmap/body-v2.glb` (about 50 s; needs bpy, numpy, pillow, xatlas, meshoptimizer), `python tools/lib129_hm3d_v2_patch.py index.html`, `python tools/hm3d_front.py index.html media/heatmap/front-v2.webp`, then testkit/tests/build_client_app.py. Muscle borders: tools/hm3d_masks.json (pixels of the two pictures packed in the .blend). Change the file name (body-v3.glb) whenever the model changes: devices keep their stored copy by name. The .blend is not in the repo; it is the owner's upload in this thread.
- Tests: docs/1.2.9-heatmap-model202/raw/.
- Not verified: real iPhone or Android (speed, memory, touch feel, stored copy in the home-screen app), VoiceOver, Windows, sql/e2e127 (no sync or database change).
- Owner correction 2026-12-21: the seat stuck out as a shelf in the side view (already so in the .blend). `reshape_seat()` in the build scales its depth to the `SEAT` profile (0.192 m to 0.152 m behind the hip axis at the peak); the glute / quad colour border on the outer hip is one curve (`HIP`). Only suites touching the heat map were rerun after it (raw/after_shape_fixes.txt).
- Owner correction 2026-12-21 (second): the chin was set back in the .blend; `reshape_face()` moves the middle of the face to the `FACE` profile (chin, lips, under the jaw, nose tip). `--soft-face` builds a blurred-face variant, shown to the owner as an option, not shipped.
- Known limits: the source pictures are front and rear projections, so fibres are smooth or stretched on the exact side of the thigh, arm and torso; the feet have no fibre detail in the source.

### 2026-12-21, 1.2.9 owner feedback, combined (gestures D-023 + dashboards D-024)

- Status: ready for final ChatGPT review, PR 23 (`claude/project-thread-1zf8qo` into `main`), contains PR 24. Do not merge without the owner's approval.
- Review correction applied: a system touchcancel during an exercise drag (`dgC`) or card drag (`lyDrop`) discards the move; tested with real touch input (gestures129_test, dash129_test L9).
- Tests: docs/1.2.9-owner-feedback/gate_combined.txt, 2,012 passed, 0 failed. Database suites not run (no SQL change).
- Needs a real iPhone: swipes in Safari and the home-screen app, over set fields with the keyboard open, from both screen edges; hold-and-drag of cards and exercises; the 3D body next to tab swipes.
- For new code: take a touch with `gxCancel(name)`, listen for `gxclaim`, mark own-gesture areas `data-gesture="own"`. Rollback: main 9c7ca53, no SQL.

### 2026-12-18, Phase 22C for Library 1.2.8 (Claude 2)

- Status: Ready for review (ChatGPT). Branch `claude/phase22-c` = PR 13 (22B) + 22C, PR into `release/1.2.8`. Not merged, not published.
- Scope: swipe gestures between client tabs and exercises, off by default with a Settings switch (`pref.swipeOn`); phone Back = in-app Back (always on). Details and trade-offs: DECISIONS D-018.
- Changed files: index.html (`tools/phase22c_patch.py` after the 22B patch), client/app.html (generated), testkit Phase 22 default `A,B,C` and count 83, docs.
- Hashes: index.html 9b92dad4…8871, client/app.html 4d2f337b…e561.
- Tests executed: combined gate 47 runs, 1,647 passed, 0 failed (docs/1.2.8-integration/raw/phase22c-thread2/gate_run_all.txt). Fixed on the way: the first phone-Back design called history.back() and could leave the page in 8 suites (now never called); "client" wording in personal-mode Settings (pers2_test).
- Not executed / not verifiable here: how swipes feel on real phones and how they coexist with iOS/Android edge gestures (why they ship off); phone Back in an installed home-screen app; Phase 22 C checks run on the coach app only (the client app shares the code and passes its full regression).
- Known trade-off: after closing everything with in-app buttons, one Back press at the start screen does nothing before Back leaves the app.
- Integration note for Claude 3: swipes ignore `[data-gesture="own"]` (tested).

### 2026-12-18, Phase 22B for Library 1.2.8 (Claude 2)

- Status: Ready for review (ChatGPT). Branch `claude/phase22-b`, rebuilt on `release/1.2.8` 0cb6db2 (1.2.7 + PR 5 + PR 11); PR 13 into `release/1.2.8`. Not merged, not published.
- Scope: B1 compact header, B3 zoom + contrast, B4 12 px floor, B5 tab buttons + input names, B6 dialogs, B8 error toasts. Choices and omissions (B2, B7): DECISIONS D-017.
- Changed files: index.html (reproducible: `tools/phase22a_patch.py` then `tools/phase22b_patch.py` on the 1.2.7 file), client/app.html (generated), tests/phase22/, docs. Hashes: index.html 3d9b1c7f…9d60, client/app.html 7f364f52…7b83.
- Tests executed: on the earlier base (1.2.7 + 22A) the full suite showed lib123/followup2 blocked by the new sticky error toast; fixed (toasts pass taps through). Final, on release/1.2.8 0cb6db2 + 22B: `python testkit/tests/run_all.py` 47 runs, 1,629 passed, 0 failed, all counts matched, 0 unmocked Supabase requests (docs/1.2.8-integration/raw/phase22b-thread2/gate_run_all.txt). Phase 22 suite default is now TL_P22=A,B: 65 passed, 0 failed, 2 pending (Track C); expected count 58 → 65.
- Not executed: real phones, VoiceOver/TalkBack, Windows, database suites (no SQL/sync change).
- Integrator notes: B5 changes the bottom tabs from `<a>` to `<button>`; selectors like `#nv a` in future tests should use `#nv button`.

### 2026-12-18, Phase 22A for Library 1.2.8 (Claude 2)

- Date/time: 2026-12-18
- Workstream / phase: Phase 22 Track A (workout screen), part of the combined 1.2.8 (D-013)
- Status: Ready for review (ChatGPT). Not merged, not published.
- Baseline branch + commit SHA: `release/1.2.8` at 434b58a (app files = released 1.2.7: index.html 1c684d70…07ec, client/app.html 5313faf4…4ed3)
- Scope and acceptance criteria: prototype/phase22/IMPLEMENTATION-PLAN.md (draft PR #6) slices P22-1 and P22-2: A1 docked rest bar + mini timer, A2 finish check, A3 RIR wording, A4 progress text, A5 keep screen on, review fixes 1 and 3. Implementation choices: DECISIONS D-015.
- Completed changes: index.html (patch is reproducible with `tools/phase22a_patch.py`, which refuses to run unless every target matches exactly once); client/app.html regenerated by `tests/build_client_app.py`. New hashes: index.html ba97ee7a…004e, client/app.html 19901ee5…d0a0 (round 2). client/index.html unchanged.
- Changed files: index.html, client/app.html, tools/phase22a_patch.py, tests/phase22/ (suite, fixtures re-pinned on the released 1.2.7, adapted 1.2.6 suite, raw run outputs in tests/phase22/runs/), PROJECT_STATUS.md, CHANGELOG.md, DECISIONS.md, HANDOFF.md.
- Tests executed (Linux, Chromium 158 headless, Playwright 1.63, mocked Supabase + network guard, release-package test folder with the 1.2.7 backend):
  - `TL_P22=A python phase22/phase22_test.py`: 58 checks, 0 failed, 8 pending (Track B/C, not built yet). Covers the coach app and the generated client app.
  - `python run_all.py`: 41 runs; 37 suites pass. `lib126_test` fails C1 by design (it asserts the "Turn off RPE" button inside the prompt, which A3 removes; the run stops at C2 because that button is gone). `lib12_test`, `lib11_test`, `lib11_regress_test` could not start (the test folder lacked the package's `data/` folder); re-run with it: 273 passed, 0 failed. Unmocked Supabase requests: 0.
  - `phase22/lib126_test_p22.py` (1.2.6 suite with only C1, C3's off path, C5, C6, C7, D1 changed to the RIR wording): 37 passed, 0 failed.
  - `lib127_test.py` (1.2.7 sync): 51 passed, 0 failed.
- Evidence: tests/phase22/results.txt and tests/phase22/runs/*.txt (unedited outputs).
- Tests not executed and why: real phones (wake lock, the on-screen keyboard over the docked bar, VoiceOver/TalkBack) — no device here; Windows `run-tests.ps1` — no Windows; database suites and `sql/e2e127` — Phase 22 changes no SQL or sync code (Claude 1's combined gate will run them).
- Risks, migration and rollback: no data migration. New device-only preference `pref.wakeOff`. Rollback = revert this PR.
- Open questions / approval needed: none from the owner. ChatGPT review of this PR.
- Dependencies / overlapping work: Claude 1 should replace the 1.2.6 C1–C7/D1 expectations with `tests/phase22/lib126_test_p22.py` when the suite lands in the repo. Claude 3's D1/mus() patches touch other lines of index.html (catalog and `musD`), so no overlap expected. Decision IDs D-010/D-011 are used on more than one open branch; this PR uses D-016/D-015.
- Round 2 (ChatGPT review, 2026-12-18): Finish check now also asks when exercises have only warm-up sets done (warm-ups alone never count as finished work), and an exercise with no sets counts as empty. "Remove empty" still never removes an exercise with any logged set, warm-ups included. 8 new A2 edge-case checks; Phase 22 suite 66 checks, 0 failed (tests/phase22/runs/22a_r2_phase22_test.txt); finish-related suites core/workflow/navv2/coachnav 77/0.
- Recommended next task: Phase 22B (layout and accessibility), then 22C.
- Review owner: ChatGPT (independent review), then Claude 1 (integration gate).

### 2026-12-17, exercise library audit (Thread 3)

- Date/time: 2026-12-17, 2:15 PM PT
- Workstream / phase: Exercise catalog research
- Status: Ready for review. Read-only; nothing implemented.
- Baseline branch + commit SHA: main 2cd693b (index.html be8ca7ec…0c87, client/app.html c77f6598…f7af, matching the 1.2.6 release hashes)
- Scope and acceptance criteria: audit the 924 definitions and the 1.2 catalog overlay; propose identity-safe fixes; no code, data or schema change.
- Completed changes: audit document (Claude Doc "Trainer Log — Exercise library audit (Thread 3)", https://claude.ai/artifact/6Zoqnha6nWCtnkC2jNuDhQ); decisions D1–D12 settled at the owner's request (DECISIONS.md D-009); D1 change spec (audit section 10).
- Changed files / proposed files: this branch changes only PROJECT_STATUS.md, DECISIONS.md, HANDOFF.md. D1, when approved, changes the XM block in index.html and regenerates client/app.html via tests/build_client_app.py.
- Tests executed: Node extraction of LX/XM/EXCAT/GM from index.html at 2cd693b, rerunning lxFind with the catalog override and hidden-picture redirect: 924 definitions (876 base + 48 additions), 186 XM keys, 141 GM keys; all 17 D1 rows confirmed (current vs target, equipment, weight step, barbell flag). XM/GM/EXCAT blocks identical in index.html and client/app.html.
- Tests not executed and why: tests/run_all.py and Windows quick run not run, because no app file changed and tests/ is not in the GitHub repo.
- Risks, migration and rollback: D1 changes how-to, muscles (past charts recalculate), weight step for 3 names and the hero picture for 7 names that today show the owner's gv picture. No stored data changes; rollback = previous index.html.
- Open questions / approval needed: owner go-ahead to implement D1 after 1.2.7; owner may overrule D4–D7 and D9 from gym knowledge.
- Dependencies / overlapping work: none with 1.2.7 or Phase 22. D2 waits for the 1.2.7 mus() fix and Phase 23.
- Recommended next task: implement D1 on a branch with the test plan in audit section 10.
- Review owner: product owner

### 2026-12-17, Library 1.2.8 data, decision D1 (exercise research thread)

- Status: Ready for review. Not published. Owner approved D1 ("go").
- Baseline: main 6f8299f; index.html = 1.2.6 release (be8ca7ec…). D1 also applies cleanly after the 1.2.7 coach-app diff (checked).
- Changed files: index.html and client/app.html (XM table only; client rebuilt by tests/build_client_app.py); tools/lib128_d1_patch.py; tests/lib128_test.py, tests/fixtures/lib126_resolution.json, tests/lib11_regress_test.py (D1 exemption), tests/run_all.py, tests/expected_counts.json; docs/LIBRARY_128_D1.md.
- Tests: full run_all on the 1.2.6 package with D1: 1,469 passed, 4 failed (all lib11_regress_test G1, D1 names only, intended). After the exemption: lib11_regress_test 18/18, lib128_test 9/9, isolation_audit 7/7. 0 unmocked Supabase requests.
- Not run: Windows quick run, real phone, live Supabase (not touched).
- Rollback: restore previous index.html and client/app.html. No data to undo.
- Next: owner checks a few of the 17 names on a phone; after 1.2.7 ships, rerun the patch script on the 1.2.7 index.html, rebuild the client app, run the suite, then publish with approval.

### 2026-12-17 (update), D1 corrections on the 1.2.7 candidate

- Owner corrections applied (D-010): lateral cable raise → Standing Low-Pulley Deltoid Raise; others confirmed.
- App files removed from the PR: apply with tools/lib128_d1_patch.py on the approved 1.2.7 files, then rebuild the client app.
- Baseline: 1.2.7 candidate r2 (PR 7, 0151ce4; index.html 65e0827f…). Full run_all incl. lib127_test: 1,530 passed, 0 failed, 43 runs; lib128_test 10/10 after adding D10.
- Next: when 1.2.7 is approved, re-run the patch + full suite on the approved files; then owner approval to publish.

### 2026-12-17, mus() custom-exercise muscle fix (exercise research thread)

- Status: Ready for review, not published. Independent of D1 (tools/lib128_mus_patch.py).
- Bug: custom exercises store app muscle keys; musD() read them via the library-word table, dropping 8 of 13. Reproduced on 1.2.7 r2 (quads+hams main scored glutes 0.5 only).
- Tests: lib128_mus_test 7/7 (4/7 fail on unfixed code). Full run_all on 1.2.7 r2 + D1 + fix: 1,538 passed, 0 failed, 44 runs, 0 unmocked Supabase requests. All 924 built-in definitions give identical muscles.
- Not run: Windows quick run, real phone. Rollback: previous index.html and client/app.html.
- Release order: approved 1.2.7 -> lib128_d1_patch.py -> lib128_mus_patch.py -> build_client_app.py -> full suite -> owner approval.
### 2026-12-17, Library 1.2.7 correction, review round 2 (main implementation thread)

- Date/time: 2026-12-17, about 3:30 PM PT
- Workstream / phase: Library 1.2.7 corrective update
- Status: Ready for review (round 2). Not in staging, not in production, app not published.
- Baseline branch + commit SHA: main 6f8299f (serves 1.2.6: index.html be8ca7ec…0c87, client/app.html c77f6598…f7af). Round 1 = PR #4 (docs/SQL only, merged). Round 2 = branch `claude/lib127-review-r2`.
- Scope and acceptance criteria: ChatGPT round-1 findings 1–7: reconcile pre-migration acknowledgements, retire the legacy function at release, no silent discards in clgVerRun, independent bounded wheel gestures, tests, full regression and staging plan, coordination docs.
- Completed changes: see "Review round 2" in docs/1.2.7-review/LIBRARY_127_CHANGES.md. App files are not committed; the diffs reproduce them (SHA-256 in that file: index 65e0827f…23bc9, client/app 0ad9798b…23dd).
- Changed files: sql/migrations/lib127_revision_guard.sql, lib127_rollback.sql, lib127_legacy_emergency_reenable.sql (lib127_disable_legacy.sql removed); sql/staging/lib127_verify_in_staging.sql; sql/sandbox127/test_migration_127.py; docs/SQL_MIGRATION_1.2.7.md; docs/1.2.7-review/*; PROJECT_STATUS.md, CHANGELOG.md, DECISIONS.md (D-005), HANDOFF.md.
- Tests executed (Linux container; PostgreSQL 16.15 with Supabase stand-ins; Playwright 1.63/Chromium 158, mocked Supabase): DB 49/49; staging scripts on local DB 13/13 and 10/10; app suite lib127_test 47/47 (27 of them fail on 1.2.6, as expected); full regression `python tests/run_all.py` 1,520 passed, 0 failed, 42 runs, 0 unmocked requests. Raw output: docs/1.2.7-review/raw/.
- Tests not executed and why: real Supabase staging/production (no access; owner runs the staging plan); iPhone/Safari touch and momentum (no device); Windows run-tests.ps1 (no Windows); two real devices end to end.
- Risks, migration and rollback: migration is additive except replacing guard_logs and the acknowledgement functions and revoking the legacy function; first-run backup of exact previous definitions and permission; rollback restores them and drops the new objects. The re-check may hold some old workouts in "Updates needing review" on the first 1.2.7 sync (by design; count measured in staging plan step 4).
- Open questions / approval needed: independent re-review; owner approval to run the staging plan; later, owner approval for production and publication.
- Dependencies / overlapping work: Phase 22 build waits for 1.2.7 (D-002). Exercise audit D1/D2 mention a 1.2.7 `mus()` fix: it is NOT in this candidate; decide whether it joins 1.2.7 or ships separately.
- Recommended next task: ChatGPT re-review of the round-2 PR; then staging plan in docs/SQL_MIGRATION_1.2.7.md.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-17, Library 1.2.7 correction, automated end-to-end run (main implementation thread)

- Date/time: 2026-12-17, about 3:40 PM PT
- Workstream / phase: Library 1.2.7 corrective update, release verification
- Status: Ready for review (added to PR #7). Not in staging, not in production, app not published.
- Baseline branch + commit SHA: main 6f8299f (serves 1.2.6); PR #7 branch `claude/lib127-review-r2` (round 2 at 0151ce4). Apps under test: 1.2.6 release files (index be8ca7ec…0c87, client/app c77f6598…f7af), 1.2.7 candidate (index 65e0827f…23bc9, client/app 0ad9798b…23dd), baseline 1.2.4 and 1.2.5 coach files from the release ZIP.
- Scope and acceptance criteria: owner direction to replace manual staging with automated verification (isolated databases, browser automation, simulated coach/client accounts), without bypassing release safeguards; list what cannot be automated.
- Completed changes: `sql/e2e127/` (stack.py: isolated PostgreSQL + real PostgREST 12.2.3 + Supabase-Auth stand-in, every Trainer Log SQL file run as a non-superuser owner with Supabase default grants reproduced; run_e2e.py: 44 checks; README). Docs: LIBRARY_127_CHANGES.md, README_FOR_REVIEWER.md, SQL_MIGRATION_1.2.7.md, PROJECT_STATUS.md, CHANGELOG.md, this entry.
- Changed files: the above only. No app file, migration, rollback or test-suite file changed.
- Tests executed (Linux container; PostgreSQL 16.15; PostgREST 12.2.3; Playwright 1.63/Chromium): `PGRST_BIN=… TL_WWW=… python3 sql/e2e127/run_e2e.py` run 1: 43 passed, 1 failed (E35, a test bug: permission lists compared in order; fixed to compare as sets); run 2: 44 passed, 0 failed. Real PostgREST error codes for the app's fallback: 42703 (missing column), PGRST202 (missing function). Full regression not re-run: no app or test-suite file changed since 1,520/0. Raw: docs/1.2.7-review/raw/e2e_run*.txt, postgrest_error_codes.txt.
- Tests not executed and why: anything that needs the real Supabase project (Auth/GoTrue and auth.users triggers, its PostgREST version/settings, the real tl_docs definition, real data volume): staging plan steps 1-3 in the SQL editor; production. iPhone/Safari touch and momentum, VoiceOver (no device, no WebKit here); Windows run-tests.ps1 (no Windows).
- Risks, migration and rollback: unchanged from round 2; the end-to-end run executed migration, rollback and re-apply with the apps running and found no data change.
- Open questions / approval needed: (2026-12-18) owner chose to skip the staging SQL step (D-012); remaining: ChatGPT approval of PR #7, then the owner's final go for production and publication.
- Dependencies / overlapping work: none new. `mus()` stays out of 1.2.7 (exercise thread).
- Recommended next task: ChatGPT re-review of PR #7 including `sql/e2e127/`.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-18, Library 1.2.7 correction, review round 3: two remaining issues (main implementation thread)

- Date/time: 2026-12-17, about 4:40 PM PT (2026-12-18 UTC)
- Workstream / phase: Library 1.2.7 corrective update
- Status: Ready for review (round 3, PR #7). Not in production; staging skipped by owner decision (D-012).
- Baseline branch + commit SHA: main 6f8299f (serves 1.2.6); PR #7 branch `claude/lib127-review-r2`.
- Scope and acceptance criteria: owner-reported issues 1 (re-check must save and verify revision information before acknowledging) and 2 (rollback must restore all original function permissions), each reproduced by a failing test first.
- Completed changes: engine127.js `clgRecon` + new `clgRecSave`; `lib127_revision_guard.sql` saves `acl:` rows; `lib127_rollback.sql` restores them; new `sql/sandbox127/test_rollback_permissions.py`; `lib127_test.py` REC9–REC12; `test_migration_127.py` U7 extended; e2e stand-in lets the owner role write auth.users (as in Supabase) so the staging scripts run as that role. Candidate SHA-256: index 1c684d70…07ec, client/app 5313faf4…4ed3, client/index unchanged.
- Tests executed (Linux; PostgreSQL 16.15; PostgREST 12.2.3; Playwright 1.63/Chromium): before the fix, REC9–REC12 fail (4 of 51) and RP3–RP7 fail (5 of 8). After: lib127_test 51/51; rollback permissions 8/8; DB 49/49 (run 1 failed U7 on the old expected row list; extended and passed); staging scripts 13/13, 10/10; production read-only checks pass; full regression 1,524 passed, 0 failed, 42 runs, 0 unmocked; end-to-end 44/44. Raw: docs/1.2.7-review/raw/round3/.
- Tests not executed and why: real Supabase (staging skipped by D-012; production only after approval); iPhone/Safari, VoiceOver; Windows run-tests.ps1.
- Risks, migration and rollback: rollback re-issues grants as the role running it, so "granted by" may differ; rights identical. Saved permission lists come only from the first run.
- Open questions / approval needed: ChatGPT approval of PR #7, then the owner's final go for production and publication.
- Dependencies / overlapping work: Library 1.2.8 (PR #5) and Phase 22 follow 1.2.7.
- Recommended next task: ChatGPT re-review of PR #7 (round 3).
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-18, Library 1.2.7 production release prepared (main implementation thread)

- Date/time: 2026-12-17, about 4:55 PM PT (2026-12-18 UTC)
- Workstream / phase: Library 1.2.7 release
- Status: Approved; release prepared, not yet run. The owner runs the SQL steps (Claude has no Supabase access, by design).
- Baseline branch + commit SHA: approved commit 0cf2fb5 (PR #7). Release branch `claude/project-thread-101udd` = 0cf2fb5 + the two app files + read-only grants check + runbook.
- Scope and acceptance criteria: backups, grants check, preflight, migration, postflight, stop and rollback rule, publish the exact approved builds, confirm.
- Completed changes: `docs/RELEASE_1.2.7_RUNBOOK.md`; `sql/production/lib127_grants_check_readonly.sql` and `test_grants_check.py`; index.html (1c684d70…07ec) and client/app.html (5313faf4…4ed3) committed on the release branch only; copies in project files `release-1.2.7/`. The e2e tl_docs stand-in now grants signed-in users only select/insert/update/delete.
- Tests executed: grants check on the local 1.2.6 build gives 0 unexpected; 3 planted mistakes are reported as 4 rows (run 1 of the test expected 3; the PUBLIC grant also gives anon the right, so the test was corrected; raw kept). End-to-end re-run after the stand-in change: 44/44. App files on the branch match the approved hashes.
- Tests not executed and why: production itself (owner runs it); iPhone/Safari, Windows.
- Risks, migration and rollback: see the runbook's stop and rollback point. The real tl_docs grants are unknown; if the grants check flags them, the release stops for review.
- Open questions / approval needed: none. The release is authorized; the owner merges the release PR only after postflight passes.
- Recommended next task: after the owner reports a merge, verify the files on main and record the release; then Library 1.2.8 verification.
- Review owner: product owner

### 2026-12-18, Library 1.2.7 released (main implementation thread)

- Date/time: 2026-12-17, about 5:20 PM PT (2026-12-18 01:20 UTC)
- Workstream / phase: Library 1.2.7 release
- Status: Released. App verified on main. Database postflight: all checks true (raw CSV in docs/1.2.7-review/raw/production/); live project confirmed by the owner in words (not by screenshot).
- Baseline branch + commit SHA: main 8a3acf9 (PR #8 merge). PR #7 was also merged (same content as PR #8 without the app files).
- Completed changes: index.html 1c684d70…07ec, client/app.html 5313faf4…4ed3, client/index.html unchanged f8ad3dca…74; checked on main through the GitHub API after the merge.
- Tests executed: hash check of the three files on main (match). All pre-release results in docs/1.2.7-review/raw/round3/.
- Tests not executed and why: live GitHub Pages fetch (host not reachable from Claude's environment); live database queries (no access by design; the owner's postflight output is the evidence and is still to be recorded); iPhone/Safari, Windows.
- Risks, migration and rollback: docs/RELEASE_1.2.7_RUNBOOK.md, "If something is wrong after publishing".
- Open questions / approval needed: none.
- Recommended next task: record the postflight output; then Library 1.2.8 verification (PR #5), then Phase 22.
- Review owner: product owner

### 2026-12-18, Library 1.2.8 integration branch (Claude 1)

- Date/time: 2026-12-17, about 5:40 PM PT (2026-12-18 UTC)
- Workstream / phase: Library 1.2.8 integration
- Status: In progress.
- Baseline branch + commit SHA: `release/1.2.8` from main c7d5e41 (1.2.7 live: index.html 1c684d70…07ec, client/app.html 5313faf4…4ed3).
- Scope and acceptance criteria: ROADMAP.md "Library 1.2.8"; D-013.
- For other threads: open workstream PRs with base `release/1.2.8`, not `main`. Rebase open PRs (#5 Thread 3, #6 Thread 2) onto it. Claude 1 merges after ChatGPT review and the combined gate. Keep `client/app.html` generated from `index.html` (tests/build_client_app.py), never hand-edited.
- Tests executed: none yet on this branch (no code change; identical to main).
- Recommended next task: Claude 1 adds the automated suite to the repository for the gate.

### 2026-12-18, automated test kit in the repository (Claude 1)

- Workstream / phase: Library 1.2.8 integration (gate)
- Status: Done. `testkit/` on `release/1.2.8` holds the release-package suite (tests, mocked backend, network guard, runner, expected counts, fixtures, data, baseline124/125, patch tools). See `testkit/README.md`.
- Changed from the package copy: path lookup only (paths.py, build_client_app.py, p20_common.py find the app at the repository root; lib127_test finds baselines in testkit/; lib12_diff_test and lib12_screens put their temporary `_before11.html` next to the app via ROOT). No check or count changed. App files unchanged.
- Tests executed (Linux, Chromium, from the repository checkout, app = 1.2.7 live hashes): full run 1,505 passed, 0 failed, 41 of 42 suites; `lib12_diff_test` failed to start (0/19) on the old fixed `app/` path; after the path fix, re-ran only that suite: 19/19. Total 1,524, matching 1.2.7. 0 unmocked Supabase requests. Raw: `docs/1.2.8-integration/raw/gate-00-baseline/`.
- Not run: Windows `run-tests.ps1` from the new folder (no Windows here); database suites and the end-to-end run (they already live in `sql/`; next step points them at the repository app).
- For other threads: run `python testkit/tests/run_all.py` before asking for review; add new suites + expected counts with the feature.
- Recommended next task: point `sql/e2e127` at the repository app as the 1.2.8 target; merge PRs #5/#6 once retargeted and reviewed.
- Review owner: ChatGPT technical lead, then product owner

### 2026-12-18, Library 1.2.8 Thread 3: D1 + muscle fix on released 1.2.7, Phase 23A foundation

- Status: Ready for review on PR 5 (base release/1.2.8). Not published.
- App files on the branch: index.html = 1.2.7 release + tools/lib128_d1_patch.py + tools/lib128_mus_patch.py + tools/lib128_media_patch.py; client/app.html rebuilt by testkit/tests/build_client_app.py.
- Tests moved into testkit/tests (one suite, one runner): lib128_test 10, lib128_mus_test 7, lib128_media_test 15, media_manifest_test 7; lib11_regress_test 18 (D1 exemption). Expected total 1,564.
- Evidence: D1 + muscle fix on 1.2.7 release: 1,542/1,542; end-to-end (real Postgres + PostgREST) with the 1.2.8 apps 44/44; with 23A: 1,563 passed + audit fix re-run 121/121.
- Phase 23: docs/PHASE_23_REQUIREMENTS.md (draft), docs/PHASE_23A_FOUNDATION.md (built). Waiting on ChatGPT's asset-format answers before 23B/23C. Questions and owner decisions: /mnt/project-files/phase23/asset-questions-and-owner-decisions.md.
- Coordination: the workout row thumbnail (xth) and the library detail hero still use 1.2.7 pictures; wiring them touches Phase 22 screens, so it waits for Claude 2's changes.

### 2026-12-18, PR #5 and PR #11 integrated into release/1.2.8 (Claude 1)

- PR #5 (Claude 3: D1 names, custom-exercise muscles, Phase 23A media hookup, empty manifest) merged at head b0a1599 after the gate: full suite 1,564 passed, 0 failed on release/1.2.8 + PR 5 (raw: docs/1.2.8-integration/raw/gate-01-pr5/).
- PR #11 (Claude 2: Phase 22A incl. round 2 warm-up-only / set-less finish fix) merged at head b3da3ad. Integration work: index.html = release/1.2.8 index.html + tools/phase22a_patch.py (applies cleanly; patch on 1.2.7 reproduces PR 11's index.html byte for byte); client/app.html rebuilt with testkit/tests/build_client_app.py.
- Tests moved into the single suite: tests/phase22/ -> testkit/tests/phase22/ (run via testkit/tests/phase22_test.py, TL_P22=A binding, B/C pending); the intended A3 change (RPE/RIR off button moved out of the prompt into More and Settings) replaces checks C1, C3, C5, C6, C7, D1 in testkit/tests/lib126_test.py (Thread 2's lib126_test_p22.py, same count 37). Thread 2's run outputs moved to docs/1.2.8-integration/raw/phase22a-thread2/.
- DECISIONS: PR 11's Phase 22 release-decision row was D-014, already used on release/1.2.8; renumbered D-016.
- The round 2 fix postdates ChatGPT's 02:43Z review: ChatGPT should confirm it in the next review.
- Tests executed: see docs/1.2.8-integration/raw/gate-02-pr11/.

### 2026-12-18, Library 1.2.8 Thread 3: Phase 23A finished, 23B player, 23C caching

- Status: Ready for ChatGPT review on PR 5 (base release/1.2.8). Not published. Nothing visible changes until clips are approved.
- Follows ChatGPT's phase23/docs/INTEGRATION.md (PR #10): H.264 MP4 480x400 + JPEG poster, tap to play, no preloading, versioned names. Decision D-019 (was D-016 on PR #14).
- Quality gate: media/approvals.json (coach + owner D-007, pinned SHA-256) → python tools/media_allowlist.py → media/manifest.json v2. Shipped empty. The app re-checks the review record and exact id/name/equipment.
- Wired: workout row thumbnail (xth) and library detail hero, via two exact-once edits in tools/lib128_media_patch.py (Claude 2 confirmed 22A/22B don't touch those lines; 22C swipes ignore [data-gesture="own"]).
- Config in media/manifest.json: autoplay false, offline "http" (option "cache": Cache API, played clips only, LRU), cache_mb 20. Owner decisions still open; each is a one-line change.
- Tests: media_manifest_test 16, lib128_media_test 37 (real clips, coach + client apps). Expected total 1,595. Raw output: docs/lib128-raw/full_suite_23abc.txt.
- To enable a clip after review: add its approval line, run the builder, run python testkit/tests/run_all.py, commit both JSON files.
- Not verified: real iOS/Android phones, VoiceOver/TalkBack, slow-network timing, memory. Details: docs/PHASE_23BC_PLAYER_CACHE.md.
- Decision IDs: integration gave PR #11 D-016, so the Phase 23 technical row is D-019 (D-018 went to Phase 22C at integration); the variation rule stays D-014.
- 2026-12-18 ChatGPT refinements 1-5 done (stale async loads, serialized cache bookkeeping with absolute keys, observer cleanup, tests B38-B45, merged release/1.2.8). Rebuild: release/1.2.8 index.html -> tools/lib128_media_patch.py (replaces the PR 5 block in place) -> build_client_app.py. lib128_media_test 45; expected total 1,661. Raw: docs/lib128-raw/full_suite_pr14_refinements.txt.

### 2026-12-18, final integration: PR #13, #15, #14 into release/1.2.8 (Claude 1)

- Merged in order #13 (45c9de7), #15 (3df7702), #14 (e341733). App merged without overlap; client regenerated (identical). DECISIONS: PR 14's D-018 renumbered D-019.
- New suite testkit/tests/lib128_integration_test.py (17): player + swipes, Back during playback, repeated navigation, accessibility, stored workouts.
- Tests: full 1,686/0 on the merge (before the new suite was registered) + new suite 17/17 via run_all (with isolation_audit, guard_selftest); E2E 44/44 with the combined apps. Expected total 1,703. Raw: docs/1.2.8-integration/raw/gate-03-final/.
- Report: docs/1.2.8-integration/RELEASE_READINESS.md. Not verified: real devices, VoiceOver/TalkBack, real Supabase, Windows.
- Next: ChatGPT final review of this commit; owner final approval; release PR to main.

### 2026-12-18 — Library 1.2.9 gestures (Claude 2, PR 18)
- Status: built and tested on draft PR 18. Merge to main PAUSED by owner (2026-12-18 08:09 UTC); do not merge or publish until the owner re-enables it.
- Build: 1.2.8 index.html + `tools/lib129_swipe_patch.py` + `tools/lib129_back_patch.py`, then `testkit/tests/build_client_app.py`.
- Tests: `python testkit/tests/run_all.py` (raw output in `docs/1.2.9-gestures/raw/`). Phase 22 suite 106 checks.
- Not verifiable here: real iPhone/Android touch feel, iPhone home-screen edge swipe on a device. Gestures stay off by default (D-020).
- Rollback: `docs/1.2.9-gestures/ROLLBACK.md`.

### 2026-12-18 — Library 1.2.9 heatmap UI (Claude 2)
- Build on release/1.2.9: `tools/lib129_heatmap_patch.py` (after Claude 3's recovery patch if present; works without it, recovery then grey), then `testkit/tests/build_client_app.py`.
- Tests: `testkit/tests/heatmap129_test.py` (35, recEst stubbed for colour checks), phase22 108.
- Swap the character: set `HM_ART` (inline) or `HM_ART_URL` (JSON) in index.html; manifest = `{views:[{id,label,a,img,w,h,regions:{chest:["x y x y …"],…}}]}` using the 13 MORD keys. Real artwork needs per-view muscle regions drawn on it.
- Not verifiable here: real-phone feel of rotate/pinch, iOS Safari pointer behaviour.

## 2026-12-21 — 1.2.9 heat map character hotfix

- Status: Released to main by owner instruction (no staging, no full regression). Baseline main 55371f8 (rollback target).
- Changed: index.html (HMF constant + hmFront(); front view of the fallback map only), client/app.html (regenerated with testkit/tests/build_client_app.py), new media/heatmap/front-v1.webp.
- How the image was made: three.js r170 GLTFLoader in headless Chromium, bind/rest pose (no animation applied), orthographic front camera, 1000x1600 frame, downscaled to 600x960 WebP q80. Regions: built-in front polygons (BA) mapped per limb segment onto the rendered joint positions; viewBox 0 0 1000 1600.
- Tests run: testkit/tests/heatmap129_test.py 35 checks, 0 failed (Linux, Chromium, mocked Supabase); screenshots checked visually. Not run: full gate, E2E, real phones.
- Next: Rear view still uses the vector map; a rear render needs the same treatment if wanted. Interactive 3D stays planned.

## 2026-12-21 — 1.2.9 true 3D heat-map character (D-022)

- Status: built, full gate green, merged to main by the owner's standing 1.2.9 authorization ("1.2.9 fixes go live without asking"). Baseline main fdc7e36 = rollback target (no SQL).
- What: `tools/lib129_hm3d_patch.py` (inserts `tools/lib129_hm3d.js`, a ~10 KB WebGL 1 renderer, into index.html; small exact-once edits in hmFig / hmLbl / hmApply / hmSpin and 1 CSS line), then `testkit/tests/build_client_app.py`. Assets: media/heatmap/body-v1.bin (35k triangles, meshopt-compressed, 601 KB), body-v1.webp (1024 px base colour, 122 KB), meshopt_decoder.js (MIT, 27 KB). front-v1.webp stays as the 2D fallback.
- Rebuild the model: `npm i @gltf-transform/core meshoptimizer sharp` then `node tools/hm3d_build.mjs Trainer-Log-Running-Rig.glb media/heatmap 35000 1024`. Muscle boundaries are in `tools/hm3d_rules.json` (metres, rig coordinates: +Y up, +Z front, +X character's left). The source GLB is not in the repo (29 MB); the owner's upload is in project files `uploads/hearth/4148efa4-…`.
- Tests (Linux, Chromium 158 headless with software WebGL, mocked Supabase): hm3d129_test 30/30 (incl. muscles picked and read back from the render at 0/45/90/180/270/315 degrees; a mutation that shifts the colours by one muscle fails it). Full `run_all.py`: 1,820 passed, 1 failed (phase22 INV stored-data); that check failed identically on live main fdc7e36 because its pinned fixture contains the workout date 2026-12-18. Fixed: the scripted workout's date is stored as `<today>` (everything else still compared exactly); phase22 rerun 108/108, isolation_audit + guard_selftest pass. Expected total 1,821. Client app parity (build_client_app) and release_check pass. Raw: docs/1.2.9-hm3d/raw/, screenshots docs/1.2.9-hm3d/shots/.
- heatmap129_test now sets window.HM3OFF=1 and tests the 2D fallback (unchanged 35 checks).
- Not run: sql/e2e127 end-to-end (no sync, SQL or stored-data change); real phones (iPhone Safari/Android Chrome WebGL speed, memory, touch feel), VoiceOver; Windows run-tests.ps1.

## 2026-12-21 — 1.2.9 owner feedback items 3 to 7: dashboards and client Home (D-024)

- Status: ready for review, not merged to main, not published. Baseline main 9c7ca53 = rollback target (no SQL).
- Changed: index.html, client/app.html (generated), testkit/tests/build_client_app.py (`tl_lay_` added to the storage keys renamed for the client app). New suite dash129_test (124), real touch events in both apps.
- Use: a dashboard is `dash(id,[[key,label,html],…])`; an empty html hides the card. Give new cards a new stable key; do not reuse keys. The long press listens on the first `.lyh`, `.cdh`, `.sech` or `h2` of the card. Drag state is `window.LYD`; the gesture arbiter is asked through `gxCancel('reorder')` and answers with `gxclaim`.
- Existing checks changed on purpose: Records are looked for in History instead of Progress (coachnav, navv2), the client app has a Profile tab (pers2, navv2, p20_ux), Home shows recovery instead of Recent workout (navv2), exercise search is tested in the Library instead of the removed global field (lib11, lib11_regress). No expected count was lowered.
- Tests: full `run_all.py` on this work before the gesture merge: 1,941 passed, 0 failed, 53 runs, 0 unmocked Supabase requests (docs/1.2.9-dashboards/gate_run_all.txt). Linux, Chromium, mocked Supabase. After merging the gesture branch (3bd88b2): dash129 124, gestures129 64, phase22 108, pers2 22, heatmap129 35, hm3d129 30, lib128_integration 17, isolation_audit 7, all passed. The combined full run (expected total 2,009) belongs to the gesture/integration thread.
- Not run: real phones (long-press feel, iOS text selection while pressing, edge scrolling), VoiceOver/TalkBack, Windows, sql/e2e127 (no sync, SQL or stored-workout change).
- Known limits: card order is per device (not synced, not in backups); the Home preview shows the front of the body only, rear muscles are in its list.
