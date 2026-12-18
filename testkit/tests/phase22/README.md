# Phase 22 test scaffolding

`phase22_test.py` runs the real coach app (`index.html`) in headless Chromium with mocked Supabase and the release package's network guard, like the other suites in `tests/`.

- **INV** checks must pass on Library 1.2.7 today and after every Phase 22 slice:
  - The sync code (every `clg*`/`im*`/`sb*` definition) is byte-identical to the pinned fingerprint.
  - The stored data after a scripted workout (3 exercises × 3 sets, typed values, RIR ratings, finish) equals the pinned result.
  - No page errors.
- **ACC** checks are the Phase 22 acceptance criteria. They report **PENDING** until a track is built. `TL_P22=A`, `A,B` or `A,B,C` makes them binding.

Run it from a release folder whose `tests/` holds `paths.py`, `netguard.py` and `p121_backend.py` (the 1.2.7 version; they're in the release package until the suite lands in this repository). Playwright 1.63 with `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`, or set `TL_CHROMIUM` to a Chromium binary:

```
TL_ROOT=<folder with index.html, client/index.html, client/app.html> python tests/phase22/phase22_test.py
```

`--pin` rewrites `fixtures/` from the app under test. Use it only on a reviewed release (1.2.7 now, re-pinned on the released 1.2.7 / 1.2.8 per IMPLEMENTATION-PLAN §8).

## Baseline on the released 1.2.7 (index.html 1c684d70…07ec, 2026-12-18)

Fixtures re-pinned on the released 1.2.7 (84 sync definitions). 1.2.7: 23 checks, 0 failed, 16 pending (the pending ones show today's behaviour that Phase 22 changes: the rest card covers the next set, the Workout tab starts at 50% of the screen, small text, phone Back leaves the app).

## Phase 22A (this branch)

`TL_P22=A`: 58 checks, 0 failed, 8 pending (the Track B and C checks). Track A is checked on both builds: the coach app (`index.html`) and the generated client app (`client/app.html`, signed in against the mocked Supabase). It covers:
- A1 docked rest bar at 390×844, 375×667, 320×568 and 844×390: after Log Set the next set, RIR buttons, rest time, Skip and Log Set are all on screen and not covered; mini timer; still docked after moving to the next exercise; back to the 1.2.7 floating bar when the sheet is closed during rest.
- A2 each finish choice (Keep logging, Remove empty exercises, Finish anyway) checked against stored data.
- A3 RIR wording; the off switch is in More and Settings, not in the prompt; same `pref.rpeOff` key.
- A4 progress text.
- A5 keep screen on with an instrumented `navigator.wakeLock`: held on the live Workout tab, released on another tab, when hidden, when finished and when switched off; asked for again on return and after the system drops it; never two requests at once.
- Review fix 3: a background `shR()`+`R()` keeps the field, keyboard and typed text; the waiting redraw runs on blur; a change to the open workout redraws at once.

Full output: `results.txt`.

## Not covered

- Real devices: wake lock, swipe feel, the on-screen keyboard over the docked rest bar, VoiceOver/TalkBack (see IMPLEMENTATION-PLAN §4 on PR #6).
