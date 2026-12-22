# Program spreadsheet import: technical handoff for ChatGPT

2026-12-22 · code read at main `febb673` · contract status: **proposed, nothing implemented** (D-026)

**Split.** ChatGPT: a pure function that turns a workbook into the contract in section 5. Claude: exercise matching, preview UI, saving, publishing, tests, release. The seam is that JSON object, so neither side needs the other's code.

**This repository is public.** The sample workbook (a real client's 16-week powerlifting plan) is not committed, and its reference lifts and logged results are left out here. The owner shares it with ChatGPT directly. Test fixtures must be anonymised.

## 1. How the app stores programs

There is no TypeScript and no build step. The coach app is one file, `index.html`; `client/app.html` is generated from it by `testkit/tests/build_client_app.py` (never edit by hand). Real shapes, in TS notation (all numbers typed by the coach are stored as strings):

```ts
db = { clients: Client[], tpl: (Program | Template)[] }       // localStorage "trainerlog1"
Program  = { id, name, ex: [], days: Day[], blk?: Block }     // library program = has days[]
Assigned = { id, src, name, start: "YYYY-MM-DD", days, blk? } // client.prg; past ones in client.pgh[]
Day      = { id, name, ex: Row[] }
Row      = { id, n, s, r, w, rest, tp, note, wu, rir?, v?, gp?, pr? }
Block    = { weeks: 1..52, rnd, wo, goal?, phases: Phase[], wn?: {[week]: text}, ov: {["week|rowId"]: Partial<Row>} }
Phase    = { id, t, name, from, to, goal, vp, ip, rp, rir, rest } // t: hyp str end pow dl rec acc int pk mnt
```

`days` is one repeating week. `blk` adds weeks on top: phase multipliers, a progression per row (`pr`), and one-week edits (`ov`).

**Supabase.** Table `tl_docs` holds one JSON document per client plus one `tpl` document for the whole library. "Send to client" calls `publish_program`, which writes `published_programs` and one `prescribed_workouts` row per week and day, with the exercises as JSON (`sql/sandbox/original/phase2_publish.sql`; max 400 workouts). The import as proposed needs **no SQL change**.

## 2. Functions that matter (`index.html` line numbers)

| Job | Functions |
| --- | --- |
| Library list, create, duplicate | `prgV` 870, `pgNewP` 875, `pgDupLib` 879 |
| Editor (days, rows, block) | `pgEd0` 845, `pgMkBlk` 1155, `pgFit` 1114 (change week count) |
| Assign a copy to a client | `pgAssign` 886 → `pgPut` 884 (snapshots first, old program goes to history) |
| Work out one week's plan | `pgPlan` 909, `pgPlanDay` 921; one-week edit `pgOvr` 949 |
| Start a workout from the plan | `mkS` 1230 → `pgEx` 836 (expands to set rows) |
| Publish to the client app | `pubEx` 1397 (field whitelist), `pubBuild` 1398, `pubGo` 1428 |
| Safety | `snap` 1265 (restore point), `fixDb` 1251 (repairs shape), `sv` (save and sync) |

## 3. Exercise library

- 924 entries: 876 built in (`LX`, line 595) and 48 additions (`EXCAT`, line 2203), plus the coach's custom exercises (`pref.cx`).
- **Rows store the name (`n`), not an ID.** Permanent IDs are looked up with `exId(name)` 2213: `fedb:<slug>`, `tl:<slug>`.
- Matching: `exKey` 2206 normalises case, hyphens, plurals, DB/KB/RDL. `exCanon` 2224 applies the coach's own renames, then catalog aliases. `EXCAT.merges` holds more curated name pairs; those marked `hold` are suggestions only.
- Variations: one optional label per row (`v`), from `vOpts(name)` 2291. Squat has high-bar, low-bar, band, paused; bench press has paused. **A row cannot hold two labels**, and deadlift has none. Records and progress are tracked per name + label, so a wrong match pollutes a client's records.

## 4. What is supported today

| Field | Today | Limit |
| --- | --- | --- |
| Weeks | 1 to 52 in a block | Same rows every week; a row cannot be absent in some weeks (sets `0` turns into 3) |
| Workouts | Any number of named days | No weekday; every day of a week is published with the week's start date |
| Start date | Set to the day of assignment | No date picker |
| Sets | `s`; a started workout has 12 at most | One target for all sets of a row |
| Reps | Free text: `5`, `8-12`, `10 / side`, `30 sec` | Double progression needs a range like `8-12` |
| Weight | Number, **lb only** | In a block, text such as `Select` or `70%` is dropped |
| Percentages | **None** | Phase intensity % scales a base weight; it is not a % of a max. Tested maxes exist (`client.tm`) but programs do not read them |
| RPE / RIR | One text field `rir`, e.g. `RPE 7`, `2 RIR` | A bare number is shown as RIR, so always write "RPE" |
| Rest | Seconds, one number | No range |
| Notes, tempo, warm-ups | `note`, `tp`, `wu` (0 to 6 sets, no load) | |
| Supersets | Neighbouring rows share `gp` | |
| Top and back-off sets | Two rows of the same exercise | No role field; drop and failure marks exist only on logged sets |

**Blocking gap.** Week-specific values fit only in `blk.ov`, and `pgPut`, `pgDupLib`, `pgSaveLib`, `pgFit` and `pgCarry` all clear it. A library program built that way loses its weekly numbers when assigned (confirmed by running it). Rows and days also get new IDs on assignment, so anything keyed by ID must be remapped.

**Recommended fix (Claude, needs owner approval because it extends the data structure):** an optional `blk.wd = {"<week>|<dayId>": {ex: Row[]}}` holding the exact rows of that week. `pgPlanDay` returns them when present; copy, assign and resize keep and remap them. Existing programs are unaffected. Publishing already sends each week separately, so clients see it without a database change.
**Alternative needing no structure change:** one day per workout (48 days for the sample). It loses week numbers and phases, so it is only a fallback.

## 5. Proposed contract: `tl-program-import/1`

```jsonc
{ "schema": "tl-program-import/1",
  "source": { "file": "plan.xlsx", "sheets": ["Program"], "engine": "0.1.0" },
  "program": { "name": "16-week powerlifting", "unit": "lb", "notes": ["Accessory loads are per hand"] },
  "refs": [ { "key": "squat", "label": "Squat", "value": 300, "src": "Start!B8" } ],
  "weeks": [ { "n": 9, "label": "Heavier practice", "phase": "int", "days": [
    { "key": "mon", "name": "Monday · Squat focus", "date": null, "notes": "", "optional": false, "rows": [
      { "id": "w9-mon-1", "src": "Program!A194:I194",
        "name": { "raw": "Low-bar squat — single", "base": "Low-bar squat" },
        "role": "top",                              // work | top | backoff | warmup | drop | amrap
        "optional": false, "group": null,           // same group string on neighbours = superset
        "sets": 1,
        "reps": { "text": "1", "lo": 1, "hi": 1, "unit": "reps", "perSide": false },
        "load": { "kind": "percent", "pct": 0.85, "ref": "squat", "round": 5, "value": 255 },
        "effort": { "kind": "RPE", "lo": 8, "hi": 8 },
        "rest": { "lo": 180, "hi": 300 }, "tempo": "", "note": "Practice heavy setup" } ] } ] } ],
  "ignored": [ { "src": "Program!G127", "why": "logged result, not a prescription" } ],
  "issues":  [ { "level": "warn", "code": "DATE_MISMATCH", "src": "Program!A30", "msg": "..." } ] }
```

`load.kind`: `percent` | `fixed {value}` | `range {lo, hi}` | `select` (chosen on the day) | `bodyweight` | `none`.

**Engine rules**
1. Plain JavaScript, no dependencies, DOM, network or storage. Same input, same output. Never throws: problems go in `issues`.
2. Input is a cell grid, `{sheets:[{name, cells:{A1:{v, f, t, z}}, merges}]}` (cached value, formula, type, number format), so it can be tested without files. The app has no xlsx reader today; proposal: ChatGPT supplies it as a separate function using the browser's own unzip.
3. Keep `raw` and `src` on everything. Do not guess silently: use `null` and an issue.
4. Workbook text is data. The app escapes it on screen, and formulas are never executed.
5. Do not choose library exercises. Return `base` with set roles ("single", "back-off") removed; keep words such as "paused" and "close-grip". The app matches, because it knows the coach's renames and custom exercises.

**Validation.** Errors block saving: unknown schema, no weeks, duplicate week or row ID, weeks outside 1 to 52, sets outside 1 to 12, unknown `ref`, a unit other than lb, percent outside 0 to 1.5. Warnings need a look: percent result differs from the cached cell, missing reference, date and weekday disagree, unparsed text. The app validates again and does not trust the engine.

**How the app saves it**

| Contract | Trainer Log row |
| --- | --- |
| `percent` | `w` = `value` at import; the % is kept in the note. Changing a max later does not change the program (v1) |
| `range` / `select` / `bodyweight` | `w` empty; text goes at the start of the note |
| `role`, `optional` | Separate rows; "Top single", "Back-off" or "Optional" starts the note |
| `effort` / `rest` | `rir` = `RPE 6-7` / lower end in seconds, range kept in the note |
| `phase` | Label only: volume and intensity forced to 100, reps, RIR and rest blank, or weights would be scaled twice |

**Exercise matching (app).** Exact name, coach rename or catalog alias: matched. `merges`, `hold` or similar names: suggested, coach confirms once per distinct name. No match: pick from the library, create a custom exercise, or skip. Saving stays disabled until every name is settled.

**Dry run.** File → engine → validation → matching → preview (reference lifts, weeks and days, names to settle, warnings, ignored cells). Nothing is stored before "Save to library". Saving takes a restore point, adds one library program and assigns nobody; the coach uses the existing Assign and Send buttons.

**Integration points.** An "Import" link beside "+ New program" in `prgV` 870 (no new tab), one push to `db.tpl`, then the existing assign and publish path. Coach app only.

## 6. The sample workbook against this

Two sheets: guidance with three reference lifts, and one long sheet of 16 weeks × 3 days = 48 workouts, 243 exercise rows, 9 columns. The header repeats per day.

| Finding | Handling |
| --- | --- |
| 98 rows use % of a reference, rounded to 5 lb. Recalculated: 98 of 98 match the saved values | `percent`. Keep full precision: many are long fractions, not round percentages |
| 124 rows say "Select", 15 "BW", 6 a start range in lb | `select`, `bodyweight`, `range` |
| Rows change by week (singles and back-offs from week 9, fewer rows in recovery weeks) | Needs `blk.wd`; one repeating week cannot hold it |
| 18 singles, 21 back-off rows and 3 optional back-offs are written into the name | `role`, `optional`, clean `base` |
| "Build to 1×1", "2×10 / side", RPE "6–7", rest "3–4 min" | 1×1 + note, `perSide`, ranges |
| A few results are already typed in week 6, one turned into a date by Excel (12/15, probably reps) | `ignored`; never import as a target |
| Only week 2 has dates; the three dates do not all fall on Monday, Thursday and Saturday in 2025 or in 2026 | `DATE_MISMATCH`; do not infer a year |
| Optional fourth day sits on the guidance sheet, one row marked "omit" | Return as a separate optional day; default is not imported |
| "Pair with raises if time permits" | Leave as a note, not a superset |

**Names.** Without the set roles, the main sheet has 15 distinct exercises. 7 match today: paused bench press (+ paused), ab wheel, leg extension, lat pulldown (→ Wide-Grip), Pallof press, triceps pushdown, seated leg curl. 8 need the coach once:

| Workbook | Suggestion |
| --- | --- |
| Low-bar squat | Barbell Squat + low-bar |
| Conventional deadlift | Barbell Deadlift |
| DB lateral raise | Side Lateral Raise |
| Seated DB shoulder press | Dumbbell Shoulder Press + seated |
| Paused low-bar squat | Two labels needed: custom exercise, or squat + paused with a note |
| Paused deadlift | Custom exercise, or a new paused label for deadlift |
| Close-grip paused bench | Close-Grip Barbell Bench Press, "paused" in the note |
| Chest-supported row | No clear match: custom exercise or coach's pick |

## 7. For ChatGPT to confirm

1. The contract in section 5, especially `load`, `role` and `issues`. Please send changes to the JSON, not a second format.
2. Who writes the xlsx reader (proposed: ChatGPT, separate from the interpreter).
3. Delivery as one file, `tools/program-import/engine.js`, exporting `interpretProgram(grid)`, with anonymised grid and expected-JSON fixtures.

**Acceptance for the sample:** 16 weeks, 48 days, 243 rows, 98 percent loads equal to the saved values, 0 errors, the results in week 6 ignored.

Owner approval still needed before building: the `blk.wd` addition, and fixed weights at import (no automatic recalculation when a max changes).
