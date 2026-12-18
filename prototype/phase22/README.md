# Trainer Log — Phase 22 prototype: review brief

## What this is
`prototype.html` is a standalone, interactive phone mock-up of the approved Phase 22 mobile UX changes for Trainer Log (coach app + client app for logging workouts). Open it in any browser. It uses made-up sample data and does not touch the real app, client data or Supabase. It lives only in `prototype/phase22/` and changes no app files.

It is **not** production code. The real app is `index.html` (single file; Library 1.2.6 live, 1.2.7 corrective update in progress). Phase 22 implementation waits until 1.2.7 is verified and live.

## Files
- `prototype.html` — the prototype (plain HTML/CSS/JS, one file).
- `Phase22-proposal.txt` — text export of the audit + implementation proposal (findings M1–M24, packages A1–A5, B1–B8, track C, acceptance criteria, test plan).
- `DECISIONS.md` — copy of the decision register; D-011.1–.8 (formerly numbered D-008) are the Phase 22 design decisions and D-010 the build decisions; the canonical register is the repository-root DECISIONS.md (owner delegated them to Claude on 2026-12-17).

## What the prototype covers
| ID | Change |
|---|---|
| A1 | Rest timer + RIR prompt docked under Log Set; remaining set rows stay visible and editable during rest |
| A2 | Finish check: Keep logging (default) / Remove empty exercises / Finish anyway |
| A3 | "RIR" wording everywhere; the RIR prompt's off switch moved to the More menu and Settings |
| A4 | Workout progress shows exercises and sets separately |
| A5 | Keep screen on (Screen Wake Lock), on by default, Settings switch |
| B1 | Compact one-line client header on all tabs except Overview |
| B2 | Short/landscape screens: non-sticky header, smaller tab bar, two-column logging; narrow: sync pill becomes a dot |
| B3/B4 | Pinch zoom allowed, 16 px inputs, data text at least 4.5:1 contrast, no text under 12 px |
| B5/B6 | Real buttons, aria-current tabs, labelled set inputs; sheets are dialogs with focus moved in and returned, Esc closes |
| B7 | Reorder exercises with ▲▼ (no drag needed) |
| B8 | Toasts above the tab bar; error toasts stay until tapped; exercise names wrap to 2 lines |
| 22.2 | Pull sheets down by handle/title to close; pull the exercise header down to close the logging screen |
| 22.3 | Swipe between client tabs; on a live Workout tab only the client header strip responds |
| 22.5 | Swipe the exercise header for next/previous exercise; never over set rows |
| 22.6 | Phone Back closes the top sheet, then the logging screen (History API) |
| 22.7 | Direction-aware slide transitions; off under Reduce Motion |

Out of scope (placeholders): Progress/Targets/Log tab content, exercise picker, sync, offline launch (deferred, D-011.6).

## Testing done
Headless Chromium (Playwright) at 390×844, 320×568 and 844×390: 24 scripted checks passed, 0 script errors. Covered: logging flow, set rows visible during rest, RIR fold, exercise swipe, tab-strip swipe vs. ignored main-area swipe, sheet focus and return, Back, Esc, reorder, drag-to-close, finish flows, no horizontal overflow, no text under 12 px.
Not tested: real touch feel on iPhone/Android, Wake Lock on a device, VoiceOver/TalkBack.

## Revision 2 (2026-12-17): fixes for the first independent review
The first review approved the direction and raised six findings. All six are fixed in `prototype.html`:

| # | Finding | Fix | Evidence (tests/review-fixes-results.txt) |
|---|---|---|---|
| 1 | Editing logged sets | Logged sets stay editable and save as you type. A "Saved" tick confirms, and clearing a field restores the logged value instead of saving a blank | 5 checks |
| 2 | Rest timer + next set visible | After Log Set the screen scrolls just enough to show the rest controls without hiding the next set. A small timer also sits in the top bar while resting. New 375×667 size option | 16 checks at 390×844, 375×667, 320×568, 844×390; screenshots in `screenshots/` |
| 3 | No interruptions while typing | Messages render in their own layer. Timer expiry and background updates never rebuild the screen while a field is focused; they wait until you leave the field | 5 checks (same input keeps focus and typing continues through timer expiry and message hide) |
| 4 | Pink button contrast | Filled buttons with white text use a slightly deeper red (#d0404e→#c43846, ≥4.6:1). The RIR "2" button uses dark text. The accent colour elsewhere is unchanged | axe-core colour-contrast: 0 violations on 4 screens |
| 5 | Wake lock scope | Held only on the live Workout tab or the logging screen, while the page is visible. Released on other tabs, after finishing, or when switched off. Re-acquired when the page is visible again. One request at a time | 9 checks with an instrumented Wake Lock |
| 6 | Gesture interference | Swipes need a clearly horizontal movement (2:1). They are ignored when they start within 24 px of the screen edge (left to iOS back), on inputs, on rest controls or in reorder mode. They are all off when the Settings switch is off | 9 checks using real touch events (CDP), including positive controls |

Totals: 49/49 new checks and 24/24 original checks pass, with 0 script errors (headless Chromium via Playwright, touch emulation). Still not verified: feel on a real iPhone/Android, real Wake Lock behaviour on a device, and VoiceOver/TalkBack.

To re-run: serve this folder at `http://localhost:8766/` as `index.html` (for example, copy `prototype.html` to `index.html` and run `python3 -m http.server 8766`), then `node tests/regression.js` and `node tests/review-fixes.js` (these need `playwright` and `axe-core`). `window.__proto` is a test hook in the prototype only.

## What to review
1. Does each change match the proposal and decisions, with no scope creep or redesign?
2. Usability of the workout logging flow on a phone (especially the A1 docked rest bar).
3. Gesture conflicts: accidental swipes, conflicts with scrolling, iOS edge-swipe back.
4. Accessibility problems (focus order, labels, contrast, dialog behaviour).
5. Anything risky or hard to port into the real single-file app.
Please list concerns by priority and separate must-fix items from suggestions.
