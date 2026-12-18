# Batch 7 — actual-use prioritized production (Phase 23B–C)

## Results
- 28 new exact catalog IDs; 26 producer QC-pass candidates, 2 review-only.
- Cumulative 149 rendered / 924 definitions, 143 candidates (15.48% of catalog), 6 held and 775 pending. 178 versioned video/poster pairs including 29 superseded.
- Original procedural illustrated motion only; no third-party frames. 480×400, 24 fps, H.264 Baseline MP4 + JPEG poster; 4–6 seconds.
- All 28 clips decoded (2,784 frames); sizes, stream format, fast-start, pixel motion, seam similarity and exact IDs passed. Rechecked previous asset hashes; analytical joint reach checks cover all solver calls in both current and imported helper modules.
- Plank is a non-loop setup/hold/exit illustration with a true held-pose poster; it is not a prescribed-duration timer. The isolated gallery now respects manifest loop=false.

## Priority method
Prioritized aggregate frequency from an owner-authorized local workout export, emphasizing recent use (score = lifetime count + 3 × last-90-day count). Joined logged exercise labels to the existing release media coverage CSV only for preliminary prioritization. This is not an app data migration or validated exact alias map. Raw export, personal records, client identifiers, logged labels and individual usage counts are not included here or in the repository. Some source labels are ambiguous or map variants to a different definition; do not claim those variants are covered simply because the canonical ID has video. Do not attach production media by fuzzy name.

## Batch dispositions
| Definition | Status | Movement QC note |
|---|---|---|
| Leverage Iso Row | qc_passed | Chest support and both lever handles follow fixed-radius pivot travel. Generic iso-row machine. |
| Standing Dumbbell Triceps Extension | qc_passed | Standing, one overhead dumbbell held bilaterally; upper arms remain raised during elbow flexion. |
| Dumbbell Shoulder Press | qc_passed | Seated bilateral dumbbell shoulder press, distinct from strict standing or kneeling. Grip detail schematic. |
| Flat Bench Lying Leg Raise | qc_passed | Pelvis at bench edge, legs rise straight and remain unsupported; no floor crunch substitution. |
| Plank | qc_passed | A nonlooping setup/exit demonstration; the poster is the held forearm-plank position. Not a timer; user follows prescribed hold duration. |
| SkiErg | qc_passed | Overhead erg cords stay connected to paired handles while hips hinge; simplified housing. |
| Sit-Up | qc_passed | Anchored feet and full torso ascent; distinct from short-range crunch. |
| Cable Chest Press | qc_passed | Seated horizontal press, two independent rear cable anchors and handles. |
| Front Barbell Squat | qc_passed | Crossed-arm front rack; no clean-grip or SSB variant implied. |
| Leverage Incline Chest Press | qc_passed | Inclined back pad and upward-forward handle travel. Simplified lever linkage. |
| Box Squat | qc_passed | Fixed box behind hips, controlled contact and ascent; not free squat. |
| Standing Dumbbell Press | qc_passed | Standing bilateral strict shoulder press, no knee drive. |
| Machine Shoulder (Military) Press | qc_passed | Paired machine handles track upward; generic machine lever linkage. |
| Cable Rear Delt Fly | qc_passed | High opposing cables cross at start, abducted arms open outward. Not low pulley or bent-over fly. |
| Machine Bench Press | qc_passed | Seated horizontal chest press with back support and machine handles. Generic lever linkage. |
| Knee/Hip Raise On Parallel Bars | qc_passed | Forearms supported on pads; raise legs with pelvic curl, distinct from bent-knee-only versions. |
| Reverse Hyperextension | qc_passed | Prone hips at bench edge, visible moving ankle load support and pendulum motion. Generic reverse-hyper apparatus. |
| Arnold Dumbbell Press | qc_passed | Seated dumbbells start in front and rotate outward, press overhead. Not standing Arnold press. |
| Sumo Deadlift | qc_passed | Wide feet, hands inside knees and bar starts near floor; distinct stance from conventional. |
| Alternating Renegade Row | qc_passed | Alternating kettlebell row from supported wide-foot plank, not dumbbells. |
| Ab Roller | qc_passed | Knees stay fixed, wheel and arms roll out and back. |
| Pallof Press With Rotation | review_required | Cable path and hand press/rotation are illustrated, but torso rotation is insufficiently visible; needs a clearer rotational rig before client use. |
| Cable Crunch | review_required | Cable/rope and kneeling supports are clear, but the rigid torso path reads as a hip hinge rather than spinal flexion; needs a segmented trunk rig. |
| BOSU Ball Crunch | qc_passed | Visible dome and flat base; feet planted, limited curl. |
| Plie Dumbbell Squat | qc_passed | Wide feet and one low dumbbell gripped with both hands; squat, not deadlift. |
| Barbell Lunge | qc_passed | Forward step and return, bar on back; not reverse/walking lunge. |
| Battling Ropes | qc_passed | Alternating arm movement and propagated rope waves with fixed forward anchor. |
| Chin-Up | qc_passed | Close underhand grip intended; single fixed bar and vertical ascent. Grip detail schematic. |


## Review and next work
Held: Cable Crunch (trunk flexion not convincing) and Pallof Press With Rotation (rotation clarity), plus earlier Power Clean, Power Snatch, Negative Pull-Up and Toes-to-Bar. Refine with articulated trunk, better receiving/turnover mechanics and better camera clarity. Keep earlier fallback for unmapped labels and custom equipment, particularly any unknown wagon/RDL setup. Next priority: reconcile frequent ambiguous labels with exact definitions and preserve distinct seated/standing, front-rack grip, cable angle, kettlebell/dumbbell, lunge direction and equipment variants. No automatic aliases or changes to data. Coach review, D-007 approval, final catalog matching and genuine mobile tests remain outside the producer QC gate.

Evidence: [decoded contact sheets 1](batch7-contact-1.jpg), [2](batch7-contact-2.jpg), [3](batch7-contact-3.jpg); [individual measurements](qc-results-batch7.json); [joint reach checks](batch7-rig-checks.json). 
