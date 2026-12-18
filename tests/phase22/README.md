# Phase 22 test scaffolding

`phase22_test.py` runs the real coach app (`index.html`) in headless Chromium with mocked Supabase and the release package's network guard, like the other suites in `tests/`.

- **INV** checks must pass on Library 1.2.7 today and after every Phase 22 slice:
  - The sync code (every `clg*`/`im*`/`sb*` definition) is byte-identical to the pinned fingerprint.
  - The stored data after a scripted workout (3 exercises × 3 sets, typed values, RIR ratings, finish) equals the pinned result.
  - No page errors.
- **ACC** checks are the Phase 22 acceptance criteria. They report **PENDING** until a track is built. `TL_P22=A`, `A,B` or `A,B,C` makes them binding.

Run it from a release folder whose `tests/` holds `paths.py`, `netguard.py` and `p121_backend.py` (they're in the release package, not yet in this repository):

```
TL_ROOT=<folder with index.html, client/index.html, client/app.html> python tests/phase22/phase22_test.py
```

`--pin` rewrites `fixtures/` from the app under test. Use it only on a reviewed release (1.2.7 now, re-pinned on the released 1.2.7 / 1.2.8 per IMPLEMENTATION-PLAN §8).

## Baseline on the 1.2.7 candidate (index.html 65e0827f…, 2026-12-18)

23 checks: 0 failed, 16 pending. The INV checks pass and are stable across repeated runs. The pending checks show today's behaviour that Phase 22 changes, for example:
- The rest card covers the next set (the test has to focus the input because a click is intercepted by "Turn off RPE").
- The Workout tab content starts at 50% of the screen height.
- 19 text elements under 12 px in the logging sheet.
- Phone Back leaves the app (`about:blank`).

Full output: `results.txt`.

## Not covered yet

- Personal/client app (`client/app.html`): it uses different navigation (`setTab` isn't defined there), so it needs its own driver. To be added with slice P22-1.
- The prototype suites (`prototype/phase22/tests/`) for swipe, wake lock and contrast details. They'll be ported into this file as each slice is built.
