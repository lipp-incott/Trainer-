# Phase 22: implementation and test plan (against the Library 1.2.7 candidate)

Status: **ready to start when 1.2.7 is verified and live. No app files have been changed.**
Prepared 2026-12-17. The design is the approved prototype in this folder (`prototype.html`, revision 2, approved by the independent review). Implementation must match it. Any change to the design goes back for approval.

## 1. Baseline and order

| Step | What | Gate |
| --- | --- | --- |
| 1 | Library 1.2.7 (PR 7) | Verified, approved and live. The real build must match the PR 7 hashes: `index.html` 65e0827f…3bc9, `client/app.html` 0ad9798b…23dd |
| 2 | Library 1.2.8 D1 exercise-name data (PR 5) | Merged and live, or explicitly sequenced after Phase 22 by the coordinator |
| 3 | Phase 22 starts | A fresh branch from `main` at the live 1.2.7 (or 1.2.7 + 1.2.8) commit. The code map below is re-checked on that exact commit before the first edit |

This plan was checked against the 1.2.7 candidate. It was rebuilt from `main` (1.2.6, `be8ca7ec…`) plus the PR 7 diffs, and the result matches the PR 7 hashes. `index.html` grows from 2,619 to 2,710 non-empty lines. In 1.2.7 the only changed or new functions are in sync (`clgPend`, `clgRows`, `clgReread`, `clgAck1`, `clgVerRun`, `clgRecon`, `clgAuto`/`clgAuto126`, `imUs`, `imTs`, `imAcc`, `imNewer`) and the rest-time wheels (`restBtn`, `whS`, `whU`, `whE`). **None of the functions Phase 22 edits were changed by 1.2.7.** PR 5 changes exercise data only.

## 2. What Phase 22 must not touch

- Sync and acknowledgement: every `clg*`, `im*` and `sb*` function, `tl_clgver`, `mark_log_imported*`.
- The 1.2.7 rest-time wheels: `restBtn` and `whS`/`whU`/`whE` as redefined at the end of the 1.2.7 file. A1 changes the rest **bar** only, never the wheels sheet.
- Exercise data, definitions, muscle mapping, the picker's contents, media (`ex/`, `gv/`).
- Stored data shapes, localStorage keys, backup/restore, workout calculations. New preferences go in the existing `pref` object as new keys (`pref.wakeOff`, `pref.swipeOff`). They are device-only, like `rtOff`/`rpeOff`, and older builds ignore them.
- `client/index.html`'s older workout screen (D-008.7).
- `client/app.html` is never edited by hand. It is regenerated with `tests/build_client_app.py`.

## 3. Code map (line numbers from the 1.2.7 candidate `index.html`)

| Package | Functions (line) | Change |
| --- | --- | --- |
| A1 Docked rest bar | `rbR` 719, `rtShow` 732, `rtHide` 733, `afterLog` 710, `#rb` CSS | `#rb` moves from a fixed overlay into the logging sheet, under Log Set. Add a top-bar mini timer and the "fit" scroll after logging (prototype `fitRest`) |
| A2 Finish check | `finS` 1782, `sumS` 601 | New check sheet before `finS` sets `fin`. "Remove empty" only drops exercises with no done sets |
| A3 RIR wording | `rbR` 719, `rpeSet` 2677, More menu, Settings | Labels and toasts say RIR. The prompt loses its off button. `pref.rpeOff` keeps its name |
| A4 Progress | `tWork` 1539, logging progress line | Display "x of y exercises · a of b sets". Analytics counting is unchanged |
| A5 Keep screen on | new `wakeSync()`, called from `R()` and `visibilitychange` | Prototype rules: only on the live Workout tab or logging sheet, one request at a time, re-acquired on return, released otherwise |
| B1 Compact header | `pfHead` 1450, client tab renderers | Overview keeps `pfHead`. Other tabs get the one-line row |
| B2 Short screens | header and `#nv` CSS | Height and width media queries (the prototype uses container queries only because of its phone frame) |
| B3 Zoom, contrast | viewport meta (all 3 files), `--m2` uses, primary button colours | Remove `maximum-scale=1`. Filled buttons use #d0404e→#c43846. RIR "2" uses dark text |
| B4 Text floor | about 75 CSS rules, about 30 inline sizes | Nothing under 12 px |
| B5 Buttons, names | `navH` 1440, `xrow` 1536, calendar cells, set inputs | `<button>`/`aria-current`, set input labels such as "Set 2 reps" |
| B6 Sheets | `sheet` 1437, `shClose` 1439, `goBack` 606 | `role=dialog`, `aria-modal`, focus in and back, ✕ labels, Esc |
| B7 Reorder | `roBar` 1534 (currently hard-disabled with `false?`), `roT` 1533, `mvX` 1532 | Enable it, and reach it from the workout ⋯ menu |
| B8 Toasts, names | `toast` 745, `.xn` CSS | Toast layer above the nav. `err` toasts stay until tapped. This includes 1.2.7's new sync toasts, which is intended |
| Review fix 1 | set inputs in the logging sheet | Logged sets stay editable and save on input. A blank keeps the logged value. A "Saved" tick appears. Same stored fields as today |
| Review fix 3 | `R()` (143 call sites), `toast` | Add `Rsoft()`: if a logging input has focus, defer the render to `focusout`. Timer expiry, sync (`clgAuto` path) and toast timeouts call `Rsoft()`. User actions still call `R()`. `R()` restores focus and caret by id |
| Track C | new gesture block; hooks in `sheet`, `go`/`goBack`, `setTab` 1443, calendar, progress period, logging header | Prototype rules: 2:1 horizontal, 24 px edge zones left to iOS, never on inputs, rest bar or reorder mode, Settings switch. 22.6: `pushState` per sheet/screen, `popstate` → `goBack()` |

## 4. Build slices (one PR each, each independently revertable)

1. **P22-1 Workout screen:** A1–A4 plus review fixes 1 and 3.
2. **P22-2 Keep screen on:** A5.
3. **P22-3 Layout and accessibility:** B1–B8.
4. **P22-4 Gestures and Back:** track C (22.1–22.7).

Each slice is rebuilt into `client/app.html` with `build_client_app.py`, tested on its own, and goes to ChatGPT review as a PR before the next starts.

## 5. Automated test plan (no manual staging tests needed)

All tests run in this workspace: Python and Playwright with mocked Supabase (`tests/run_all.py`), headless Chromium with touch emulation, and the network blocked.

| Area | Check | How |
| --- | --- | --- |
| Regression | The full existing suite (1.2.6 1,473 checks, plus 1.2.7 and 1.2.8 additions) is unchanged | `tests/run_all.py`, before and after each slice |
| Data integrity | Stored data is identical before and after a scripted workout, apart from the workout itself. The same check covers backup → restore | Fingerprint `localStorage` and the backup JSON; diff |
| Coach and client parity | Every check runs on both builds | Run each scenario against `index.html` and `client/app.html` |
| A1 / fix 2 | The next set's reps and weight, the rest time and Skip are all visible after Log Set | At 390×844, 375×667, 320×568 and 844×390 (from the prototype suite) |
| Fix 1 | A logged set edit is stored, survives navigation, a blank restores the value, and volume updates | Port `tests/review-fixes.js` section 1 |
| Fix 3 | The same input keeps focus and caret through timer expiry, a toast, and a mocked sync that returns new data | Mocked Supabase response timed during typing |
| A2 / A4 | All three finish choices, and progress never over 33% with 1 of 3 done | Scripted |
| A5 | Request and release sequence across tabs, finish, switch, hidden/visible | Instrumented `navigator.wakeLock` (from the prototype suite) |
| B3 / B4 | 0 axe-core colour-contrast violations, no text under 12 px, no sideways overflow at 320 px | axe-core and a DOM sweep on all audited screens |
| B5 / B6 | Every control is reachable with Tab, focus goes into sheets and back, Esc closes, and labels are present | Keyboard script and axe-core rules for names, roles and dialogs |
| Track C | Positive and negative swipe cases, vertical scroll, edge zones, inputs, rest bar, reorder, switch off | CDP touch events (from the prototype suite) |
| 22.6 | Back closes the top sheet, then the screen. The Supabase sign-in link still works | `history.back()` script, plus the existing auth-link test |
| Sync untouched | All 1.2.7 sync tests still pass, and Phase 22 changes no sync function | The 1.2.7 suite, plus a hash check that the `clg*`/`im*` function bodies are byte-identical to 1.2.7 |

**Cannot be automated:** how swipes feel on a real iPhone or Android, real Wake Lock behaviour, and VoiceOver/TalkBack. These are reported as "not verified" and never as passed (see decision P22-D3).

## 6. Release and rollback

- Each slice is a PR for ChatGPT review. Nothing is published without the owner's approval.
- No database or Supabase changes. Rollback is re-uploading the previous `index.html` and `client/app.html` (and `client/index.html` if B3's viewport change is shipped). New `pref` keys are ignored by older builds.
- Gestures have a Settings kill switch.

## 7. Decisions needed (sent to the coordinator to batch)

| ID | Question | Recommendation |
| --- | --- | --- |
| P22-D1 | Release vehicle: one Phase 22 release, or two (A+B, then C gestures)? | Two releases. Gestures carry the most device-specific risk |
| P22-D2 | Release order relative to 1.2.8 D1 (exercise names) | 1.2.7 → 1.2.8 D1 → Phase 22. Phase 22 rebases on whatever is live |
| P22-D3 | With no manual phone testing, should swipe gestures ship **off by default** until a real-device check happens? (D-008.8 assumed on) | Ship gestures off by default, with a one-line "Try swipe gestures" switch in Settings. Turn them on by default after one short phone check, or after a period with no issues |
| P22-D4 | The deeper red for white-text buttons applies app-wide, not only on Phase 22 screens | Yes. It's a contrast fix and was approved in the prototype |
