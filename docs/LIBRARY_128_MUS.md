# Library 1.2.8 — custom-exercise muscles are counted (mus() fix)

Status: ready for review. **Not published.** Applied on release/1.2.8 together with D1 (independent: either can be applied alone).

## The bug (reproduced on 1.2.7 candidate r2)

Custom exercises save their muscles with the app's own keys (chest, delts, tri, bi, fore, lats, traps, lback,
abs, quads, hams, glutes, calves). `musD()` reads every definition through `LXM`, the table for the built-in
library's words (quadriceps, hamstrings, shoulders...). Only the 5 keys that happen to be the same word (chest,
lats, traps, glutes, calves) survived. The other 8 were dropped and the app fell back to guessing from the name.

Example: a custom exercise with main muscles quads and hamstrings, secondary shoulders, triceps and glutes
scored `{glutes: 0.5}` on 1.2.7 r2. With the fix: `{quads: 1, hams: 1, delts: 0.5, tri: 0.5, glutes: 0.5}`.

Effect: muscle chips, muscle-volume charts and the muscle map were wrong for every custom exercise using those 8.

## The fix

One expression in `musD()`: a muscle that is not a library word is accepted when it is one of the app's 13 keys
(`LXM[x]||(MORD.includes(x)?x:'')`). Built-in and catalog definitions only use library words, so their result is
unchanged (checked for all 924). A trainer's own muscle setting (`pref.mus`) still wins. No stored data changes;
past charts for custom exercises recalculate.

    python tools/lib128_mus_patch.py app/index.html     # refuses unless the exact 1.2.7 musD code is found once
    python testkit/tests/build_client_app.py

## Tests (baseline: 1.2.7 candidate r2, PR 7, 0151ce4)

- New `lib128_mus_test` (7 checks). On unfixed 1.2.7 r2: 3 passed, 4 failed (M1, M2, M5, M6), as expected.
- Full `run_all.py` on 1.2.7 r2 + D1 + this fix (Linux, Chromium, mocked Supabase): **1,538 passed, 0 failed, 44 runs, 0 unmocked Supabase requests** (`docs/lib128-raw/full_suite_127r2_d1_mus.txt`). `lib128_mus_test` 7/7.
- Fixture `testkit/tests/fixtures/lib127_library_mus.json`: mus() of all 924 definitions on unfixed 1.2.7 r2.

Not run: Windows quick run, real phone. Rollback: previous index.html and client/app.html.


## Final run on Library 1.2.7 as released (2026-12-18)

Baseline: main 8a3acf9 (index.html 1c684d70…, client/app.html 5313faf4…; client rebuild byte-identical). 1.2.7 tests and
mock from Thread 1's round-3 snapshot (lib127_test 51 checks). Name resolution and all 924 built-in muscle results on the
released build are identical to the candidate tested before (fixtures regenerated from the released build).
With D1 + muscle fix: index.html 4be2464b…d6a9, client/app.html e55f99e6…746b (these are the files on release/1.2.8).

Full `tests/run_all.py` with per-suite count check: **1,542 passed, 0 failed, 44 runs, every count matched,
0 unmocked Supabase requests** (`docs/lib128-raw/full_suite_127release_d1_mus.txt`).

End-to-end (Thread 1's `sql/e2e127/run_e2e.py`: real PostgreSQL 16 + real PostgREST 12.2.3, the 1.2.8 apps in the
1.2.7 slot, 1.2.4/1.2.5/1.2.6 apps unchanged): **44 passed, 0 failed** (`docs/lib128-raw/e2e127_with_128_apps.txt`).
