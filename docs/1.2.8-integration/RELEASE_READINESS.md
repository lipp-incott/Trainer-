# Library 1.2.8 — combined release readiness (Claude 1, integration)

Date: 2026-12-18. Branch `release/1.2.8`. **Not published. `main` (live 1.2.7) untouched.** Production needs the owner's final approval.

## What is integrated
| Workstream | PR | Head merged | Review |
| --- | --- | --- | --- |
| D1 exercise-name fixes, custom-exercise muscles, Phase 23A media hookup | #5 | b0a1599 | ChatGPT (integrate) |
| Phase 23 first media batch (phase23/ folder only) | #10 | merged by owner | ChatGPT |
| Phase 22A docked rest timer, finish check (incl. warm-up-only / empty sets), RIR wording, keep screen on | #11 | b3da3ad | ChatGPT approved |
| Phase 22B compact header, zoom, contrast, 12 px floor, accessible tabs/dialogs, sticky error toasts | #13 | 45c9de7 | ChatGPT provisional, subject to this validation |
| Phase 22C swipes (off by default, Settings switch), phone Back = in-app Back | #15 | 3df7702 | ChatGPT provisional, subject to this validation |
| Phase 23A-C approved-only allowlist, tap-to-play player, optional offline cache (+5 refinements) | #14 | e341733 | ChatGPT confirmed refinements |

Order: #13, then #15, then #14. App code merged without textual overlap; `client/app.html` regenerated from `index.html` (identical to the merge result). Only conflicts were docs: decision IDs collided twice (PR 11 D-014 → D-016; PR 14 D-018 → D-019).

Candidate files (SHA-256): `index.html` 727cded1…b818, `client/app.html` 2c7bbd13…2414, `client/index.html` f8ad3dca…74 (unchanged since 1.2.6).

## Verified (automated, this environment: Linux, Chromium, real PostgreSQL 16 + PostgREST 12.2.3 for E2E)
- Full regression on the integrated app (`testkit/`): **1,686 passed, 0 failed**, 0 unmocked requests. Includes Phase 22 A+B+C acceptance and invariants: 83 checks, 0 pending (sync code byte-identical to the pinned 1.2.7 fingerprint; stored data after a scripted workout identical to 1.2.7), Phase 23 media 45, D1 10, muscles 7, 1.2.7 sync 51, backup/restore and import suites (lib122, reliab, lib121 round trip).
- New cross-feature suite `lib128_integration_test` (17/17), written for this integration:
  - Animation playback in the exercise detail sheet opened from the logging sheet; tap to play; plays from the verified cached copy.
  - Gesture exclusions with swipes ON: swipes on the playing video or the player frame change nothing; swipes elsewhere still work afterwards.
  - Phone Back while a clip plays closes only the top sheet, stops the clip, frees the object URL, stays in the app.
  - Six open/play/leave rounds (Back and close button): no clip or object URL left; then exactly one when playing again.
  - Accessibility: named play button, native controls, muted inline video, dialog with aria-modal.
  - Existing workout records unchanged by watching/swiping/Back; a 1.2.7 store opens unchanged; defaults on a 1.2.7 device: swipes off, cache off, no autoplay; device-only settings not written into workout data; no JS errors.
- End-to-end with the combined 1.2.8 apps on the 1.2.7 database alongside 1.2.4–1.2.6 apps: **44/44**. 1.2.8 has no database change, so no SQL step for this release.
- Raw outputs: `docs/1.2.8-integration/raw/gate-03-final/`.

## Observations (not blockers, owner/ChatGPT to note)
- **No clip is approved yet** (`media/approvals.json` empty), so users see no animation in 1.2.8 as built; pictures are exactly 1.2.7's. Playback was verified with a test-only allowlist of 3 real phase23 clips.
- The player appears in the exercise detail (library) sheet hero; the How-To panel shows the poster and cue only (as documented in docs/PHASE_23BC_PLAYER_CACHE.md).
- Existing 1.2.7 behaviour, unchanged by 1.2.8: about 20 s after the logging sheet opens, an exercise's planned weight stored as `"0"` is rewritten as `""` (seen identically on 1.2.7 and 1.2.8). Logged sets are not affected.
- Cross-tab cache concurrency: nonblocking follow-up (ChatGPT).

## Not verified (cannot run here)
- Real phones (iPhone/Safari, Android): swipe feel, wake lock, on-screen keyboard over the docked rest bar, real video decoding; VoiceOver/TalkBack.
- Real Supabase (no DB change in 1.2.8; E2E used real PostgreSQL + PostgREST with the 1.2.7 schema).
- Windows `run-tests.ps1` from `testkit/`.

## To release (needs owner)
1. ChatGPT final review of `release/1.2.8` at the commit named in HANDOFF.md.
2. Owner's final approval; then a release PR `release/1.2.8` → `main` (app files: `index.html`, `client/app.html`, `media/`, `phase23/` clips only if approved). No SQL.
3. Rollback: re-upload the 1.2.7 files (main at c7d5e41: index.html 1c684d70…07ec, client/app.html 5313faf4…4ed3).
