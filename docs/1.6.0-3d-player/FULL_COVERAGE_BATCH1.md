# 1.6.0 full-coverage expansion — batch 1

Owner requested complete replacement of legacy demonstrations, followed by importing verified matches and starting new animations. This is **pre-release work; not release authorization**.

| Metric | Previous | Batch 1 |
|---|---:|---:|
| Distinct correct-form candidates | 207 | 271 |
| Exercise/variation candidate rows | 244 | 317 |
| Approved rows | 244 | 244 |
| Verified mappings not imported | 65 | 0 |
| Known questionable mappings | 66 | 66 |
| Known unmatched mappings | 56 | 48 |

64 distinct pinned TalktoFit clips cover the 65 previously verified rows, imported with the normal pipeline. 64 new 512 px thumbnails were rendered with the existing player. All 317 candidate rows now resolve to a thumbnail. No existing approval is changed; 73 new rows are candidates only, including 8 shared-motion timing profiles. All old approved files are byte-for-byte retained. Incorrect-form clips from new imports are not approved.

## Original timing variants (pending review)
- Paused barbell and dumbbell bench presses: two-second pause at the bottom.
- Tempo barbell bench and squat: three-second lowering phase and one-second lifting phase, without intentional pauses.
- Paused deadlift: two-second pause on ascent around mid-shin/below the knee; confirm owner preference.
- Tempo deadlift: one-second ascent and three-second controlled descent, without intentional pauses.
- Hip abduction/adduction machine: start position, contraction, held for five seconds, back (owner, 2026-12-31).

These runtime-only timing profiles reuse the approved base motion binaries, without creating any duplicate clip. At normal playback speed, tempo cycles are approximately four seconds (three-second eccentric, one-second concentric). They preserve the same joint matrices, equipment paths, camera, and muscle data. Correct-form-only, independent approval required. New geometry/equipment needed for 48 remaining known unmatched entries; many other catalog entries also need reconciliation.

## Broader catalog audit
`python tools/demo3d/coverage.py` enumerates a clean trainer and client app using the union of program-import library names (or its catalog equivalent for client), library additions and canonical owner entries. See `FULL_COVERAGE.json` for the complete exact-name and variation inventory; it includes aliases as separate rows and does not count private user-created exercises or private history. Both apps: 760 rows, 299 have a review candidate, 220 already approved, 461 no candidate. These are not unique motions and are not the denominator of `import_bulk.py --report`. The unapproved and uncovered rows must be resolved, and full coverage cannot be claimed from the 317 candidate rows alone.

## Owner decisions needed for mapping ambiguities
Start with: Elevated Lunge (front or rear foot raised?); Static Lunge and Stationary Lunge (hold versus reps?); Curtsy Lunge (bodyweight, dumbbell(s), kettlebell?); Overhead Tricep Extension (equipment?); Squat To Press (equipment?); Renegade Row (DB vs KB?); Deltoid Raise (lateral vs front?); Alternating Lunge (forward/reverse and load?); Monster Walk (band position and travel direction?); Clean (full clean from floor into squat catch?); Long Jump (standing broad jump or run-up?). Clear mismatches such as wrong equipment or motion direction require new/corrected animation rather than an owner decision to substitute an incorrect exercise. Other questionable matches remain listed with exact reasons in review-queue.json.

## Checks and release state
- Bulk mapping regression: 56/56, including both apps, every candidate resolves to its exact ID/variation and thumbnail, and only approvals appear in the normal app.
- New timing variants: 36/36, including all eight loaded in both apps, exact correct form geometry and no inherited approval.
- Full coverage and in-place 3D replacement remain blocking for release. Legacy demo media has not yet been removed. No live deployment, SQL, or workout data changes.

## Owner review received December 31
All 72 review stamps match the exact reviewed page. 55 approved motions (56 new exercise/variation mappings), 15 corrections, two requested retirements. 300 candidate mappings now approved, with the 31 previously approved mistakes unchanged. See `tools/demo3d/review/owner-batch1.json` for the owner’s original decisions and notes. Correct/refine the flagged movements, retire the two rejected entries from new selection (preserve historical references), reconcile TRX mapping, and re-review changed geometry. No new incorrect-form approvals. The full coverage report above is the pre-review snapshot; regenerate after integration.
