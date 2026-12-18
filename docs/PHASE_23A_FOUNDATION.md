# Phase 23A — media foundation (built 2026-12-18, format-independent)

Status: built on PR 5 (release/1.2.8). Not published. No asset format chosen yet (waiting on ChatGPT).

## What it does

- `media/exercise-ids.json`: the 924 definitions and 223 known logged names → permanent exercise id, computed by the
  real app (`tools/media_ids.py`). One id per definition, no duplicates.
- `media/manifest.json` (empty): `{version, assets:{id:{poster, files[], width, height, alt, cues, licence, author,…}},
  map:{exerciseId:{default, variants:{variationId:assetId}, views:{…}}}}`.
- One resolver (`tools/lib128_media_patch.py`, appended before start-up, no existing function body edited):
  device picture choice (`pref.gmap`) → manifest asset (variation, then exercise) → 1.2.7 picture logic. Wired into the
  exercise hero, How-To panel, picker thumbnail, icon thumbnail and library picture. `exMedia(name, variation)` now
  reports `kind` = asset / legacy-photo / icon / none.
- Safety: only relative paths inside `media/` are accepted; a poster that fails to load is skipped for the session and
  the 1.2.7 picture returns; nothing is stored; the manifest is fetched with revalidation.
- `tools/media_coverage.py` → `docs/media-coverage.csv`: source per definition and logged name. Today: 876 definitions
  with legacy photos, 6 with an icon only, 42 with nothing; 151 logged names with photos, 22 icon only, 47 nothing.
- `testkit/tests/media_manifest_test.py` validates any manifest (paths, files, bytes, sha256, ids, orphans, alt text,
  licence/author, provisional budgets 400 KB clip / 40 KB poster / 50 MB total).

## Not yet wired (next, coordinated with Phase 22 because these sit in screens Claude 2 is changing)

- Workout row thumbnail (`xth`, a `const`), and the library detail hero for catalog additions (inline in the library
  screen). Both still show 1.2.7 pictures.
- Playback (23B) and delivery/caching (23C) wait for the format answer.

## Tests

- `lib128_media_test` 15/15: empty and missing manifest give byte-identical picture HTML to 1.2.7 for 16 names;
  mapped asset shown in hero, How-To (steps unchanged), picker and library; variation asset; device choice wins;
  broken poster falls back; unsafe paths refused; stored data unchanged; client app uses `../media/`; ids match.
- `media_manifest_test` 7/7 on the empty manifest.
- Full suite on release/1.2.8 app files with D1 + muscle fix + 23A: 1,563 passed, 1 failed, 46 runs (`docs/lib128-raw/full_suite_23a.txt`). The one failure was the static isolation audit: my new test named a host (`evil.example`) outside the allow-list. Changed to `example.com`; re-run through `testkit/tests/run_all.py` of isolation_audit, guard_selftest, lib127_test, lib11_regress_test and all 1.2.8 suites: 121/121 (`docs/lib128-raw/testkit_rerun_after_audit_fix.txt`). Expected total now 1,564.
