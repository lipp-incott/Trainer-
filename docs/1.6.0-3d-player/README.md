# 1.6.0 interactive 3D exercise demonstrations

Status: release candidate for final review by ChatGPT and the owner. Not merged, not deployed, no SQL. Foundation: PR 48 (discovery and review queue).

## What the person sees
**Update 2026-12-30: 200 movements are imported, see [BULK_IMPORT.md](BULK_IMPORT.md).** The text below was written for the first 23; numbers there count those.

244 exercises and variations have a 3D demonstration in correct form (D-053, list: [BULK_REVIEW.md](BULK_REVIEW.md)). 25 mistakes on 10 of them are approved; only there the Correct Form / Incorrect Form tabs show. With an approved motion:
- The figure stands in place on the exercise page (D-061) and loads when the page is opened; it is the only demonstration there. A variation with its own motion shows "· 3D" in the variation list and plays in the same place. In How-To during a workout a tap on the picture opens the player. Exercises without a motion say so: [COVERAGE.md](COVERAGE.md).
- **Thumbnails** with a small cube mark open the same demonstration directly: Exercise Library (list and grid), workout in progress and workout sheet, Add and Replace exercise, Program Builder (programs, templates, a program in use), in both apps. The picture stays the static one. The rest of the row works as before, and holding the picture still moves or groups the exercise. In the library's selection mode a tap on the picture selects.
- It opens a sheet: drag to turn (all the way round), pinch to zoom, Reset view, Play / Pause, 0.25× 0.5× 1× 1.5×, and a button per muscle (tapping a muscle on the figure does the same).
- While it loads, and when loading fails, the thumbnail is shown, with "Try again", and nothing older (D-061). Without WebGL 2 the thumbnail stays and a line says that this browser cannot show the demonstration.

## Rules in the code
- **Exact match only** (`d3Find`): stored exercise name, permanent id and variation id must all match. SSB Squat (same id as Squat), Lat Pulldown Machine, a paused bench press and unmerged short names such as "Bench" get no 3D. An exercise the person renamed, matched themselves, gave a picture, or created gets none either.
- **Approval** (tools/demo3d/approvals.json, embed.py): coach and owner, pinned to one hash over the files (motion, body, skin, equipment, player) and what the app says about them (name, id, variation, muscles, strengths). `ON=0` in embed.py is the off switch.
- **Loading races** (`d3Load`): every attempt has its own mark. An answer, an error or a time-out of an attempt that was closed, replaced by another exercise or by "Try again" changes nothing. One download of the player script for everybody who waits for it.
- **Cleanup** (`dispose` in entry.ts, `d3Stop`; `shOff`, `shClose`, `shDrop` in index.html): closing the sheet, phone Back, going to another page, assigning a program, a failed load and leaving the app give back shapes, pictures, the graphics context and the canvas memory, and stop the drawing loop.
- **Loading**: nothing at start. On the exercise page a moment after it opens, elsewhere after a tap, only the files of that motion, all from our own address under media/demo3d/v1-61230a8/. Normal browser cache, no other storage. A changed file needs a new folder name (`snapshot`) once a version is public.
- **One figure at a time**: closing, phone Back or leaving the page gives the graphics memory back; in the background it pauses; reduced motion starts paused.
- **The screen below stays as it is**: closing a demonstration redraws nothing, so scroll position, open exercise, search, selection and typed values are untouched. If a sync changed something meanwhile, the normal redraw follows.
- **Nothing is stored or changed**: workouts, names, ids, variations, thumbnails, `mus()` and the Recovery Heat Map are not touched.
- **Correct Form / Incorrect Form**: two tabs directly below the figure. Incorrect Form lists the common mistakes TalktoFit ships for that motion (70 for the 23 motions, one of them ours), plays the chosen one and marks its body region red. Back in Correct Form the same place is green at the same moment; a muscle, Reset view or a second tap on Correct Form shows the whole movement again. The mistakes are in the same motion files, so nothing more is downloaded. "Rushing the reps" (Seated Leg Curl, Spider Curl) is the correct movement at double speed, as upstream made it.
- **Each mistake is approved on its own**, with coach, owner and its own hash over the movement plus its words and marked region. A movement approved without mistakes shows no tabs. The review copy shows all of them.

## Files
| File | Purpose |
|---|---|
| tools/demo3d/app.js | the app side, written into index.html by embed.py |
| tools/demo3d/candidates.json, approvals.json | the imported motions and those the owner rejected; approvals |
| tools/demo3d/upstream/ | unmodified copy of the TalktoFit web player, commit 61230a8 |
| tools/demo3d/entry.ts, build.mjs | our wrapper; bundles player and three.js 0.188.0 (598 KB, 152 KB gzipped) |
| tools/demo3d/assets.py | copies the files of the chosen motions from an upstream checkout |
| tools/demo3d/motions/deadlift.py | our corrected conventional deadlift (D-047); needs numpy and an upstream checkout, gives the same file every time |
| tools/demo3d/build_review_copy.py | review copy with made-up data and no cloud; its list switches between the release state and all candidates |
| tools/demo3d/mapping.json, review-queue.json, import_bulk.py | the bulk import, see BULK_IMPORT.md |
| media/demo3d/v1-61230a8/ | 200 motions, male body, 560 files, 60 MB |

Rebuild: `cd tools/demo3d && npm ci && node build.mjs`, then embed.py, then testkit/tests/build_client_app.py.

## Limits and open choices
- Male body only. The female body is available upstream: about 1.5 MB to load instead of the male files, plus one more file per motion in the repository.
- All 145 candidate rows of the queue would be roughly 40 to 60 MB in the repository (estimate from these 23); adding them is data work, no code.
- Both apps say version 1.6.0 (`AXV`).
- The files of all imported motions are in the repository and are published with the app, also those not approved; the app never asks for them.
- Approvals: `approvals.json` with two hashes, `sha256` (what was reviewed) and `identity` (who gets it: other names, permanent ids, meaning of the variation, and since D-062 the displayed name and the instructions, read from the running app into `shown.json` by shown.py); `aliases.json` holds which other names count (D-051). The owner decides in the page described in [OWNER_REVIEW.md](OWNER_REVIEW.md). Phone check: [IPHONE_CHECKLIST.md](IPHONE_CHECKLIST.md).
- Review material: [REVIEW_SHEET.md](REVIEW_SHEET.md), [LICENSES.md](LICENSES.md), test evidence [gate.txt](gate.txt).
