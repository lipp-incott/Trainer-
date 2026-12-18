# Phase 23 — batch 2 production and QA, Library 1.2.8

Status: **second production batch, review-ready subset; NOT full phase completion and NOT D-007 owner approval.** Base release/1.2.8 at 1c3e0f284851ed98028399b94b8e8042de8f4f4c, after merged PR #10. Live main unchanged. Re-extracted LX/EXCAT from release trainer index blob 1758815da3b4d99c8e4a668bce0e15fb6bdf0704; all 924 exact IDs/name/equipment records matched pinned catalog. No modifications to app or library definitions.

## Progress
| Metric | Batch 1 | Cumulative batch 2 |
|---|---:|---:|
| Unique rendered exercise IDs | 26 | 51 |
| Producer QC-pass candidate IDs | 20 | 45 |
| Review-required latest assets | 6 | 6 |
| Pending/no render | 898 | 873 |
| QC-pass coverage | 2.16% | 4.87% |

31 new clips rendered: 25 new definition IDs and six version-2 replacements. Five of six earlier held movements progressed to candidate: clean shrug, glute bridge, bird dog, front squat and two-hand kettlebell swing. Band pull-apart v2 stays held because initial arm/band setup is still foreshortened. New review-only prototypes: band assisted pull-up, kettlebell halo, halo with overhead extension, power clean, power snatch. Do not allowlist them. Kettlebell overhead triceps extension candidate helps cover the three missing legacy pose-pair names; the two halo variants still require work. No false approval by similarity.

Batch 2 uses side, frontal and fixed oblique projection of illustrated joints. Gym equipment, motion arcs and support positions were corrected during previews. All clips are continuous originals (no imported, downloaded or generated third-party images/videos). 3D-like projection is not a physically simulated anatomical rig; exact grip, depth, scapular position, perspective and receiving/turnover can be limited. A coach still needs to visually approve each candidate before client display. Use the per-ID note/cue. No blanket claim that all exercises are biomechanically validated.

## New QC-pass candidates
Five revised: clean shrug, barbell glute bridge, bird dog, front squat (clean grip), two-hand kettlebell swing.
Twenty new: pullups, barbell hip thrust, Bulgarian split squat with dumbbells (exact catalog definition), dumbbell rear lunge, trap bar deadlift, bent-over barbell row, one-arm dumbbell row, incline dumbbell press, seated dumbbell press, hammer curls, rope triceps pushdown, face pull, standing cable chest press, leg press, lying leg curls, seated calf raise, dead bug, band external rotation, kettlebell overhead triceps extension, plyo push-up.

## Technical verification
- 31 new videos + 31 posters rendered, checked by ffprobe, decoded with ffmpeg (2,976 frames). Valid H.264 constrained baseline, silent, 480x400 @ 24 fps, 3–5 seconds; frame count, duration, fast-start, format, size budget, loop seam and actual movement assertions all passed.
- Batch 1 file hashes rechecked unchanged, including six superseded v1 assets. Cumulative 57 videos on disk (51 active latest per-ID), 57 posters. The current manifest has 45 unique exact IDs; tracker has 924 IDs. Cumulative current-asset decode evidence covers 4,872 frames, including batch 1 latest retained records.
- Version 2 filenames are unique; no original v1 overwritten. Cumulative current asset metrics stored in qc-results.json, batch-local records in qc-results-batch2.json, historic evidence in qc-results-batch1.json; contact sheets from actual decoded clips (five poses per asset).
- Browser playback still unverified in this environment. Prior Chromium executable unavailable. Dynamic browser smoke test now reads current asset count, so Claude can run it against all 51 latest review gallery clips; not a device benchmark.
- Initial QC decisions based on inspection of five decoded representative poses and seam/motion metrics. This is not an independent professional evaluation of every in-between pose or exercise prescription.

## Integration and next work
The existing display-only hook contract and fallback in INTEGRATION.md remain binding. Manifest includes latest QC-pass candidates only; gallery includes held assets for internal review and should never be shipped as a client route. No inferred alias media or automatic enable. D-007 and independent coach approval remain pending.
Next: clarify band setup/assisted knee placement, halo, power clean/snatch turnover, then additional non-overlapping key machine, mobility, resistance-band, bodyweight, unilateral and upper/lower body variations. Front/side accuracy matters more than count. 873 definitions remain without original motion; this batch does not close Phase 23.
