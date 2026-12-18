# Phase 23 — batch 4 production and quality review, Library 1.2.8

**Status: incremental production; 84 producer-QC candidates, not D-007 approved or activated.** Continuation of draft PR #12 on release/1.2.8 baseline 1c3e0f284851ed98028399b94b8e8042de8f4f4c. No application, catalog, data, identity, synchronization, or main changes. Prioritize common coaching use; real programming-frequency telemetry unavailable.

| Metric | Batch 3 cumulative | Batch 4 cumulative |
|---|---:|---:|
| Unique rendered IDs | 81 | 97 |
| Producer QC-pass candidates | 64 | 84 |
| Review-required latest clips | 17 | 13 |
| Pending/no render | 843 | 827 |
| QC-pass coverage | 6.93% | 9.09% |

24 new continuous motion renders: 16 new exact IDs and eight versioned revisions. Five previously held IDs now pass producer visual QC; 15 new IDs pass; three revisions remain held and one new ID is held. 113 versioned video/poster pairs on disk, 97 latest pairs and 16 superseded versions. No alias mapping.

## Five revised QC-pass candidates

- **Preacher Curl v2:** Pad and elbow contact clarified; EZ bar is explicitly prescribed in pinned catalog instruction despite broad barbell equipment label. No identity or metadata edit.
- **Seated Leg Curl v2:** Lap restraint above knees, pivot and rear lower-leg roller shown; flexion and return, generic schematic machine.
- **Hack Squat v2:** Moving back pad/shoulder blocks and stationary inclined foot platform clarified; knee and hip flex with sled. Generic machine, coach review foot contact.
- **Dumbbell Step Ups v2:** Leading foot placed before rise; distinct trailing foot ascent and step-down, then leading foot returns. Lower box keeps head in frame; verify platform clearance in motion.
- **Single Leg Glute Bridge v2:** Planted heel fixed, free knee raised without mat contact, arms resting on floor; revised clear camera separates legs.

Preacher curl correction: release catalog's inline FEDB instructions explicitly prescribe an EZ bar and an angled preacher pad, even though the equipment category is broadly classified as barbell. Retain this equipment classification and exact ID; coach should confirm intended behavior and not alter definition identity. For step-ups, shortened box, explicit ascent and separate leading/trailing foot paths avoid the previous simultaneous slide/clip. Hack squat and leg curl machine geometry is generic, not a representation of a particular manufacturer's machine.

## Fifteen new QC-pass candidates
- **Barbell Curl:** Shoulder-width straight bar; elbows fixed and bilateral curl. Grip orientation schematic.
- **Barbell Shoulder Press:** Seated bench with backrest as catalog instructions specify; bar travels in front of face to overhead.
- **Bent Over Two-Dumbbell Row:** Two independent dumbbells, stationary hip hinge and elbows retract toward ribs; separate from neutral-grip or single-arm rows.
- **Tricep Dumbbell Kickback:** Bilateral dumbbell kickback specified by catalog instruction; upper arms held near torso, elbows extend.
- **Seated Side Lateral Raise:** Seated variant with bench and fixed torso, two dumbbells follow lateral arc.
- **Lateral Raise - With Bands:** Band under feet and both handles rise laterally, distinct from dumbbell exercise.
- **Single-Leg Leg Extension:** Stationary opposite leg; near shin drives lever against roller, pivot at knee. Generic schematic machine.
- **Thigh Abductor:** Outer thigh pads move away together; seated upper body stationary. Generic machine and pad positions schematic.
- **Thigh Adductor:** Inner thigh pads move together, opposite direction from abductor; seated upper body stationary.
- **Inverted Row:** Fixed rack bar, straight body and heels at floor; chest rises toward bar with elbows flexing. Exact grip schematic.
- **Glute Kickback:** Quadruped knee flexion retained as the thigh rises toward torso alignment; opposite knee/arms support.
- **90/90 Hamstring:** Raised thigh remains fixed while knee extends toward ceiling, opposite leg grounded; dynamic mobility not timed hold.
- **Jerk Dip Squat:** Shallow vertical dip, bar remains at front shoulder shelf; no overhead jerk or receiving phase.
- **Reverse Nordic Curl:** Knees grounded and straight hip-to-shoulder line leans backward; range limited for teaching clarity.
- **Standing Cable Row:** Stationary stance, cable attached to close handle, elbow retracts; standing version distinct from seated.

## Four batch-local holds (not manifest candidates)
- **Front Box Jump:** Individual step-off sequence added, but flight/landing phase and arm timing remain schematic; hold for sport technique review.
- **Clamshells:** Revised side oblique view still does not clearly separate stacked hips and rotating upper thigh; hold for camera/rig revision.
- **Cossack Squat:** Knee tracks too far inward in projection on the loaded side; extended-leg and toe alignment still need refinement.
- **Banded Terminal Knee Extension:** Single working leg indicated, but band wrap and near/far knee relationship need clearer camera to confirm safe setup.

Nine other previously held latest clips remain held, including Olympic turnover or pull timing, landmine grip, knee tuck jump, and halos. No automatic enable or substitute. 13 total latest holds remain excluded.

## Technical verification

- 24 real continuous silent H.264 MP4s and JPEG posters; 480 × 400, 24 fps, 3–6 seconds, fast-start. Full local decode (2,400 new frames), duration, frame count, format, size budget, motion and seam checks passed.
- All original previously versioned files rechecked against recorded SHA-256 hashes, including superseded assets. Manifest has 84 exact IDs and tracker 924 IDs. Current latest records contain 9,384 cumulative decoded frames.
- Five-pose decoded contact sheets 1–3, per-asset batch QC, historical records, and source renderer saved. A schematic rig can hide depth or imperfect grip/foot trajectories; pose inspection and pixel seam metrics do not independently validate every in-between frame or biomechanics.
- Max candidate clip size recorded in manifest. No physical-device playback/mobile browser results in this patch, and no app integration attempted.

## Next

Refine remaining holds (particularly Olympic lifts and band/box setup); expand common barbell and machine movements, mobility, cable variations and unilateral exercises. Continue using explicit movement-specific mapping and correct still/text fallback. Owner D-007 approval, independent coach review, Claude regression and live-device playback tests still required.

