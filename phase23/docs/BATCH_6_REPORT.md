# Phase 23 — batch 6, custom exercise and accessory expansion, Library 1.2.8

**Status: 24 new exact exercise IDs rendered; 22 producer-QC candidates, 2 review-only prototypes.** Continuation of draft PR #12 into release/1.2.8 baseline 1c3e0f284851ed98028399b94b8e8042de8f4f4c. No D-007 approval, activation, application, catalog, identity, history, synchronization or client data changes.

| Metric | Batch 5 cumulative | Batch 6 cumulative |
|---|---:|---:|
| Unique rendered IDs | 97 | 121 |
| Producer QC-pass candidates | 95 | 117 |
| Review-required latest clips | 2 | 4 |
| Pending/no render | 827 | 803 |
| QC-pass coverage | 10.28% | 12.66% |

24 new continuous MP4/JPEG pairs, 14 custom Trainer Log (tl:) definitions and 10 base FEDB definitions; no previous version revisions. 150 pairs total, 121 latest and 29 superseded. Prioritize custom definitions and common accessory exercises as coaching-utility judgment, not frequency telemetry. Custom and base catalog instructions checked against pinned snapshot. No automatic sharing of similar movements.

## Twenty-two new QC-pass candidates

- **Heel-Elevated Squat:** Barbell variant of custom definition; distinct colored heel wedge remains under fixed feet throughout, knee travel forward.
- **Single-Leg Hip Thrust:** Upper back contact on bench, one heel planted and opposite leg lifted; distinguish from bilateral and floor bridge.
- **Dumbbell Hip Thrust:** One transverse dumbbell across fixed hip contact and two feet on ground; bench supports upper back.
- **Neutral Grip Pull Up:** Parallel handles distinct from transverse pull-up bar, close neutral grip and controlled vertical ascent/return; grip schematic.
- **Single Arm Tricep Pushdown:** One cable handle, upper arm stationary and opposite arm unloaded; distinct from bilateral rope.
- **Ring Row:** Fixed suspension anchor, two independent suspended rings and straight body with heels on floor; handles pull toward chest.
- **Captain's Chair Leg Raise:** Forearm pads and fixed backrest; bent knees rise with small pelvic lift, hanging feet clear floor.
- **Single-Leg Leg Press:** One centered platform foot, far foot resting off platform; matching sled/foot travel, restrained seated pelvis. Generic sled.
- **Barbell Split Squat (Stationary):** Stationary staggered stance, rear knee descends, bar remains on back; not walking/jumping lunge.
- **Pendlay Row:** Near-horizontal torso and bar returns to floor; distinct from continuous bent-over row.
- **Assisted Dip:** Moving pad supports bent knees and follows descent/ascent; fixed parallel handles and tower indicate assistance.
- **Cable Lat Pullover:** High cable and straight-arm sweep toward thighs with mild fixed hinge; exact separate custom ID.
- **Dumbbell Alternate Bicep Curl:** Two dumbbells move one after the other; each handle rotates to imply supination. Grip detail schematic.
- **Incline Dumbbell Curl:** Supported incline back pad and upper arms hang while both elbows flex.
- **One Arm Dumbbell Preacher Curl:** One dumbbell only, supported upper arm and fixed angled pad, non-working hand unloaded.
- **Standing Biceps Cable Curl:** Single low pulley and bilateral straight bar, still upper arms.
- **Triceps Pushdown - V-Bar Attachment:** Distinct rigid V attachment and elbow-only extension with high pulley.
- **Cable Rope Overhead Triceps Extension:** Low pulley behind torso, separate rope ends, overhead upper arms fixed while elbows flex and extend.
- **Standing Calf Raises:** Shoulder restraint travels with body, stance forefeet on fixed raised block; machine-specific variant.
- **Butterfly:** Seated back support and paired machine arms converge with handles held; generic equipment. Not cable crossover or dumbbell fly.
- **Dumbbell Incline Row:** Chest supported on incline pad, independent neutral-grip dumbbells row to sides.
- **Dumbbell Lunges:** Rear foot remains fixed during leading foot step and return, separate lowering/raising phase, two dumbbells.

The heel-elevated squat uses the catalog barbell option and a visible wedge. Neutral-grip pull-up uses parallel handles rather than the wide transverse bar. Ring row is distinct from fixed-bar inverted row. The one-arm cable pushdown does not use the bilateral rope clip. Incline, alternate and single-arm preacher curls each have their own motion and support. A new single-leg press trajectory was corrected during joint-reach checks so it does not extend beyond modeled leg reach. Forward dumbbell lunge now keeps the rear foot fixed while the leading foot lifts and steps.

## Two new holds, four cumulative (not manifest candidates)
- **Negative Pull Up:** Dedicated 3+ second eccentric and separate box-assisted reset introduced; step clearance and setup during the reset need full-motion coach confirmation.
- **Toes to Bar:** Strict pike trajectory with bar and hand support visible; peak toe-to-bar contact, body lean and leg overlap are still too ambiguous in the camera for client demonstration.

Power Clean and Power Snatch remain held from batch 5; no false approval by similar movement. These four latest assets must retain correct still/text fallback; no aliases or automatic display. The negative pull-up uses separate step-assisted reset rather than reversing footage. Toes-to-bar is a strict pike representation, not a kipping variant.

## Verification

- 24 new actual continuous silent H.264 baseline MP4s and JPEG posters, 480 × 400, 24 fps, 4–6 s, yuv420p, fast-start. 2,400 decoded frames; all technical checks passed (format, duration, decoded frame count, loop/motion, caps and hashes).
- Per-frame 3D joint reach check on 2,832 numerical joint solutions across applicable scenes, maximum modeled reach excess 0.3588 px (<1.5 px threshold); nonapplicable analytic curves explicitly noted. This is not anatomical validation.
- All earlier file hashes rechecked including superseded assets. Current latest records contain 11,904 decoded frames. Manifest 117 unique IDs, all 924 tracker rows; no held ID in candidate manifest.
- Saved decoded five-pose contact sheets, rig checks, batch records, source renderer and gallery. Schematic grip, machine details, pose transitions and perspective still require independent coaching evaluation.
- Real iOS/Android/browser playback and application regression still unverified in this production environment; Claude owns technical integration. Do not enable automatically.

## Next

Resolve held Olympic lifts with weightlifting coach input and refine negative pull-up step clearance and toes-to-bar camera/contact. Continue exact ID expansion across machines, resistance bands, mobility, unilateral and basic barbell lifts; 803 definitions remain unanimated. D-007 owner signoff, independent coach review and target-device QA remain required.

