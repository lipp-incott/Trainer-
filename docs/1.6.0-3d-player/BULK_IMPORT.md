# 1.6.0: 200 movements (D-050)

Asked for by the owner on 2026-12-30. Coverage only: the player and the app's look did not change. Not merged, not deployed.

## Where it stands
`python3 tools/demo3d/import_bulk.py --report` prints the current numbers. On 2026-12-30:

| | |
|---|---|
| Imported movements | 200 (233 exercises and variations) |
| Incorrect-form demonstrations that came with them | 579 |
| Matched exactly | 300 exercises and variations, 67 of them verified but not imported |
| Questionable, a coach decides | 69 |
| Unmatched, no motion in the pinned snapshot | 52 |
| Imported with a thumbnail | 233 of 233: 77 new pictures from the motions, the others are approved pictures |
| Approved | 1 (conventional Deadlift, correct form), 0 mistakes |

List with pictures for the individual approvals: [BULK_REVIEW.md](BULK_REVIEW.md).

**The private priority list of the owner had not arrived when this was built.** The 200 were chosen in this order: exercises with one of the owner's thumbnails, ChatGPT's queue (PR 48), the rest of the library. When the list is here, run the import again with `--priority`; matched exercises from it go first.

## Pipeline
1. `tools/demo3d/mapping.json`: the verified pairs. Each was compared with the instructions in the library, the approved thumbnail and pictures of the motion: same equipment, position, grip, side, direction.
2. `tools/demo3d/review-queue.json`: everything else, with the reason and the nearest motion. Never imported, never shown.
3. `import_bulk.py UPSTREAM [--target 200] [--priority FILE]`: checks commit, file, body, muscles and mistakes of every pair, writes candidates.json, then runs assets.py. The first 23 rows and their hashes stay as they are, so the Deadlift approval keeps its value. The priority file must lie outside the repository; nothing of it is written.
4. `tools/thumbnails/from_motion.py`: pictures for imported exercises without one. Never replaces a picture. Then `tools/thumbnails/embed.py`.
5. `tools/demo3d/embed.py`, `testkit/tests/build_client_app.py`, `tools/demo3d/review_doc.py`.

## Names and history
- No record, name or variation is rewritten. A 3D demonstration is a lookup when a row is drawn.
- Names the owner confirmed as the same exercise (the `XC` table of 1.4.4 and 1.4.7) lead to the same motion, for example Bench to Bench Press, Pause Bench to nothing, because there is no paused motion.
- Names that were logged but have no library entry (28, for example Kettlebell Swings) are matched by their exact name; id `name:<key>`.

## Size
media/demo3d is 60 MB for 200 movements (12 MB for 23). The apps do not get bigger: nothing is loaded before a tap, then 0.2 to 3.5 MB for that one movement. The 77 new thumbnails are 1 MB together and load like the others, only when they come into view.

## Limits
- Pictures made from motions show the 3D figure, not the person of the approved pictures. Same backdrop, greys and red.
- Two variations that showed the picture of their exercise have their own now: Deadlift / deficit and Reverse Fly / machine.
- Matching was done by Claude from pictures and instructions. A coach has to check every movement before it is approved.
