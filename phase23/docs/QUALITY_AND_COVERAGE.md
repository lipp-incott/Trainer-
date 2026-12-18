# Phase 23B–C quality and coverage report

Status: **Batch 9 current: 193 producer QC candidates; Phase 23 not fully complete.** Baseline release/1.2.8 @ 434b58aa310c6f90e75f11a9af54cd0fbfb353d9. D-007 remains pending. No app code, logged history, exercise identities, synchronization or production changed.

## Audit
Read ROADMAP, PROJECT_STATUS, DECISIONS, CHANGELOG, HANDOFF, trainer index and release branch. The repo documentation shows 876 base LX rows and 48 EXCAT additions; extracted and verified 924 distinct permanent IDs, no collisions. `exId` uses fedb slugs / tl IDs, not mutable numeric LX indexes. Existing photos load via gv icons and two-pose photo packs using lxImg(), lxHM() and data-ex; crossfade is not continuous exercise motion. EXMEDIA is empty. A requested root media-manifest.json returns 404. A full binary inventory/license audit of legacy packs was not possible in this pass, so no existing pixels, third-party clips or instructions are reproduced in our assets. D1 correction PR #5 and Phase 22 prototype PR #6 were open when inspected; coordinate on final release branch.

Initial batches used common-movement/catalog estimates. Batch 7 uses authorized, local-only aggregate frequency and recency, with exact-variant verification still required; no personal records or raw workout data are committed. All 924 IDs have a tracker row. No visual reuse across definitions; mapping shares only existing verified exact canonical aliases once Claude confirms intent. Do not auto-map across equipment, stance, grip, unilateral/bilateral, load path, range, tempo where visible, or distinct explosive/hold movements.

## Completion
| Status | Count | Release behavior |
|---|---:|---|
| Original MP4s rendered | 26 | 20 QC-pass candidates; 6 held for refinement |
| QC-pass candidates | 20 | Only after D-007 and independent trainer review |
| Review required | 6 | Never integrate; retained to support iteration |
| Pending / no new video | 898 | Legacy correct still/text |
| Total definition IDs | 924 | 100% tracked; 2.16% QC-pass candidate coverage |

Render categories: barbell, dumbbell, kettlebell, cable, machine, bodyweight, plyometric, band, core stability, weightlifting assistance. Full Olympic lifts (snatch, clean, jerk), variants needing front/three-quarter views, most machines, mobility and resistance-band motions remain backlog. Initial static plank/dead-hang previews were not passed off as animations; Batch 7 provides a real non-looping plank setup/hold/exit sequence. The six review-only assets need technique/visual refinements; see individual tracker notes. Schematic camera does not show all three planes. No claim of clinically validated biomechanics or footage of a real athlete.

Priority next: refine six held assets; pullup, split squat/lunge, trap-bar deadlift, hip thrust, incline press, overhead variation, leg press/curl, face pull, rope extensions, chest supported row, mobility; then Olympic lifts using multi-phase rig with distinct receiving, turnover and recovery and independent weightlifting coach review. Never bulk-render approximate similar movements.

## Executed QC
Generated representative initial clips, visually reviewed contact sheets and corrected squat depth, bar paths, elbow positions, calf support and cable direction. Reviewed 26 rendered movements at start, intermediate and end poses from renderer; final decoder created contact sheet at 5 points per clip. Automated verification decoded 2,424 frames, validated duration, H.264 constrained baseline, 480×400, 24 fps, no audio, fast-start, JPEG poster, 150 KB/25 KB caps, start/end similarity, frame change, SHA-256 and one-to-one ID. All 26 passed these measurable gates. Visual concerns remain in six (not allowlisted); status QC-pass is producer judgment, not owner approval. `qc-results.json` records every produced clip's checks, motion/seam metric and note.
No live device playback or actual trainer/client integration exercised. Local browser runner failed because browser executable is absent; test script retained. Check on genuine mobile devices if feasible, otherwise document automated browser-equivalent limitations. Owner approval required under D-007 before activation.

## Batch 2 update
The first-batch numbers above are historical. See [BATCH_2_REPORT.md](BATCH_2_REPORT.md) for current coverage, revised vs new clips and exclusions. Current: 51 unique rendered IDs, 45 QC-pass candidates, 6 held, 873 pending (4.87% candidate coverage). Six superseded v1 files retained, never selected by latest manifest.

## Batch 3 update (current)
See [BATCH_3_REPORT.md](BATCH_3_REPORT.md). Current: 81 unique rendered IDs, 64 QC-pass candidates (6.93% of catalog), 17 held and 843 pending. Eight superseded versions retained. All 32 new continuous clips passed measurable technical checks. 13 were withheld on visual/technique grounds; no client display before D-007.

## Batch 4 update (current)
See [BATCH_4_REPORT.md](BATCH_4_REPORT.md). Current: 97 unique rendered IDs, 84 QC-pass candidates (9.09% of catalog), 13 held and 827 pending. Sixteen superseded versions retained. 24 new continuous clips passed measurable technical checks. Five previously held IDs progressed, fifteen new IDs passed producer QC, and four batch-local clips held. No automatic activation.

## Batch 5 update (current)
See [BATCH_5_REPORT.md](BATCH_5_REPORT.md). Current: 97 unique rendered IDs, 95 QC-pass candidates (10.28% of catalog), 2 held (Power Clean and Power Snatch), 827 pending. All 13 prior holds re-rendered, 11 progressed. 29 superseded versions retained. All 13 new continuous videos passed measurable technical checks; geometric reach check added. No automatic activation.

## Batch 6 update (current)
See [BATCH_6_REPORT.md](BATCH_6_REPORT.md). Current: 121 unique rendered IDs, 117 QC-pass candidates (12.66% of catalog), 4 held, 803 pending. 24 new exact definitions including 14 custom IDs; 22 passed producer QC. 29 superseded files retained. All 24 clips passed technical checks; four cumulative holds excluded. No automatic activation.

## Batch 7 update (current)
See [BATCH_7_REPORT.md](BATCH_7_REPORT.md). Current: 149 rendered exact definitions, 143 QC-pass candidates (15.48% of catalog), 6 held, 775 pending. 28 new continuous clips; 26 passed producer visual QC, two held for articulated trunk/rotation refinement. All files passed technical checks. 29 superseded versions retained. No automatic activation.

## Batch 8 update (current)
See [BATCH_8_REPORT.md](BATCH_8_REPORT.md). Current: 172 rendered exact definitions, 167 QC-pass candidates (18.07% of catalog), 5 held, 752 pending. 23 new IDs and 2 revised clips; 24 batch candidates. All 25 outputs passed technical checks; seam threshold applies only to loop=true. 31 superseded versions retained. No automatic activation.

## Batch 9 update (current)
See [BATCH_9_REPORT.md](BATCH_9_REPORT.md). Current: 195 rendered exact definitions, 193 QC-pass candidates (20.89% of catalog), 2 held, 729 pending. 23 new definitions and 5 revised; 26 batch candidates. All 28 passed technical checks. Complex Olympic movements remain subject to independent trainer validation. 36 superseded versions retained. Review-only alias suggestions are isolated, not applied; no automatic activation.
