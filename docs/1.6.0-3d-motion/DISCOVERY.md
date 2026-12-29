# 1.6.0 — interactive 3D exercise demonstrations (draft discovery)

Owner reported obtaining full-use permission from TalktoFit's owner on 2026-12-29. Retain that permission record, upstream MIT notice and gym3d MIT notice; do not ship TalktoFit branding. Use v2 only. Upstream pinned snapshot: [61230a8](https://github.com/cihataykas/talktofit-3d-exercises/tree/61230a8e997d0199d31db7978fc77ba22f13c1dd). Trainer baseline: main caa374ef9b89b645f340c19d7c1a88d87e3194db. PR #47 (1.5.0) is separate; rebase after it ships. Nothing in this document is runtime approval.

## Catalog audit

926 definitions in media/exercise-ids.json (includes legacy definitions, not necessarily live selectable exercises); 682 upstream catalog entries. 89 unique normalized-name matches (lowercase, punctuation → spaces, trim). This is a conservative initial candidate list, **not coverage of the active library**. Equipment, mechanics, variant identity, visibility, and correctness are unverified. No automatic mapping for the remaining 837 definitions, no exercise creation, renaming, merging, or history migration. Reconcile against active definitions and variations after 1.5.0. Map canonical IDs plus variation keys, not search strings; maintain exact equipment identity. Ambiguity = no animation.

## Pilot candidates (15)

- Barbell Curl → `barbell-curl`
- Barbell Deadlift → `barbell-deadlift`
- Barbell Squat → `barbell-squat`
- Bodyweight Squat → `bodyweight-squat`
- Copenhagen Plank → `copenhagen-plank`
- Cossack Squat → `cossack-squat`
- Dumbbell Bench Press → `dumbbell-bench-press`
- EZ-Bar Curl → `ez-bar-curl`
- Inverted Row → `inverted-row`
- Pendlay Row → `pendlay-row`
- Seated Dumbbell Curl → `seated-dumbbell-curl`
- Seated Leg Curl → `seated-leg-curl`
- Smith Machine Bench Press → `smith-machine-bench-press`
- Spider Curl → `spider-curl`
- Trap Bar Deadlift → `trap-bar-deadlift`

Prioritize frequently logged active exercises when available; this pilot list is provisional. Add alias/variation cases like Dumbbell Incline Row and canonical Bench Press only once their equipment, execution and IDs are confirmed.

## Implementation acceptance

- Prototype using a pinned, locally controlled build of upstream web player with Three.js; preserve Trainer Log's UI, thumbnails, recovery model, and both coach/client apps. Use shared runtime where appropriate. No upstream site embeds or production network dependency on upstream main. Host versioned motions and necessary rigs/skins/equipment as static assets; lazy-load on explicit tap only; avoid localStorage and sync payloads entirely. Verify dependency notices, provenance and redistribution rights for the chosen snapshot.
- Existing Phase 23 quality gate stays fail-closed: per-exercise candidate must pass producer QC, independent coach review and owner approval; pin reviewed assets/version, including motion and scene dependencies. Validate equipment, correct execution, muscle regions, no misleading clipping. Do not display mistake demonstrations until separately approved. Show existing thumbnail when unavailable, unapproved, reduced capability, or load fails.
- Scope gesture capture to the canvas; keep page/back swipes, scrolling and workout logging usable. One renderer at a time; cancel stale loads, dispose geometry/materials/textures and listeners, stop on close/navigation/hidden. No app startup download, bounded cache, no automatic prefetch; test degraded/offline conditions, accessibility and real iPhone Safari/PWA, Android Chrome.
- Test both applications, no workout/program/history mutations, no preference changes, including 1.5 onboarding/search regressions; measure initial bundle/loading, CPU/GPU and memory across repeated openings. Ship feature disabled until review and owner approval, staged rollout with kill switch. Existing phase23 video system remains fallback where already approved.

## Exact-name candidate register (unapproved)

| Trainer definition | Permanent ID | TalktoFit motion ID |
|---|---|---|
| Anti-Gravity Press | `fedb:anti-gravity-press` | `anti-gravity-press` |
| Band Assisted Pull-Up | `fedb:band-assisted-pull-up` | `band-assisted-pull-up` |
| Band Good Morning | `fedb:band-good-morning` | `band-good-morning` |
| Barbell Curl | `fedb:barbell-curl` | `barbell-curl` |
| Barbell Deadlift | `fedb:barbell-deadlift` | `barbell-deadlift` |
| Barbell Glute Bridge | `fedb:barbell-glute-bridge` | `barbell-glute-bridge` |
| Barbell Hack Squat | `fedb:barbell-hack-squat` | `barbell-hack-squat` |
| Barbell Hip Thrust | `fedb:barbell-hip-thrust` | `barbell-hip-thrust` |
| Barbell Rear Delt Row | `fedb:barbell-rear-delt-row` | `barbell-rear-delt-row` |
| Barbell Shrug | `fedb:barbell-shrug` | `barbell-shrug` |
| Barbell Squat | `fedb:barbell-squat` | `barbell-squat` |
| Barbell Walking Lunge | `fedb:barbell-walking-lunge` | `barbell-walking-lunge` |
| Bench Dips | `fedb:bench-dips` | `bench-dips` |
| Bird Dog | `tl:bird-dog` | `bird-dog` |
| Bodyweight Squat | `fedb:bodyweight-squat` | `bodyweight-squat` |
| Cable Chest Press | `fedb:cable-chest-press` | `cable-chest-press` |
| Cable Wrist Curl | `fedb:cable-wrist-curl` | `cable-wrist-curl` |
| Calf Press | `fedb:calf-press` | `calf-press` |
| Copenhagen Plank | `tl:copenhagen-plank` | `copenhagen-plank` |
| Cossack Squat | `tl:cossack-squat` | `cossack-squat` |
| Cross Body Hammer Curl | `fedb:cross-body-hammer-curl` | `cross-body-hammer-curl` |
| Crunches | `fedb:crunches` | `crunches` |
| Cuban Press | `fedb:cuban-press` | `cuban-press` |
| Dead Bug | `fedb:dead-bug` | `dead-bug` |
| Dead Hang | `tl:dead-hang` | `dead-hang` |
| Decline Barbell Bench Press | `fedb:decline-barbell-bench-press` | `decline-barbell-bench-press` |
| Decline Crunch | `fedb:decline-crunch` | `decline-crunch` |
| Decline Push-Up | `fedb:decline-push-up` | `decline-push-up` |
| Deficit Deadlift | `fedb:deficit-deadlift` | `deficit-deadlift` |
| Dumbbell Bench Press | `fedb:dumbbell-bench-press` | `dumbbell-bench-press` |
| Dumbbell Shrug | `fedb:dumbbell-shrug` | `dumbbell-shrug` |
| Dumbbell Side Bend | `fedb:dumbbell-side-bend` | `dumbbell-side-bend` |
| Dumbbell Squat | `fedb:dumbbell-squat` | `dumbbell-squat` |
| EZ-Bar Curl | `fedb:ez-bar-curl` | `ez-bar-curl` |
| EZ-Bar Skullcrusher | `fedb:ez-bar-skullcrusher` | `ez-bar-skullcrusher` |
| Floor Press | `fedb:floor-press` | `floor-press` |
| Front Raise And Pullover | `fedb:front-raise-and-pullover` | `front-raise-and-pullover` |
| Hang Clean | `fedb:hang-clean` | `hang-clean` |
| Hang Snatch | `fedb:hang-snatch` | `hang-snatch` |
| Hanging Leg Raise | `fedb:hanging-leg-raise` | `hanging-leg-raise` |
| Incline Push-Up | `fedb:incline-push-up` | `incline-push-up` |
| Incline Push-Up Depth Jump | `fedb:incline-push-up-depth-jump` | `incline-push-up-depth-jump` |
| Inverted Row | `fedb:inverted-row` | `inverted-row` |
| JM Press | `fedb:jm-press` | `jm-press` |
| Kettlebell Halo | `fedb:kettlebell-halo` | `kettlebell-halo` |
| Kettlebell Thruster | `fedb:kettlebell-thruster` | `kettlebell-thruster` |
| Kettlebell Windmill | `fedb:kettlebell-windmill` | `kettlebell-windmill` |
| Landmine Press | `tl:landmine-press` | `landmine-press` |
| Lunge Sprint | `fedb:lunge-sprint` | `lunge-sprint` |
| Lying Cambered Barbell Row | `fedb:lying-cambered-barbell-row` | `lying-cambered-barbell-row` |
| Muscle Up | `fedb:muscle-up` | `muscle-up` |
| Neutral Grip Pull Up | `tl:neutral-grip-pull-up` | `neutral-grip-pull-up` |
| Pallof Press | `fedb:pallof-press` | `pallof-press` |
| Pendlay Row | `tl:pendlay-row` | `pendlay-row` |
| Plate Pinch | `fedb:plate-pinch` | `plate-pinch` |
| Press Sit-Up | `fedb:press-sit-up` | `press-sit-up` |
| Reverse Crunch | `fedb:reverse-crunch` | `reverse-crunch` |
| Reverse Hyperextension | `fedb:reverse-hyperextension` | `reverse-hyperextension` |
| Scapular Pull-Up | `fedb:scapular-pull-up` | `scapular-pull-up` |
| Seated Barbell Military Press | `fedb:seated-barbell-military-press` | `seated-barbell-military-press` |
| Seated Calf Raise | `fedb:seated-calf-raise` | `seated-calf-raise` |
| Seated Dumbbell Curl | `fedb:seated-dumbbell-curl` | `seated-dumbbell-curl` |
| Seated Leg Curl | `fedb:seated-leg-curl` | `seated-leg-curl` |
| Single Leg Glute Bridge | `fedb:single-leg-glute-bridge` | `single-leg-glute-bridge` |
| Single-Leg Dumbbell Romanian Deadlift | `tl:single-leg-dumbbell-romanian-deadlift` | `single-leg-dumbbell-romanian-deadlift` |
| Single-Leg Hip Thrust | `tl:single-leg-hip-thrust` | `single-leg-hip-thrust` |
| Sit-Up | `fedb:sit-up` | `sit-up` |
| Smith Machine Bench Press | `fedb:smith-machine-bench-press` | `smith-machine-bench-press` |
| Smith Machine Bent Over Row | `fedb:smith-machine-bent-over-row` | `smith-machine-bent-over-row` |
| Smith Machine Calf Raise | `fedb:smith-machine-calf-raise` | `smith-machine-calf-raise` |
| Smith Machine Close-Grip Bench Press | `fedb:smith-machine-close-grip-bench-press` | `smith-machine-close-grip-bench-press` |
| Smith Machine Incline Bench Press | `fedb:smith-machine-incline-bench-press` | `smith-machine-incline-bench-press` |
| Smith Machine Squat | `fedb:smith-machine-squat` | `smith-machine-squat` |
| Snatch Pull | `fedb:snatch-pull` | `snatch-pull` |
| Spider Curl | `fedb:spider-curl` | `spider-curl` |
| Split Jerk | `fedb:split-jerk` | `split-jerk` |
| Sumo Deadlift | `fedb:sumo-deadlift` | `sumo-deadlift` |
| Tate Press | `fedb:tate-press` | `tate-press` |
| Toes to Bar | `tl:toes-to-bar` | `toes-to-bar` |
| Trap Bar Carry | `tl:trap-bar-carry` | `trap-bar-carry` |
| Trap Bar Deadlift | `fedb:trap-bar-deadlift` | `trap-bar-deadlift` |
| Two-Arm Kettlebell Military Press | `fedb:two-arm-kettlebell-military-press` | `two-arm-kettlebell-military-press` |
| Wall Ball | `tl:wall-ball` | `wall-ball` |
| Weighted Pull Ups | `fedb:weighted-pull-ups` | `weighted-pull-ups` |
| Wide-Grip Barbell Bench Press | `fedb:wide-grip-barbell-bench-press` | `wide-grip-barbell-bench-press` |
| Wide-Grip Lat Pulldown | `fedb:wide-grip-lat-pulldown` | `wide-grip-lat-pulldown` |
| World's Greatest Stretch | `fedb:world-s-greatest-stretch` | `worlds-greatest-stretch` |
| Wrist Roller | `fedb:wrist-roller` | `wrist-roller` |
| Zottman Curl | `fedb:zottman-curl` | `zottman-curl` |
