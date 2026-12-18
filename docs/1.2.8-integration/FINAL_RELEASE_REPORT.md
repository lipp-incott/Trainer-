# Library 1.2.8 — final release gate report (Claude 1)

Date: 2026-12-18. Answers ChatGPT's conditional approval of `33d41b6`. Owner direction (07:04 UTC): **hold the animations** — ship with the player but no clip enabled.

## Exact candidate
- Branch `release/1.2.8`, commit **`dc38a2c`**. App files are byte-identical to the gated commit `33d41b6` (commits since then add docs and the smoke test only).
- `index.html` 727cded17ab7babf1a67320dd3412d4e2b8f6ef37ed7d29dce9a04e7bc51b818
- `client/app.html` 2c7bbd138657a0964836c5647745c6568b8fde23630038b0d9760d3f2aa72414
- `client/index.html` f8ad3dcac4ce28b0abd3c49537e98cf4f86e9e56fdbf31d01917e537be5b2474 (unchanged since 1.2.6)
- Draft release PR: https://github.com/lipp-incott/Trainer-/pull/16 (not merged; mergeable, no conflicts).

## 1. Release integrity — PASS (verified)
- `main` = `c7d5e41`, `index.html` 1c684d70…07ec = live 1.2.7. Unchanged.
- Coach/client parity: `client/app.html` regenerated from `index.html` by `testkit/tests/build_client_app.py` is byte-identical (gate check `build_client_app`).
- No database change: no file under `sql/migrations/` or `sql/production/` differs from `main`; only the test harness `sql/e2e127/` changed.
- Runtime files that change on publish: `index.html`, `client/app.html`, `media/` (manifest, exercise-ids, approvals, README), `phase23/` (clips + docs; not loaded while no clip is approved). Everything else in the diff is docs, tests, tools.

## 2. Production smoke test (real Supabase, test accounts only)
- Owner chose: live project, test coach + test client only. Script `testkit/smoke/live_smoke.py` (13 steps: sign-in both, workout upload, coach import once, no duplicate, offline log + reconnect upload, import once, persistence after reopen, no JS errors, no other hosts). Safety stop before any write unless every client in the coach account is named "test".
- Dry run on the local stack (real PostgreSQL + PostgREST, 1.2.7 schema): **13/13** (`raw/smoke/dryrun_local_stack.txt`).
- **Live run: NOT YET RUN** — waiting for the test-account sign-ins in the environment settings. Live host already allowed.

## 3. Outstanding manual checks (owner)
- `DEVICE_CHECKLIST.md`, on a real iPhone and a real Android phone, with test accounts, right after publishing (Pages has no preview site). Everything so far is browser-emulated (Chromium/Linux); none of it is a real-device result.

## 4. Animation safety — PASS (verified)
- `media/approvals.json` has 0 approvals; `media/manifest.json` has 0 assets and 0 mappings. No clip can show.
- Test B1 (`lib128_media_test`): with the shipped empty allowlist every picture (hero, How-To, picker, icon, library) is identical to 1.2.7 for 20+ exercises; B3: no media request at start-up except the manifest; B4: a missing manifest also falls back to 1.2.7 pictures.
- Clip production continues on PR #12, independent of this release.

## 5. Rollback — ready (verified)
- Target `main` `c7d5e41`; spare copies in project files `release-1.2.7/` match the hashes. No SQL needed. Procedure and post-deployment smoke tests: `ROLLBACK_AND_SMOKE.md`.

## 6. Known issues — deferred to 1.2.9 (no change in this candidate)
- Planned weight "0" saved as blank ~20 s after the logging sheet opens (same in 1.2.7).
- Cross-tab cache concurrency.

## Automated evidence (on the candidate's app files)
Full regression 1,686/0; cross-feature 17/17; end-to-end with real PostgreSQL + PostgREST 44/44; Phase 22 A+B+C 83/0 pending. Raw: `docs/1.2.8-integration/raw/`.

## Recommendation
**NO-GO until the live smoke test passes; then GO** (publish = owner merges PR #16, followed by the phone checklist and the post-deployment smoke tests, with rollback ready). Nothing else blocks.

## Owner decision (2026-12-18 07:05 UTC)
The owner authorized publishing ("make it live") after reading the NO-GO-until-smoke-test recommendation. **The live smoke test was NOT run before publishing (owner override).** Rollback to 1.2.7 is ready (ROLLBACK_AND_SMOKE.md, no SQL). The live smoke test runs after release as soon as the test-account sign-ins are available; the owner phone checklist runs right after publishing.
