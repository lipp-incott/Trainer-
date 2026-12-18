# Library 1.2.8 data — decision D1 (exercise name → definition fixes)

Status: ready for review. **Not published.** Applied on the integration branch release/1.2.8 (not served by GitHub Pages),
on top of Library 1.2.7 as released (main 8a3acf9). Ships in the combined Library 1.2.8 release (D-013).
Decision record: DECISIONS.md D-009, D-010. Audit: https://claude.ai/artifact/6Zoqnha6nWCtnkC2jNuDhQ sections 9–10.

## What changes

Only the `XM` lookup table in `index.html` (logged name → library definition). `client/app.html` is regenerated
with `tests/build_client_app.py`, never edited by hand. 8 names get a new target, 9 names get a first target.
Owner confirmations of 2026-12-17 are marked "owner".

| Logged name | Before | After | Note |
| --- | --- | --- | --- |
| split squat | Split Squats (a hamstring stretch) | Split Squat with Dumbbells | owner: means Bulgarian split squat; this definition is the rear-foot-elevated split squat |
| barbell split squat | Split Squats (a hamstring stretch) | Barbell Split Squat (Stationary) | |
| reverse lunge | Crossover Reverse Lunge (a stretch) | Dumbbell Rear Lunge | |
| single leg press | Leg Press (two legs) | Single-Leg Leg Press | |
| kettlebell swing | One-Arm Kettlebell Swings | Two-Hand Kettlebell Swing | |
| cable curl | High Cable Curls | Standing Biceps Cable Curl | |
| lateral raise machine | Side Lateral Raise (dumbbell) | Plate-Loaded Lateral Raise | |
| step up | Step-up with Knee Raise | Dumbbell Step Ups | |
| walking lunge | Barbell Walking Lunge | Bodyweight Walking Lunge | |
| rear delt fly | none | Reverse Flyes | |
| cable hammer curl | none | Cable Hammer Curls - Rope Attachment | |
| jump squat | none | Freehand Jump Squat | |
| clap push up | none | Plyo Push-up | owner: may share this definition |
| low cable fly | none | Low Cable Crossover | |
| lateral cable raise | none | Standing Low-Pulley Deltoid Raise | owner: standing cable lateral raise for the side delt. Corrected from Cable Seated Lateral Raise, whose steps are a seated bent-over (rear-delt) raise |
| cable bench press | none | Cable Chest Press | owner confirmed |
| assisted pull up | none | Band Assisted Pull-Up | owner: uses bands |

No new catalog entry is needed: the standing single-arm low-pulley lateral raise already exists in the library.
Its muscle list (shoulders; forearms secondary) is the library's own; the planned side/rear-delt vocabulary (D2) would refine it.

## What does not change

Stored workouts, exercise names, programs, templates, PRs, tested maxes, backups, localStorage keys, sync,
Supabase, the 924 definitions themselves, media files, calculations. A trainer's own re-match on the device
(pref.exmap) and own muscle settings (pref.mus) still win (tested, D10).

## What a trainer will see for these 17 names

- How-to steps, muscles and the library tag come from the new definition. Past muscle-volume charts recalculate.
- Weight step 5 → 2.5 lb for split squat, reverse lunge, step up (dumbbell definitions): drop-set rounding and suggestions only, never logged numbers.
- Walking lunge is no longer treated as a barbell lift (plate math, history default metric).
- Exercise screen picture: names that had no definition used the owner's own gv picture there; they now show the
  library definition's picture. List thumbnails keep the gv picture.

## How to apply

    python tools/lib128_d1_patch.py app/index.html --check   # report only
    python tools/lib128_d1_patch.py app/index.html           # patch, keeps index.html.bak-d1
    python testkit/tests/build_client_app.py

Targets are given by name; the script computes indexes from the file being patched and refuses to run if a target
is missing or ambiguous, or if any other XM key would change. Idempotent.

## Tests — baseline: Library 1.2.7 candidate round 2

Baseline: PR 7, branch `claude/lib127-review-r2`, commit 0151ce4. Rebuilt from the 1.2.6 release with that commit's
diffs: index.html 65e0827f…23dd, client/app.html 0ad9798b…23dd, matching its review document; rebuilding the client
app with the build script gave a byte-identical file. 1.2.7 is **not yet approved**; the final run against the
approved 1.2.7 must be repeated when it is.

With D1 applied: index.html e84378f9…3320, client/app.html 4436dbe2…4694.

- Full `tests/run_all.py` (Linux, Chromium 158, mocked Supabase, network guard on), including 1.2.7's `lib127_test`:
  **1,530 passed, 0 failed, 43 runs, 0 unmocked Supabase requests** (`docs/lib128-raw/full_suite_127r2_plus_d1.txt`).
- `lib128_test` then gained D10 (device re-match still wins): 10/10 (`docs/lib128-raw/lib128_test.txt`).
- `lib128_test` checks: the 17 names resolve to the D1 definitions; all 165 other mapped or pictured names resolve
  exactly as the running 1.2.7 candidate did (fixture `testkit/tests/fixtures/lib127_resolution.json`, captured in a browser;
  identical to 1.2.6); stored names, sets and weights unchanged; history found by name; client app carries the same
  table; device re-match wins; no page errors.
- Test change (same pattern as Library 1.2): `lib11_regress_test` exempts the 17 D1 names from "unchanged since
  Phase 21.2" and lists them in G1y; G1x still counts only the 1.2 names.

Not run: Windows quick run, a real phone, live Supabase (not touched).

## Rollback

Restore the previous index.html and client/app.html (or index.html.bak-d1 and rebuild). No data to undo.


## Final run on Library 1.2.7 as released (2026-12-18)

Baseline: main 8a3acf9 (index.html 1c684d70…, client/app.html 5313faf4…; client rebuild byte-identical). 1.2.7 tests and
mock from Thread 1's round-3 snapshot (lib127_test 51 checks). Name resolution and all 924 built-in muscle results on the
released build are identical to the candidate tested before (fixtures regenerated from the released build).
With D1 + muscle fix: index.html 4be2464b…d6a9, client/app.html e55f99e6…746b (these are the files on release/1.2.8).

Full `tests/run_all.py` with per-suite count check: **1,542 passed, 0 failed, 44 runs, every count matched,
0 unmocked Supabase requests** (`docs/lib128-raw/full_suite_127release_d1_mus.txt`).

End-to-end (Thread 1's `sql/e2e127/run_e2e.py`: real PostgreSQL 16 + real PostgREST 12.2.3, the 1.2.8 apps in the
1.2.7 slot, 1.2.4/1.2.5/1.2.6 apps unchanged): **44 passed, 0 failed** (`docs/lib128-raw/e2e127_with_128_apps.txt`).
