# 1.6.0: 200 movements (D-050)

**Superseded for the full-coverage expansion:** see [FULL_COVERAGE_BATCH1.md](FULL_COVERAGE_BATCH1.md). The historical counts below describe the initial release candidate only.

Asked for by the owner on 2026-12-30. Coverage only: the player and the app's look did not change. Not merged, not deployed.

## Where it stands
`python3 tools/demo3d/import_bulk.py --report` prints the current numbers. After the reconciliation of 2026-12-31:

| | |
|---|---|
| Imported movements | 207 (244 exercises and variations) |
| Incorrect-form demonstrations that came with them | 601 |
| Matched exactly | 309 exercises and variations, 65 of them verified but not imported |
| Questionable, a coach decides | 49 |
| Unmatched, no motion in the pinned snapshot | 56 |
| Imported with a thumbnail | 244 of 244: 82 new pictures from the motions (23 of them taken again from another side on 2026-12-31), the others are approved pictures |
| Approved | all 244 exercises and variations in correct form, 25 mistakes (D-053) |

List with pictures for the individual approvals: [BULK_REVIEW.md](BULK_REVIEW.md).

**Reconciled with the owner's private priority list (ChatGPT's mapping audit) on 2026-12-31.** The list stays outside this repository; nothing of its counts, dates or order is written here.
- Every exercise of it with a verified motion is imported.
- Added: Preacher Curl (library text and approved picture both show the EZ bar), Barbell Snatch, Burpee, Hollow Body Hold, Cable Row - Wide Grip, Underhand Machine Row, Banded Pallof Press, Cable Hammer Curl. That made 208 movements; none of the first 200 was taken out.
- **Answers of the owner, 2026-12-30 (evening):** Lunge is a forward lunge (motion with dumbbells at the sides, as in the approved picture). Barbell Lunge is done in reverse. Walking Lunge uses the motion with dumbbells at the sides. Arnold Press, seated and standing, shares one motion, which stands; the owner does not want separate ones. That makes 210 movements. These are choices of the motion, not approvals.
- Moved to the review queue: Deltoid Raise, because the name does not say the direction.
- Kept although the audit names other motions: Reverse Fly (approved picture: chest on an incline bench) and Barbell Shoulder Press (library: seated).

**Taken out on 2026-12-31 at the owner's request:** Reverse Crunch and Calf Press On The Leg Press Machine (never used; no longer offered; workouts keep them) and the machine motion of the Assisted Pull Up.

## Second reconciliation, 2026-12-31 (ChatGPT's review of a53d2be)
Top 200 of the private list: **126 imported, 28 questionable, 46 without a motion.** The two exercises ChatGPT could not account for are part of the 46 and now have their own rows in the queue:
- **Banded Delt Fly (Delt Fly wBand):** no match. The band motions of the snapshot are a lateral raise and a face pull; the delt flies use dumbbells, cables or a machine.
- **Kettlebell Box Squat:** no match. The box squats are without weight or with a barbell; the kettlebell squat has no box.

All 682 motions of the snapshot were gone through once more for the other 72 (28 and 44). No further exact match: each nearest one differs in equipment, side, direction, position or grip, and the reason is in review-queue.json. The number stays 126.

**Assisted Pull Up:** the library entry behind the name is Band Assisted Pull-Up (permanent id and how-to text), the approved picture shows the machine with the knee pad, and so does the chosen motion. The two do not fit together, so the owner was asked. Answer of 2026-12-31: the **band**. The exercise uses the motion of the Band Assisted Pull-Up. Its approved picture still shows the machine; a new picture is the owner's decision.

## What 1.6.0 does not show, and why
| | Reason |
|---|---|
| 576 of 601 incorrect-form demonstrations | not approved one by one; 18 of them are also marked as hard to tell from the correct form |
| Reverse Crunch, Calf Press On The Leg Press Machine | taken out by the owner on 2026-12-31 (never used) |
| Machine motion for Assisted Pull Up | the owner means the band |
| Long-bar motion for Lat Pulldown, Close Grip | the owner means the V-handle |
| 49 exercises and variations | questionable match, a coach decides (`review-queue.json`) |
| 56 exercises and variations | no motion in the pinned snapshot |
| 65 exercises and variations | verified match, not imported (outside the scope of 200 movements) |

They keep their pictures and videos as before. The six movements that were on the exclusion list of the 190 (doubtful) and the 12 squats were corrected; the owner approved them at 19:03 UTC, 11 of the squats through the Squat (D-053).

## Pipeline
1. `tools/demo3d/mapping.json`: the verified pairs. Each was compared with the instructions in the library, the approved thumbnail and pictures of the motion: same equipment, position, grip, side, direction.
2. `tools/demo3d/review-queue.json`: everything else, with the reason and the nearest motion. Never imported, never shown.
3. `import_bulk.py UPSTREAM [--target N] [--priority FILE]`: checks commit, file, body, muscles and mistakes of every pair, writes candidates.json, then runs assets.py. The first 23 rows and their hashes stay as they are, so the Deadlift approval keeps its value. The priority file must lie outside the repository; nothing of it is written.
4. `tools/thumbnails/from_motion.py`: pictures for imported exercises without one. Never replaces a picture. Then `tools/thumbnails/embed.py`.
5. `tools/demo3d/embed.py`, `testkit/tests/build_client_app.py`, `tools/demo3d/review_doc.py`.

## Names and history
- No record, name or variation is rewritten. A 3D demonstration is a lookup when a row is drawn.
- Names the owner confirmed as the same exercise lead to the same motion, for example Bench to Bench Press, Pause Bench to nothing, because there is no paused motion. Confirmed is the owner's own merge list (`own` and `ok` in the `XC` table), except Chest Press, Curl, Chest Fly and Bulgarian Split Squat, where nobody objected but nobody said yes (D-040); the owner confirmed these four on 2026-12-31. Every other name of the table (for example Back Squat, Barbell Row, Shoulder Press) shows no 3D until the owner confirms it: `tools/demo3d/aliases.json` (D-051).
- Names that were logged but have no library entry (28, for example Kettlebell Swings) are matched by their exact name; id `name:<key>`.

## Size
media/demo3d is 64 MB for 207 movements (12 MB for 23). The apps do not get bigger: nothing is loaded before a tap, then 0.2 to 3.5 MB for that one movement. The 82 new thumbnails are 1 MB together and load like the others, only when they come into view.

## Limits
- Pictures made from motions show the 3D figure, not the person of the approved pictures. Same backdrop, greys and red.
- Two variations that showed the picture of their exercise have their own now: Deadlift / deficit and Reverse Fly / machine.
- Matching was done by Claude from pictures and instructions. A coach has to check every movement before it is approved.
