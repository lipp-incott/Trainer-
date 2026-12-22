# Program spreadsheet import: app side

Contract `tl-program-import/1`. Engine 0.1.0 by ChatGPT, unmodified, in `tools/program-import/` (see its README). App code: one block in `index.html`, "Program import (coach app only)", which `build_client_app.py` leaves out of the client app. No SQL change.

## Flow

Programs > Import > .xlsx or .csv > `readProgramFile` > `interpretProgram` > `piRead` (the app checks everything again) > coach settles open items > Save to library. The file never leaves the device. Nothing is stored before Save, which takes a restore point, adds one library program and assigns nobody.

| Open item | How it is settled |
| --- | --- |
| Exercise name without an exact match | Suggestion, library search, new custom exercise, or leave out. Asked once per name |
| Missing reference lift | Type it once |
| Saved cell and calculated weight differ | Pick one, or type a weight |
| Unreadable sets, reps, load, effort; any engine error on a row | Correct the row or leave it out |
| Engine error without a row; file without a unit | Tick to confirm |
| Optional rows and optional days | Keep (marked Optional) or leave out. The separate optional workout is off by default and can be saved as a template |
| Wrong structure (duplicate or missing week, kg, no workouts) | Not possible in the app: correct the file |

Any row can be tapped and edited in the preview.

## Data (additive, D-027)

- `blk.wd = {week: {dayId: {name, ex: Row[], nt?, dr?}}}`: the exact rows of every day of every week. Empty list = nothing planned. `nt` day note, `dr` date as written. It is nested instead of the proposed `"week|dayId"` key because rename rollback uses `|` as its path separator.
- `Row.imp = {src, raw, px?, role?, opt?, w, ld}`: origin of the row. For percentages `ld = {k, pct, ref, rl, rv, rnd, u, sv}`. A row weight that differs from `imp.w` was set by the coach.
- `blk.imp = {v, file, at, notes, refs: [{key, label, value}]}`.
- `days[]` keeps order, ids and a copy of the first planned week. An older app version shows that week as a repeating program.
- Programs without `blk.wd` use the same code paths as before.

Copy, assign, save to library, use again, next block: weeks copied, day ids remapped, new row ids. Longer: new weeks are empty, with "Copy week" in the editor. Shorter: asks before removing planned weeks. Phases are labels and do not scale exact weeks. Publishing sends each week's rows through the existing `pubEx` whitelist, so import data and reference values are not sent; days named after a weekday are dated on that weekday.

## Reference weights

Client program > More > Update reference weights (also in Block & phases, and for library programs). `pgRefPlan` passes only eligible rows to the engine's `previewReferenceChange`; the coach sees old and new values, picks the first week and unticks workouts, then confirms. Never changed: started or finished workouts, workouts whose date has passed, weights changed by hand.

- **Past dates** (`pgRefNo`): a day named after a weekday is past from the next day on, also inside the current week. Today is not past. A day without a weekday has no date of its own and is past when its week is over.
- **Client state** (`pgLive`, `pgUsed`): when the sheet opens and again at confirmation, the app asks the cloud which workouts of this program have a log and which are open on the client's phone. The client app reports the open ones as `client_state.data.op`, a list of prescription keys (existing column, no SQL). Without a certain answer (offline, signed out for a client who has the app, sync not finished, 15 s timeout) nothing is saved.
- **Sharing** (`pubGo`, `pubPin`, programs with exact weeks only): the same check runs first; without an answer nothing is shared. Started and finished workouts are sent again exactly as the client already has them, so their prescription keeps its version.

 It never runs by itself, and the client sees new weights only after the program is shared again.

## Limits

- lb only. Percentages without a rounding rule are kept to two decimals.
- Rest is one number in the app: the lower end is used and the range is written in the note. Warm-up rows are imported as normal sets, marked Warm-up.
- An optional template keeps its weights: reference updates cover programs, not templates.
- A workout open on a client's phone keeps the weights it was started with, always. If the phone is offline, or started it in the last seconds, or still runs the older client app, the coach's device cannot know yet: the plan for that workout may be recalculated and shared, but the client's workout is not touched.
- .xlsx needs `DecompressionStream` (Safari 16.4 or newer); older browsers get a message and can use .csv.

## Tests

`python testkit/tests/program_import_test.py` (136 checks, invented data) and `node --test tools/program-import/test/*.test.js` (15).

## Names, week grid and day labels (PR 28, D-028)

- `python tools/catalog-display/embed.py` writes the changed names and the helpers of `presentation.mjs` into the marked block of index.html (`--check` compares). Then rebuild the client app.
- `exN(name)` is for visible text only, `exN2` for lists where two exercises could show the same words. Never use them for `data-n`, option values, keys, queries or stored data.
- `exLab`: a typed standard name resolves to its catalog exercise, with or without history ("Bench Press" is stored as "Barbell Bench Press - Medium Grip"). Names the account already has win: logged, custom, planned, alias targets (`exKept`). Short names the app already ties to the same catalog entry (Squat, Deadlift and others in `XM`) stay as typed.
- `piCsr`: chest-supported rows always ask. `pgDT` / `dayTitle`: Day N per week over the workouts that exist, only when `blk.imp` is set.
- `wkGrid`, `wkBar`, `wkProg`, `pgWkS` (coach) and `cxWkS` (client) draw the weeks. Progress = distinct finished week + day pairs.
- Sync functions: only two view functions changed (`imSum`, the second `imH`, both show names); their fingerprints in testkit/tests/phase22/fixtures were updated. All other pinned sync functions are byte-identical.
