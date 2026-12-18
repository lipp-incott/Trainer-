# Batch 9 — remaining identifiable usage, Olympic receiving refinements, and label review

## Production
- 23 new exact IDs and 5 revised assets (Power Clean, Power Snatch, Negative Pull-Up, Toes-to-Bar, Cross-Body Crunch), all prior versions retained. 26 batch producer QC-pass candidates, 2 held.
- Cumulative 195 rendered / 924 exact definitions, 193 candidates (20.89% catalog), 2 held and 729 pending. 231 versioned video/poster pairs, 36 superseded.
- Prior held lifts: Power Clean v3 shows shallow front-rack receiving and recovery with synchronized side inset; Power Snatch v3 shows wide-grip pull-under and overhead receiving. Clean and Clean and Press are separate sequences, not mapped to Power Clean. Full clean descends deeper; strict press follows a stand. The side inset intentionally omits plates while the main view depicts equipment. Independent weightlifting coach review is still required before selection for client use; schematic motion is not validated biomechanics.
- Negative Pull-Up v2 removes the previously ambiguous step-assisted reset: starts from supported top position, descends under control and stops. Toes-to-Bar v2 shows angled bar and explicit ankle/toe contact path. Cross-Body Crunch v2 moves opposite knee and shoulder as specified in catalog.
- Generic Shrug demonstrates both supported catalog options in synchronized panels. Specific barbell and dumbbell versions remain distinct.
- 28 clips passed measurable technical file requirements (3,144 decoded frames), including size, codec, poster, duration, frame changes, loop-appropriate seam and numerical solver reach checks. Previous version hashes retained. No actual device benchmark.
- Nonloop holds and explosive sequences are not forced to replay. Honor loop=false for all records; poster for static hold examples is actual hold position.

## QC by clip
| Definition | Status | Version | Review notes |
|---|---|---:|---|
| Shrug | qc_passed | 1 | Generic custom definition permits barbell or dumbbell. Synchronized two panels show both methods, not a single substituted asset. |
| Barbell Shrug | qc_passed | 1 | Pronated barbell in front; straight arms and shoulder elevation. |
| Weighted Sissy Squat | review_required | 1 | Weighted support-assisted sissy squat depicted with heels rising and plate at chest; catalog cue on toe elevation conflicts with standard variant. Confirm intended foot/support setup before enabling. |
| Standing Toe Touches | qc_passed | 1 | Nonloop standing hinge/relaxed arm hang, then return; held pose poster; duration is not prescription. |
| Shoulder Stretch | qc_passed | 1 | Nonloop cross-body shoulder stretch and release; held pose poster, not a timer. |
| Overhead Lunge | qc_passed | 1 | Barbell overhead, forward step, lower, return; plate/walking option not implied. |
| Russian Twist | qc_passed | 1 | Anchored bent legs and rotated ribcage/shoulder line; alternating sides and clasped hands. |
| Sled Push | qc_passed | 1 | Loaded sled translates with the athlete, hands remain on handles, alternating gait; nonloop. |
| Overhead Squat | qc_passed | 1 | Wide grip stays overhead as knees and hips flex/extend. |
| Copenhagen Plank | qc_passed | 1 | Top leg supported on bench, lower forearm support; bottom leg moves toward top leg. Hold/setup/exit, nonloop. |
| BOSU Ball Push-Up | qc_passed | 1 | Dome-up BOSU visible and fixed; controlled inclined push-up. Flat-side-up variant not depicted. |
| External Rotation | qc_passed | 1 | Side-lying upper arm remains stationary along trunk; dumbbell rotates with forearm. |
| Dips - Chest Version | qc_passed | 1 | Paired fixed bars, torso leans forward as arms flex; distinct from upright triceps dips. |
| Low Cable Crossover | qc_passed | 1 | Opposite low cable anchors; hands sweep upward to chest midline. |
| Snatch Deadlift | qc_passed | 1 | Wide grip and long arms, floor to standing without turnover; distinct from snatch pull. |
| Clean | qc_passed | 1 | Full-depth front squat catch, turnover and stand. Synchronized side inset omits plates only to expose the elbow path. Nonloop. |
| Clean and Press | qc_passed | 1 | Clean to front rack, stand, distinct strict press and controlled lowering to rack; nonloop. Side inset exposes elbows. |
| Power Clean | qc_passed | 3 | Revised shallow catch, high elbows/rack and recovery, side inset shows elbow path with plates omitted. Nonloop; no artificial lowering/reset. |
| Power Snatch | qc_passed | 3 | Revised first/second pull, wide grip, pull-under, partial squat overhead lockout and stand. Nonloop. |
| Negative Pull Up | qc_passed | 2 | Revised top-position support, step off then controlled eccentric to dead hang; nonloop eliminates unclear assisted reset. |
| Toes to Bar | qc_passed | 2 | Revised oblique fixed bar, explicit planted grip and ankle/toe position toward bar at peak; pike without swing. |
| Cross-Body Crunch | qc_passed | 2 | Revised moving opposite knee and shoulder rotation, alternating sides; matches catalog instructions rather than planted-knee-only version. |
| Split Jump | qc_passed | 1 | Starting split stance, bring feet together while airborne and return to same split to land. Not alternating lunge jump. |
| Dumbbell Snatch | review_required | 1 | One-arm floor-to-overhead trajectory is rendered; turnover and explosive transfer require independent weightlifting technique confirmation before client demonstration. |
| Wall Ball | qc_passed | 1 | Squat, extend, explicit airborne ball/wall contact and receive; illustrative flight path. |
| One-Legged Cable Kickback | qc_passed | 1 | One cuffed ankle, cable tracks it to low pulley, other foot fixed and hands brace tower. |
| Close-Grip Front Lat Pulldown | qc_passed | 1 | Close pronated grip on long straight bar, supported seated pull; grip schematic. |
| Dumbbell One-Arm Triceps Extension | qc_passed | 1 | One overhead dumbbell, upper arm fixed, elbow flexes behind head and extends. Standing option. |


## Label review and limits
[Alias review queue](ALIAS_REVIEW_QUEUE.md) / [structured suggestions](alias-review-candidates.json) covers common exercise-language ambiguities for Claude to safely examine. These are not implemented mappings, not prescriptions, and are not copied workout records; no individual usage counts or client details are present. No history, sync or exercise identity modifications. Owner-authorized aggregate usage and recency inform selection only; ambiguous labels must not be attached to media with a different movement, equipment or variant.

Two held assets: Weighted Sissy Squat (description-to-foot setup conflict) and Dumbbell Snatch (explosive turnover confirmation). Wagon Romanian Deadlift remains unrendered until owner supplies actual apparatus. Do not force a generic RDL, unsupported wall sit, generic TRX or machine label to an unrelated demonstration. D-007, independent coach review, final ID/name/equipment validation and mobile-device tests are pending. All candidate assets are producer QC judgments, not release approval.

Evidence: [decoded contact sheets 1](batch9-contact-1.jpg), [2](batch9-contact-2.jpg), [3](batch9-contact-3.jpg); [per-clip measurements](qc-results-batch9.json), [reach checks](batch9-rig-checks.json).
