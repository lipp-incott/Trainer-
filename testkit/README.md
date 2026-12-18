# Trainer Log automated test kit (repository copy)

This folder is the same automated suite that shipped in the Library release packages (1.2.6, 1.2.7), adapted so it runs straight from a clone of this repository against the app files at the repository root (`index.html`, `client/app.html`, `client/index.html`). It is the merge gate for `release/1.2.8` (see ROADMAP.md, "Library 1.2.8").

Everything runs on the local computer with mocked Supabase in throw-away browser profiles. A network guard (`tests/netguard.py`) blocks every request that is not to 127.0.0.1, so no test can reach or change a real Supabase project.

## Run

```
pip install -r testkit/requirements.txt
python -m playwright install chromium      # or set PLAYWRIGHT_BROWSERS_PATH to an existing browser folder
python testkit/tests/run_all.py            # every suite, about 25-30 minutes
python testkit/tests/run_all.py lib127_test core_test   # only some suites
python testkit/tests/run_all.py --list     # suite names and expected counts
```

Windows: `powershell -ExecutionPolicy Bypass -File .\testkit\run-tests.ps1` (or `-Quick`).

Results go to `testkit/results/` (not committed). Exit code 0 only when every suite passed, every count matched `tests/expected_counts.json` and no request left the computer. The run also rebuilds `client/app.html` from `index.html` and requires it to be byte-identical, and scans the three app files (`release_check`).

## Rules for workstream PRs into release/1.2.8

- `client/app.html` is generated: change `index.html`, then run `python testkit/tests/build_client_app.py` and commit both. Never edit `client/app.html` by hand.
- A PR that changes behaviour adds its own suite here (e.g. `tests/lib128_*_test.py`), registers it in `tests/run_all.py` `SUITES`, and updates `tests/expected_counts.json`. Existing suites and counts must keep passing; a PR never lowers an expected count or removes a check without saying why in the PR.
- Database changes come with an isolated PostgreSQL test (see `../sql/sandbox127/`) and are added to the end-to-end run (`../sql/e2e127/`, real PostgreSQL + real PostgREST + the real apps in Chromium).

## What changed from the release-package copy

Only path lookup: `tests/paths.py`, `tests/build_client_app.py` and `tests/p20_common.py` also look for the app one level up (the repository root), and `tests/lib127_test.py` finds `baseline124/` and `baseline125/` inside this folder. No check, expected count or app file changed.

## Contents

- `tests/` suites, mocked backend (`p121_backend.py`), network guard, runner, expected counts, fixtures.
- `tools/` the patch layers that built each Library release (`lib12_patch.py` ... `lib127_patch.py`, `engine12x.js`). Kept for reference; for 1.2.8 the repository `index.html` is the source.
- `data/` exercise catalog and review data used by the Library 1.1/1.2 suites.
- `baseline124/`, `baseline125/` the 1.2.4 and 1.2.5 apps, used by `lib127_test` L1/L2 (old app against the new database). Older baselines are in the release ZIPs, not needed by any suite.
