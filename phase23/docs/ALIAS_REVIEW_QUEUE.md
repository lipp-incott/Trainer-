# Phase 23 — exercise label reconciliation (review only)

Never import this file as runtime aliases. These are common exercise-language suggestions for manual Claude/owner review against the final release catalog. Exact movement, equipment and current candidate disposition must match. No personal workout records or usage counts are included. Do not change historic names, exercise IDs or D-007 gates.

| Proposed label | Candidate ID(s) | Disposition | Required confirmation |
|---|---|---|---|
| Abductor Machine | fedb:thigh-abductor | proposed | Seated hip-abduction machine; verify not adduction or lateral cable. |
| Adductor Machine | fedb:thigh-adductor | proposed | Seated hip-adduction machine; verify the movement presses inward. |
| Back Extensions | fedb:hyperextensions-back-extensions | conditional | Bench-supported hyperextension; do not use for floor, GHD-specific, reverse hyper or machine variants. |
| Seated Dumbbell Shoulder Press | fedb:seated-dumbbell-press, fedb:dumbbell-shoulder-press | ambiguous | Both seated definitions have separate IDs. Claude must resolve canonical intent; distinguish back support and press path, not blanket merge. |
| Glute Bridge | fedb:butt-lift-bridge | conditional | Unloaded bilateral floor bridge only; barbell, single-leg or bench hip thrust are separate. |
| Ball Slams | fedb:overhead-slam | conditional | Overhead two-hand medicine-ball slam only; side/rotational, one-arm or wall throw differ. |
| Clam Shells | tl:clamshells | conditional | Bodyweight side-lying clamshell only; band variant needs verified resistance intent. |
| Donkey Kicks | fedb:glute-kickback | conditional | Quadruped bodyweight bent-knee glute kickback only. |
| Zercher Squat | fedb:zercher-squats | proposed | Singular/plural match with bar held in elbow crooks. |
| Cross Body Crunches | fedb:cross-body-crunch | proposed | Alternating opposite shoulder/elbow and moving knee; not bicycle or oblique floor crunch. |
| Dumbbell Snatches | tl:dumbbell-snatch | conditional | One arm from floor only; hang and two-dumbbell variations differ. Respect candidate status. |
| Kettlebell Swings | tl:two-hand-kettlebell-swing | conditional | Two-hand kettlebell swing only; single-arm and overhead style not implied. |
| Skull Crushers | fedb:ez-bar-skullcrusher | conditional | EZ bar only; straight bar/dumbbell/cable variants are distinct. |
| Lateral Walks | tl:banded-lateral-walk | conditional | Banded lateral walk with matching band placement; unresisted walk differs. |
| Low Row | fedb:seated-cable-rows, fedb:leverage-iso-row | ambiguous | Determine cable vs plate-loaded or selectorized leverage and seating/handle. |
| Calf Extensions | fedb:standing-calf-raises, fedb:seated-calf-raise, fedb:standing-dumbbell-calf-raise | ambiguous | Determine knee position, platform and loading mechanism. |
| TRX | None verified | unresolved | Generic suspension equipment name does not specify movement; do not map to ring or inverted row. |
| TRX Row | fedb:inverted-row, tl:ring-row | unresolved | Strap-specific row is not identical to ring or fixed bar; verify definition/asset intent first. |
| Bird Dog Row | None verified | unresolved | Do not substitute unloaded bird dog or renegade row; exact supported row variant needed. |
| Wall Sit | None verified | unresolved | Do not substitute squat repetition; requires wall support and hold. |
| Pit Shark Squat | None verified | unresolved | Equipment-specific belt squat; require exact configuration rather than generic squat. |
| Cable Step Down | None verified | unresolved | Confirm pulley direction, resistance and step direction before animation. |
| Ball Throw | None verified | unresolved | Confirm chest pass, scoop toss, wall ball or another throw; no generic substitution. |

Machine-specific and incomplete names remain unresolved; display correct legacy still/text until clarified. Custom Wagon Romanian Deadlift remains deferred until its equipment configuration is supplied. Review media candidates separately from exercise-identity changes. Any aliases approved by Claude must be tested for exact resolution, negative matches and unchanged historical data; this branch does not implement them.
