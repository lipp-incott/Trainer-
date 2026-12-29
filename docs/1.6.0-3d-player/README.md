# 1.6.0 interactive 3D exercise demonstrations: prototype

Status: prototype for review by ChatGPT and the owner. Not merged, not deployed, no SQL. Foundation: PR 48 (discovery and review queue).

## What the person sees
Nothing yet. No motion is approved, so both apps look and behave like 1.5.0. With an approved motion:
- "View in 3D" on the exercise page in the Library and in How-To during a workout. A variation with its own motion shows "· 3D" in the variation list.
- It opens a sheet: drag to turn (all the way round), pinch to zoom, Reset view, Play / Pause, 0.25× 0.5× 1× 1.5×, and a button per muscle (tapping a muscle on the figure does the same).
- While it loads, and when loading fails, the existing thumbnail is shown, with "Try again". Without WebGL 2 the button does not appear.

## Rules in the code
- **Exact match only** (`d3Find`): stored exercise name, permanent id and variation id must all match. SSB Squat (same id as Squat), Lat Pulldown Machine, a paused bench press and unmerged short names such as "Bench" get no 3D. An exercise the person renamed, matched themselves, gave a picture, or created gets none either.
- **Approval** (tools/demo3d/approvals.json, embed.py): coach review and owner approval, pinned to a hash over motion, body, skin, equipment and player. `D3ON=0` in embed.py is the off switch.
- **Loading**: nothing at start. After a tap only the files of that motion, all from our own address under media/demo3d/v1-61230a8/. Normal browser cache, no other storage. A changed file needs a new folder name (`snapshot`) once a version is public.
- **One figure at a time**: closing, phone Back or leaving the page gives the graphics memory back; in the background it pauses; reduced motion starts paused.
- **Nothing is stored or changed**: workouts, names, ids, variations, thumbnails, `mus()` and the Recovery Heat Map are not touched.
- **Correct Form / Incorrect Form**: two tabs directly below the figure. Incorrect Form lists the common mistakes TalktoFit ships for that motion (70 for the 23 motions, one of them ours), plays the chosen one and marks its body region red. Back in Correct Form the same place is green at the same moment; a muscle, Reset view or a second tap on Correct Form shows the whole movement again. The mistakes are in the same motion files, so nothing more is downloaded. "Rushing the reps" (Seated Leg Curl, Spider Curl) is the correct movement at double speed, as upstream made it.
- **Each mistake is approved on its own**: `"mistakes":{"flare":"Elbows flare out"}` in the approval row, id and exact words. A movement approved without mistakes shows no tabs. The review copy shows all of them.

## Files
| File | Purpose |
|---|---|
| tools/demo3d/app.js | the app side, written into index.html by embed.py |
| tools/demo3d/candidates.json, approvals.json | the 23 candidates and the motions the owner rejected; approvals (empty) |
| tools/demo3d/upstream/ | unmodified copy of the TalktoFit web player, commit 61230a8 |
| tools/demo3d/entry.ts, build.mjs | our wrapper; bundles player and three.js 0.188.0 (598 KB, 152 KB gzipped) |
| tools/demo3d/assets.py | copies the files of the chosen motions from an upstream checkout |
| tools/demo3d/motions/deadlift.py | our corrected conventional deadlift (D-047); needs numpy and an upstream checkout, gives the same file every time |
| tools/demo3d/build_review_copy.py | review copy with made-up data and no cloud |
| media/demo3d/v1-61230a8/ | the 23 motions, male body, 80 files, 12.0 MB |

Rebuild: `cd tools/demo3d && npm ci && node build.mjs`, then embed.py, then testkit/tests/build_client_app.py.

## Limits and open choices
- Male body only. The female body is available upstream: about 1.5 MB to load instead of the male files, plus one more file per motion in the repository.
- All 145 candidate rows of the queue would be roughly 40 to 60 MB in the repository (estimate from these 23); adding them is data work, no code.
- The app version still says 1.5.0. Change `AXV` with the release.
- Review material: [REVIEW_SHEET.md](REVIEW_SHEET.md), [LICENSES.md](LICENSES.md), test evidence [gate.txt](gate.txt).
