# Phase 23 — batch 5, held-asset refinement patch, Library 1.2.8

**Status: all 13 previous held IDs received revised continuous motion; 11 pass producer QC, two remain held.** No final D-007 approval or activation. Continuation of draft PR #12; release/1.2.8 baseline 1c3e0f284851ed98028399b94b8e8042de8f4f4c. No main, app, exercise ID, workout history, synchronization, or client data changes.

| Metric | Batch 4 cumulative | Batch 5 cumulative |
|---|---:|---:|
| Unique rendered definitions | 97 | 97 |
| Producer QC-pass candidates | 84 | 95 |
| Review-required latest clips | 13 | 2 |
| Pending/no render | 827 | 827 |
| QC-pass coverage | 9.09% | 10.28% |

This is a dedicated refinement patch, not a catalog expansion. 13 new versioned MP4/JPEG pairs, all exact existing previously held IDs. Total 126 pairs: 97 active latest pairs, 29 superseded prior versions. Original files never overwritten. Prior hash verification passed.

## Eleven revisions progressed to producer QC-pass

- **Kettlebell Halo v2:** Two hands remain on horns; bell starts inverted, travels past ears and behind head. Synchronized overhead inset exposes the naturally occluded rear path. Grip details remain schematic.
- **Kettlebell Halo with Overhead Extension v2:** Behind-head pause, separate overhead extension and lowering, then completion; same two grips and overhead inset. Check upper arm and wrist alignment in review.
- **Front Box Jump v3:** Explicit take-off, arcing flight with foot clearance above front edge, bent-knee landing, stand and separate step-down. Slowed teaching sequence; coach must check landing mechanics.
- **Knee Tuck Jump v2:** Fixed thigh/shin link lengths, countermovement, flight tuck and extension before landing with both feet. Slowed illustration, not measured ballistic timing.
- **Clamshells v3:** Side-lying vertical hip stack, fixed touching feet and 3D upper-thigh rotation; elevated oblique camera exposes separation without rotating pelvis.
- **Cossack Squat v3:** 3D knee bend plane advances loaded knee toward toe direction; extended leg remains nearly straight with toes raised; front oblique view.
- **Landmine Press v2:** Fixed anchor and constant-radius sleeve arc; plate sits behind distinct grip, elbow below wrist at setup, hand stays attached. Generic landmine apparatus.
- **Push Press v2:** Vertical dip, leg drive before overhead finish; heels rise around forefeet and no second receiving dip. Front rack/overhead hand contact schematic; coach review still required.
- **Clean Pull v2:** Narrower clean grip, near-constant first-pull back angle, close bar and straight arm reach, hip/knee/ankle extension and shrug; no turnover.
- **Snatch Pull v2:** Wider grip, straight arm reach and close bar, extension and shrug distinct from clean grip; no turnover.
- **Banded Terminal Knee Extension v2:** Staggered stance and single knee band loop on near leg; fixed working foot and fixed anterior anchor, visible posterior loop. Coach to verify band setup.

The halos use close upper-body framing and a synchronized overhead camera inset, with a minimal viewpoint label, to show the rear path without depicting a bell through the head. This is a narrowly scoped visual-standard exception for otherwise hidden motion. The new rig solves 3D elbow/knee joints, holds the projected bar grip on the shaft, and separates Olympic pull, push press and receiving phases. Box jump uses separate take-off, flight, landing and one-foot-at-a-time reset. Knee tuck uses explicit constant-length thigh and shin angular paths. No third-party media used.

## Remaining two held revisions (not manifest candidates)

- **Power Clean v2:** Floor/extension/receiving phases and rig reach corrected; front-rack wrist turnover and controlled lowering remain schematic, and must be manually verified by a weightlifting coach before client display.
- **Power Snatch v2:** Wide-grip turnover, catch and stand now explicit; wrist rotation, receiving foot placement and lowering need manual weightlifting coach verification. Excluded rather than claiming full technique accuracy.

Both Olympic lifts are materially improved (distinct first pull, extension, turnover, partial receiving, stand and controlled return), but the schematic hand/forearm representation cannot establish accurate wrist turnover, bar catch or lower-to-floor mechanics independently. Do not enable, alias another lift or declare complete. Keep still/text fallback. A weightlifting coach should inspect the saved full clips and identify specific changes before promotion. This is separate from universal owner and coach approval requirements for the other 95 candidates.

## Verification

- 13 new continuous videos + JPEG posters, silent H.264 constrained baseline, yuv420p, 480 × 400, 24 fps, 4–6 seconds, fast-start. 1,488 new decoded frames; all format, size, motion and loop-seam assertions passed.
- New automated reach check monitored 3,648 3D joint solutions across every generated frame of 11 applicable scenes. Maximum endpoint reach beyond modeled limb chain: 0.3818 px (box jump). All under 1.5 px threshold. Tuck jump/landmine are analytic/sagittal curves without this check, explicitly recorded. This is a numerical rig-geometry check, not anatomical or biomechanical validation.
- All earlier assets and superseded versions rechecked against recorded SHA-256; 97 latest clips retain cumulative evidence of 9,504 decoded frames. Manifest exact 95 candidate IDs and tracker 924 definitions verified.
- Five-pose sheets from decoded clips and per-asset evidence attached. For full coach review use internal playback gallery, not contact sheets alone.
- No browser/physical-device playback or application regression verified here. Claude owns technical integration; D-007 owner approval outstanding. No release claim.

## Next

Resolve the two Olympic-lift holds with weightlifting coach review; continue producing exact definitions for the 827 pending IDs, prioritizing frequent movements and avoiding forced coverage. No unreviewed asset should be enabled in 1.2.8.

