# Trainer Log — Phase 22 prototype: review brief

## What this is
`prototype.html` is a standalone, interactive phone mock-up of the approved Phase 22 mobile UX changes for Trainer Log (coach app + client app for logging workouts). Open it in any browser. It uses made-up sample data and does not touch the real app, client data or Supabase. It lives only in `prototype/phase22/` and changes no app files.

It is **not** production code. The real app is `index.html` (single file; Library 1.2.6 live, 1.2.7 corrective update in progress). Phase 22 implementation waits until 1.2.7 is verified and live.

## Files
- `prototype.html` — the prototype (plain HTML/CSS/JS, one file).
- `Phase22-proposal.txt` — text export of the audit + implementation proposal (findings M1–M24, packages A1–A5, B1–B8, track C, acceptance criteria, test plan).
- `DECISIONS.md` — copy of the decision register; D-008.1–.8 are the Phase 22 decisions (owner delegated them to Claude on 2026-12-17).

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

Out of scope (placeholders): Progress/Targets/Log tab content, exercise picker, sync, offline launch (deferred, D-008.6).

## Testing done
Headless Chromium (Playwright) at 390×844, 320×568 and 844×390: 24 scripted checks passed, 0 script errors. Covered: logging flow, set rows visible during rest, RIR fold, exercise swipe, tab-strip swipe vs. ignored main-area swipe, sheet focus and return, Back, Esc, reorder, drag-to-close, finish flows, no horizontal overflow, no text under 12 px.
Not tested: real touch feel on iPhone/Android, Wake Lock on a device, VoiceOver/TalkBack.

## What to review
1. Does each change match the proposal and decisions, with no scope creep or redesign?
2. Usability of the workout logging flow on a phone (especially the A1 docked rest bar).
3. Gesture conflicts: accidental swipes, conflicts with scrolling, iOS edge-swipe back.
4. Accessibility problems (focus order, labels, contrast, dialog behaviour).
5. Anything risky or hard to port into the real single-file app.
Please list concerns by priority and separate must-fix items from suggestions.
