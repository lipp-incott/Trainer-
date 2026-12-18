# Phase 23A — Original exercise animation standard (proposed D-007)

Baseline: release/1.2.8 @ 434b58aa310c6f90e75f11a9af54cd0fbfb353d9; trainer index.html blob 1758815da3b4d99c8e4a668bce0e15fb6bdf0704. D-013 requires one workstream PR into release/1.2.8, not main. D-007 remains pending owner approval.

## Visual direction
Original stylized 2D articulated coach illustration, teal shirt, slate trousers, neutral gym floor, diffuse flat lighting, no instructional text burned into media by default. Full relevant limbs, equipment and contact points visible. A close upper-body framing plus synchronized overhead inset and minimal viewpoint label is permitted for a movement with naturally hidden rear path (e.g. halo); use one encoded video, not a second player. Fixed sagittal view for hinge, squat and horizontal pressing; frontal view for shoulder abduction and vertical pulling. Camera remains stationary during each clip. Same palette and proportions; use alternate view where frontal/sagittal geometry is otherwise ambiguous. This is a simplified instructional illustration, not anatomical simulation or photoreal mocap.

## Format decision
H.264 baseline MP4, 480×400, 24 fps, yuv420p, silent, fast-start, 3–5 seconds for a deliberate rep (up to 6 seconds for a multi-phase step or landing reset; avoid speeding up the reset unnaturally). JPEG start-frame poster. Continuous rendered frames, not two-frame transitions. MP4 supports native player, seek, pause, loop and avoids GIF's 256-color limit and decoded-memory burden; animated WebP is smaller for some illustrations but not seekable in an image element. Lottie/SVG can be compact and parametric but needs extra runtime/security review and does not guarantee compatibility with the current static app. 3D/mocap has higher realism potential with much greater rigging, validation and production expense. Prototype render and visual correction before expansion. Target <=150 KB video and <=25 KB poster, no audio, no full-catalog preload.

## Acceptance
One unambiguous movement, exact equipment/setup, consistent joint/limb geometry, grounded contact when relevant, deliberate full range appropriate to variation, no misleading alias sharing; distinct eccentric/concentric and temporal sequence. Ballistic motion must not simply reverse footage. Holds use still/text unless genuine useful motion is shown. Every production entry must pass actual decoding, visual pose inspection, ID/name match and size checks; owner/independent coach review is still required before release. Reject ambiguity rather than inflate coverage.

## Research
Technique reference: NSCA, Progressive Strategies for Teaching Fundamental Resistance Training Movement Patterns (movement families, individualization), https://www.nsca.com/contentassets/3d09f06f0b4c4f6fbd8cc382ed1f3d4a/ptq-10.2.1-progressive-strategies-for-teaching-fundamental-resistance-training-movement-patterns.pdf ; ACE Exercise Library https://www.acefitness.org/resources/everyone/exercise-library/ ; web platform: MDN video https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/video . Reference descriptions only; no third-party image, motion or video copied.

## Identity
Existing exId() defines fedb:<slug> for base LX definitions, tl:<slug> for EXCAT additions. Use IDs with exact names and confirm against final candidate. LX contains 876 base definitions and EXCAT 48 additions. Runtime LX indexes are not persistent asset IDs. Existing XM repoints, custom mappings and aliases can resolve to the wrong physical movement; additionally require exact intended movement, variant and equipment before choosing media. Never write identities, historical workout names or mappings.


## Hold/setup motion (batch 7)
When a hold has a meaningful setup and exit, a real non-looping sequence can demonstrate them. Set loop=false and use a correct held-pose poster. Do not imply the video duration is the prescribed hold time. Static-only holds remain poster/text fallback rather than fake animated reps.

## Locomotion and ballistic clips (batch 8)
Demonstrate forward stepping relative to a fixed floor with stance and swing phases. Use a non-looping clip when endpoint position differs from start or a medicine ball has been released; do not reverse the trajectory to fabricate a loop. Explicit replay is safe, automatic replay is not the default. Apply numerical seam threshold only to loop=true.

## Complex lifts and multi-variant definitions (batch 9)
When plate occlusion hides front-rack turnover, a synchronized labeled supplemental schematic side view may omit plates only in the inset; main view retains actual load. Both views must be generated from the exact same pose and rasterized into one file. Generic definitions explicitly permitting multiple implements can show clearly labeled synchronized examples without implying that specific variants share IDs. Keep nonloop for one-way receiving sequences when a realistic reset cannot be depicted. Any complex lift needs independent coach signoff.
