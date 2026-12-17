# Library 1.2.8 data — decision D1 (exercise name → definition fixes)

Status: built on a branch for review. Not published. Ships after Library 1.2.7 (rebase onto 1.2.7 first).
Decision record: DECISIONS.md D-009 (on the coordination branch). Audit: https://claude.ai/artifact/6Zoqnha6nWCtnkC2jNuDhQ sections 9–10.

## What changes

Only the `XM` lookup table in `index.html` (logged name → library definition). `client/app.html` is regenerated
with `tests/build_client_app.py`, never edited by hand. 8 names get a new target, 9 names get a first target.

| Logged name | 1.2.6 definition | 1.2.8 definition |
| --- | --- | --- |
| split squat | Split Squats (a hamstring stretch) | Split Squat with Dumbbells |
| barbell split squat | Split Squats (a hamstring stretch) | Barbell Split Squat (Stationary) |
| reverse lunge | Crossover Reverse Lunge (a stretch) | Dumbbell Rear Lunge |
| single leg press | Leg Press (two legs) | Single-Leg Leg Press |
| kettlebell swing | One-Arm Kettlebell Swings | Two-Hand Kettlebell Swing |
| cable curl | High Cable Curls | Standing Biceps Cable Curl |
| lateral raise machine | Side Lateral Raise (dumbbell) | Plate-Loaded Lateral Raise |
| step up | Step-up with Knee Raise | Dumbbell Step Ups |
| walking lunge | Barbell Walking Lunge | Bodyweight Walking Lunge |
| rear delt fly | none | Reverse Flyes |
| cable hammer curl | none | Cable Hammer Curls - Rope Attachment |
| jump squat | none | Freehand Jump Squat |
| clap push up | none | Plyo Push-up |
| low cable fly | none | Low Cable Crossover |
| lateral cable raise | none | Cable Seated Lateral Raise |
| cable bench press | none | Cable Chest Press |
| assisted pull up | none | Band Assisted Pull-Up |

## What does not change

Stored workouts, exercise names, programs, templates, PRs, tested maxes, backups, localStorage keys, sync,
Supabase, the 924 definitions themselves, media files, calculations. A trainer's own per-device re-match
(pref.exmap) still wins.

## What a trainer will see for these 17 names

- How-to steps, muscles and the library tag come from the new definition. Past muscle-volume charts recalculate.
- Weight step 5 → 2.5 lb for split squat, reverse lunge, step up (dumbbell definitions); this affects drop-set
  rounding and suggestions only, never logged numbers.
- Walking lunge is no longer treated as a barbell lift (plate math, history default metric).
- Exercise screen picture: names that had no definition (the last 7 rows, plus rear delt fly) used the owner's own
  gv picture; they now show the library definition's picture there. List thumbnails keep the gv picture.
  Barbell split squat, single leg press, kettlebell swing and lateral raise machine now point at catalog
  definitions with no library picture, so their screen shows the gv picture where one exists.

## How to apply (to 1.2.7 or any later index.html)

    python tools/lib128_d1_patch.py app/index.html --check   # report only
    python tools/lib128_d1_patch.py app/index.html           # patch, keeps index.html.bak-d1
    python tests/build_client_app.py

Targets are given by name and the index is computed from the file being patched; the script refuses to run if
a target is missing or ambiguous, or if any other XM key would change. Idempotent.

## Tests (2026-12-17, Linux, Chromium 158, mocked Supabase, network guard on)

Run on the 1.2.6 package (app/index.html be8ca7ec…, matching the live release) with D1 applied.

- Full `tests/run_all.py` with D1 applied: 1,469 passed, 4 failed, 41 runs, 0 unmocked Supabase requests,
  client build and release scan passed. All 4 failures were `lib11_regress_test` G1 ("unchanged since Phase 21.2"),
  and every name they listed is a D1 name (Assisted Pull Up, Cable Bench Press, Cable Curl, Cable Hammer Curl,
  Clap Push Up, Jump Squat, Lateral Raise Machine). Intended change.
- Test change (same pattern as Library 1.2): `lib11_regress_test` exempts the 17 D1 names from the "unchanged"
  comparison and lists them in a new check G1y; G1x still counts only the 1.2 names.
- New `lib128_test` (9 checks): the 17 names resolve to the D1 definitions; all 165 other mapped or pictured
  names resolve exactly as the running 1.2.6 app did (fixture `tests/fixtures/lib126_resolution.json`, captured
  from the 1.2.6 app in a browser); stored names, sets and weights unchanged after save; history still found by
  name; client app carries the identical table; no page errors.
- Re-run after the test change: `lib11_regress_test` 18/18, `lib128_test` 9/9, `isolation_audit` 7/7.
  The other 39 suites were not re-run, because only these test files changed since the full run.
- `client/app.html` rebuilt from unmodified 1.2.6 `index.html` is byte-identical to the 1.2.6 release (c77f6598…),
  so the build script reproduces the release before D1 is applied.

Hashes with D1 on 1.2.6: index.html 63b78377…50aa, client/app.html fd906b9a…c16f4.

Not run: Windows quick run, a real phone, live Supabase (nothing here touches Supabase).
Needs the owner: open a few of these names on a phone and confirm steps, muscles and picture.

## Rollback

Restore the previous index.html and client/app.html (or index.html.bak-d1 and rebuild). No data to undo.
