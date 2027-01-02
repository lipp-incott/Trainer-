# Trainer Log — Coordination changelog

This file summarizes known milestones; it is not a replacement for the detailed release notes or Git history. Dates are snapshot dates unless a release date is independently verified.

## 1.6.0 interactive 3D exercise demonstrations (release candidate, NOT released, 2026-12-30)

- 3D player in the coach and client apps: turn, pinch to zoom, play, pause, speed, highlighted muscles.
- **The 3D figure is now the one demonstration, in place on the exercise page** (D-061): it replaces the clips, the two-photo sequence, the YouTube player of Cable Step Down, the video search links and the "View in 3D" buttons. Thumbnails stay everywhere. If it cannot be loaded, the thumbnail stays with "Try again". 13 exercises that one figure cannot show say so.
- **Exercises matched by hand keep their exercise after the update** (D-060): stored by permanent id instead of a place in the list, which would have pointed to other exercises with the 30 new ones. What cannot be told for certain is asked again, never guessed.
- An approval of a movement also covers the displayed name and the instructions (D-062).
- Tabs Correct Form and Incorrect Form directly below the figure: common mistakes to choose from, played on the figure, with the body region marked. 70 mistakes, each with its own approval. 25 are approved, on 10 exercises and variations; everywhere else only the correct form shows.
- Conventional barbell deadlift corrected after the owner's review (D-047): vertical bar path over the middle of the foot, knees move back, hips lead the way down. The earlier movement is a separate mistake to review. Approved by the owner on 2026-12-30, correct form; no other motion changed.
- Technical corrections: late answers of a closed or replaced load change nothing, closing gives back all graphics memory (also when going to another page), approvals are bound to name, id, variation, muscles and words as well as to the files (D-048). Both apps say 1.6.0.
- Thumbnails open the 3D demonstration directly wherever an approved one exists, with a small cube mark: Exercise Library (list and grid), workouts, the exercise picker and the Program Builder, both apps (D-049). The pictures stay static. Exercises in the Program Builder now have a thumbnail.
- Shoulder mistakes ("shoulders creep up", "roll forward", "arms go too far back", half shrugs) are much easier to see: 34 mistakes in 32 movements, after the owner's review (D-052). Correct forms unchanged.
- Closing a demonstration leaves the screen below untouched: progress, selection, scroll position and typed values.
- Assigning a program could leave a figure running without a visible sheet; every way a sheet leaves the screen now goes through one cleanup.
- 207 movements with 601 incorrect-form demonstrations are imported (D-050), in 244 exercises and variations. **All 244 are approved and on in correct form** (D-053): some watched by the owner, most approved by the owner on Claude's check without watching them. 122 questionable or unmatched exercises are in a separate review queue. Decision D-045.
- Corrected after the owner's review (D-053): knees and toes further out in 12 squats, a straight bar path in the Deficit and Sumo Deadlift, posture of the Machine Preacher Curl and the Wall Sit, a much clearer "Back rounds" in the Deadlift. Assisted Pull Up shows the band.
- Reverse Crunch and Calf Press On The Leg Press Machine are no longer offered for new workouts (owner's request). Workouts that contain them keep them, with their history.
- Second batch (D-055): 300 exercises and variations were approved by the owner; 16 movements were then corrected after the owner's notes and two were made new (Cable Step Down, Curtsy Lunge). These 18 and the two five-second hip holds wait for the owner's approval and do not show in 3D until then (297 of 317 are on). Leverage Decline Chest Press and Calf-Machine Shoulder Shrug are no longer offered for new workouts; logged workouts keep them.
- Third batch (D-056): 68 more exercises and variations got a 3D movement with their own mistakes, 62 of them with movements newly made by Trainer Log. They wait for the owner's approval and do not show in 3D until then (297 of 385 are on). Ten new pictures.
- Fourth batch (D-056): 38 more exercises and variations, 33 of them with newly made movements, with pictures. Also off until approved.
- Fifth batch (D-056): 160 more exercises and variations, with 110 newly made movements (Olympic lifts, squats, kettlebells, cables, arms), with pictures. Off until approved.
- Sixth batch (D-056): 36 more exercises and variations, 35 of them with newly made movements (Smith machine, racks, landmine, levers, calves, strongman), with pictures. Off until approved.
- Seventh batch (D-056): 61 more exercises and variations, 55 of them with newly made movements (jumps, sprints, throws, sleds, hanging, bodyweight drills), with pictures. Off until approved.
- Eighth batch (D-056): 132 more exercises and variations, 126 of them with newly made movements (core, exercise ball, bands, neck, stretches, self massage), with pictures. Off until approved. 13 exercises stay without a 3D movement: assisted stretches that need a second person, and movements the figure cannot show (fingers, drawing in the belly).
- Incorrect Form: a mistake that cannot be seen in a movement (the figure would move as in the correct form) is no longer offered for it; 20 such clips were taken out before anyone saw them.
- Approved by the owner on Claude's check (D-057): 452 more exercises and variations show their 3D movement in correct form. 21 movements with a doubt and the questions about names stay off.
- 33 exercise names the owner made up are in the library (30 new entries, 3 lead to an existing exercise), each with how-to steps, muscles, a picture and a 3D movement that waits for approval. Logged workouts are unchanged. 13 of these names now count for the muscles they train; before, the app guessed from the name, and some counted for nothing.
- Corrected before approval: the hands no longer go through the wall in the Linear Acceleration Wall Drill, straight supporting arm in Push Up to Side Plank, the hips rest on the bench in the Bench Hollow Hold.
- After the owner's review (D-058): 14 watched exercises and 24 of the owner's names show their 3D movement. 13 exercises the owner does not want are no longer offered for new workouts; logged workouts keep them. Bench Block has the block on the bar, Single Leg Elevated Squat is done standing on a box, T Bar Shoulder Press half kneeling (approved from pictures). Split Squats is the split squat without a jump, with dumbbells at the sides and a new How-To.
- After the owner's review of the last page (D-059): 41 more exercises show their 3D movement, now all 831; the last two, Clean and Jerk and Low Row Machine, were corrected after the owner's references. Cable Step Down with less knee bend, Leverage Shoulder Press with a wide grip, SSB Front Squat with the bar on the back. Leverage High Row is now called Underhand Lat Pulldown Machine; its history stays.
- Includes the set-logging hotfix 1.5.1.
- Safeguard (D-054, found by ChatGPT): an earlier approval can no longer cover a later, different change of the same movement.
- 82 new thumbnails in Light Charcoal, made from the 3D models, for exercises that had none; 34 more library names show the approved picture of the same movement. Existing pictures stay.
- Exercises, variations, history, thumbnails and the Recovery Heat Map are unchanged. No SQL.
- Lat Pulldown: Neutral grip and Close grip are now one variation, Close Grip (D-046). Saved workouts are not rewritten; history, records and trends of both are shown together, so a few personal records can look different. Lat Pulldown Machine keeps both.

- After ChatGPT's review of a53d2be (D-051): an approval now also covers every other name that leads to the exercise, the permanent ids behind them and the meaning of the variation; names nobody confirmed show no 3D. Leaving the app with another sheet above the demonstration now closes the demonstration and not the other sheet, and frees its graphics memory. 23 of the new thumbnails were taken again from the side where the working muscle can be seen. A private review page lets the owner approve, reject or correct each movement.

## 1.5.1 set-logging touch hotfix (2026-12-31)

- Tap or hold the set number, previous value or unoccupied space in the set row to open the existing set-type menu. Reps, weight and Done retain their normal behavior. Prevent native selection on non-editable row elements and cancel a hold on movement.
- Keep the inline workout's existing set buttons in place during completion updates; refresh progress, muscles, set status and values without replacing the touch targets. Rapid taps may log or undo individual sets in any order.
- Same trainer and generated client apps. No SQL or changes to saved workout format, timer/RIR preferences or history.
- Source-level regression: `node --test testkit/tests/set_row151.test.mjs`. Verify native touch behavior on a real iPhone.

## 1.5.0 smart exercise search and first steps (2026-12-29)

- New users only: the rest timer and the effort question (RIR) start switched off. After the first logged set a one-time question offers both. Established users keep everything as it is.
- Guided tour for new users, separate for coach and client app, optional, resumable and repeatable in Settings, Help. Examples in it are never saved. Decision D-044.
- Switching the timer or the effort question on or off now also reaches the other devices of the account; if both changed it, the later choice counts. Signing in to another account on an empty device no longer keeps the previous account's settings.
- One search engine for Add, Replace, program builder, Exercise Library, Strength progression, import choice and the merge lists, in both apps. It understands gym short words (db, rdl, ohp), any word order, unfinished words, small spelling errors, other names, variations and equipment, and puts the best match first whatever is a favorite or logged most.
- A variation named in the search is shown on the row and taken over when the row is selected; it can be changed in Review.
- With a text the picker shows one ranked list. "Add as a new exercise" is left out when the text already names an exercise. Built-in exercises that read the same show once.
- A deleted custom exercise is no longer offered in the client app before a restart.
- After ChatGPT's review: the equipment filter also finds variations made with that equipment (Cable + "reverse fly"); an entry that is an approved variation of another exercise no longer comes before it (High Cable Row and Cable Row, High); names such as "Constructor Curl" no longer break a search.
- Works on the device only and stores nothing. No SQL. Exercise IDs, names, history, records and programs are unchanged. Decision D-043.

## 1.4.9 exercise search (2026-12-25)

- Exercise search (add to a workout, program day or replace), both apps: the category row, the muscle and equipment menus and the All exercises / Selected tabs are gone. A filter button beside the search field opens a Filters sheet with the same choices, Reset and Apply Filters; muscle group and equipment each open a list inside the sheet. Closing the sheet (small X, swipe down or a tap outside) without Apply changes nothing.
- The filter button shows how many filters are active. Active filters show as chips that can be removed with one tap; without filters there is no chip row.
- Bottom: "Add exercises (3)" with Review beside it. Review lists the selection in order with variations and remove, and "Back to search".
- Keyboard: the search window ends above it with a slimmer title and bottom bar, a new search text starts at the best match, and the "Add as a new exercise" rows come after the matches (they still lead when nothing matches).
- Pulling the list down while typing puts the keyboard away and no longer closes the search, which would have dropped the selection. Swiping the title down still closes it.
- A new name that a filter would hide keeps its row after it is selected.
- Not changed: exercise IDs, library, history, storage, sync, thumbnails, favorites, logged counts, variations. No SQL. Decision D-042.

## 1.4.8 light charcoal thumbnails (2026-12-25)

- All 181 thumbnails in use are replaced by the owner's light charcoal versions. The 5 other pictures of the package belong to no exercise and are not published, as its own notes ask. Mapping, merges and variations are unchanged.
- 43 pictures with a lot of empty background are zoomed in by 6 to 25 %. Person and equipment stay complete.
- Pictures: 64 px in the Library list and the exercise picker, 76 px in the workout (56 and 66 px on phones up to 350 px wide). Less padding keeps the rows compact.
- Charcoal edge in place of the white one. The muscle badge on the picture is 25 % smaller.
- Coach and client apps. New picture revision, so phones load the new pictures. No SQL, nothing stored changes. Decision D-041.

## 1.4.7 isometric holds (2026-12-24)

- Adductor Machine and Abductor Machine have an Isometric Hold variation that is logged as time. Adductor Hold and Abductors Holds can now be merged into it from Library > Review and merge.
- Seconds and reps stay apart everywhere: totals, volume, records, charts, progression hints, recovery estimate, history. The other sets of these machines are counted as before.
- Switching a logged set between a hold and plain sets asks first. Tagging many old workouts at once does not offer a hold for rep sets.
- A pasted or renamed old name keeps its variation (Pause Bench becomes Bench Press, Paused).
- The owner's answers on the unclear names are in the same screen. Same exercise: Chest Press, Curl, Chest Fly, Bulgarian Split Squat, Chest Supported Row (Machine Row), Kettlebell Squat (Goblet Squat), Glute Raise (Glute Bridge). Variation: Tempo Squat (Squat, Tempo), Single Arm Tricep Extension (Triceps Pushdown, Single Arm). Different and no longer listed: Vertical Leg Press, Standing Cable Row, Bar Push Up, Kneeling Dumbbell Shoulder Press, SSB Front Squat.
- Client app exercise picker: the standard names are among the first again (since 1.4.4 Bench Press was listed further down).
- No change to stored data, storage format or sync. No SQL. Decisions D-038, D-040.

## 1.4.6 exercise thumbnails (2026-12-24)

- 181 new pictures (WebP, media/thumbs/) for 181 exercises and 11 variations, in the workout, exercise search, Library, merge screens and How-To without photos, both apps. Mapping from the owner's December 24 backup (tools/thumbnails/mapping.json).
- A variation shows its own picture where there is one, else the picture of its exercise. The account's own renames and merges decide first.
- 8 exercises keep the old picture: Alternating Lunge Kettlebell Swing, Banded Lateral Hold, Curtsy Lunge, For, Kneeling Clean To Press, Overhead Tricep Extension, Scap Retraction, Shoulder Stretch. The two-photo demonstrations on the exercise page and in How-To stay.
- If a new picture cannot load, the old one shows. Picture addresses carry a revision, so a changed picture is never served from an old cache.
- Not changed: exercises, merges, variations, history, muscles, storage, backups, sync. No SQL.

## 1.4.4 exercise library consolidation (2026-12-24)

- 22 standard exercises from the owner's list, with their other names and variations. Typing, searching or importing an old name leads to the standard exercise and variation. Lat Pulldown Machine has its own exercise id and stays apart from Lat Pulldown.
- Library > Review and merge: one screen with every duplicate in this account's own history, with counts. One verified backup, all merges together, every record compared before and after, one tap to undo. Nothing is merged until the coach confirms.
- The rest of the library was reviewed too: Squat, Arnold Press, Dumbbell Shoulder Press, Cable Row, Leg Extension and other clear duplicates are in the same screen, also names typed in different ways. Unclear names are shown there, not selected.
- Not merged: Adductor Hold and Abductors Holds. They are logged as time, the machines as weight and reps, so their seconds would count as reps.
- For and Banded Lateral Hold are no longer offered. Their workouts stay.
- New definitions: Rotational Medicine Ball Throw, Dumbbell Clean and Press (926 in total). Captain's Chair Leg Raise is shown as Captain's Chair.
- Not changed: thumbnails, animations, calculations, storage format, sync. No SQL. Decision D-037.

## 1.4.3 variations in the Exercise Library (2026-12-24)

- Exercise page in the Library, both apps: a Variations section with every variation, and "Add variation". No workout is needed or started. Library rows show how many variations an exercise has.
- Search in the Library and in the workout picker finds an exercise by a variation ("close grip", "close grip bench").
- A variation added in the Library is the same kind as one added in a workout: it stays after a restart and is offered in the workout picker and the program editor.
- Not changed: variation IDs, merged exercises, workout history, records, programs, storage, sync. No SQL.

## 1.4.2 UI hotfix (2026-12-24)

- Rest timer: one switch for every exercise instead of one per exercise. It sits under Effort question (RIR) in the exercise More menu and in Settings, and "No timer" in the rest window uses it. Rest times are kept. The coach app and the client app each keep their own setting. Exercises that were switched off one by one follow the new switch, so their timer runs again until it is turned off.
- Strength progression: the exercise is chosen in a sheet with search, other names, workout counts, Most used and A to Z. Only exercises this client logged are listed.
- Exercise searches: scrolling the results or tapping a row puts the keyboard away. Text, position and selection stay. The whole row selects, the star stays separate.
- Menus and exercise pickers are about 10% smaller in text, picker pictures 20%, rows 17%. Fields for logging, search text and the bottom bar are unchanged, and menu buttons are at least 44 px.
- Not changed: the bottom bar fix of 1.4.1, history, storage, sync, calculations, pictures. No SQL.

## 1.4.1 navigation hotfix (2026-12-23)

- The bottom bar stays at the bottom of the screen while scrolling and past the ends, in the coach app and the client app. The page now scrolls inside the app instead of moving the whole document.
- Not changed: storage, sync, workout data, navigation, swipes, design. No SQL.
- Side effects in Safari: the address bar no longer shrinks while scrolling, and a tap on the status bar or a pull down no longer scrolls to the top or reloads.

## 1.4.0 release candidate (2026-12-22, for ChatGPT's review, not released)

One build of the Axis redesign (PR 33), data safety (PR 34) and the merge backup fix (PR 35); each has its own entry below. After ChatGPT's final review of PR 34:
- Two open tabs: before every save the app takes in what the other tab stored. A workout changed in both keeps both versions (the other one is in Sync conflicts).
- If there is no room to keep both versions, nothing is written over and the app says so. The same goes for switching accounts. A restore needs a stored recovery copy of the current data first.
- "Synced" is shown only when the data is stored on this device and the cloud confirmation is recorded. Otherwise "Not saved" or "Not synced", with a new try every 20 seconds.
- The move to IndexedDB is not included; it is planned for 1.4.1.

## 1.4.0 Axis redesign (2026-12-22, ready for ChatGPT's final review, not released)

- New look in both apps and the client login page: graphite and mint, dark only, system font (no request to Google Fonts any more).
- Coach tabs: Today, Clients, Programs, Library, More. Calendar opens from Today and More. My Training, imports, name merging, backup and Settings are under More.
- An open client has its own bar: All clients, the client's name, and Overview, Training, Log, Progress, Details. The bar stays reachable under summaries, editors and history. Leaving a form with unsaved text asks first. Targets is inside Progress. Archive, delete and status are in Details.
- Personal tabs (My Training and the client app): Today, Training, History, Progress, Profile.
- Workout screen: sets are logged on the page, with last time next to each set. Pause, Add exercise and Finish are at the bottom. Pause shows the tabs again and changes nothing in the workout; Resume is offered on the other pages. A tap on the name still opens the full logger.
- Add exercises: several at once, kept while searching and filtering, reviewed in order before adding. Also in the program editor. Replace is still one tap.
- The picker works with a keyboard and a screen reader: Enter or Space selects, the state and the number selected are announced, each star names its exercise, and the focus stays in place when the list changes.
- A repeated workout shows its planned sets before it is opened (it said "0 of 0 sets"), and the workout page counts volume only from finished sets.
- Rest timer and RIR question belong to one client, workout, exercise and set, My Training included. Each client keeps their own while another one is open; Finish stops only its own. A rest that ends while its client is off screen still sounds.
- Resume asks before it closes a pop-up with unsaved text. Stay keeps the text, Leave opens the right workout. Untouched and self-saving forms do not ask.
- Planned sets that were never checked off count for nothing: sets, volume, records, recovery, muscle maps, weekly targets, personal bests, shared recaps. Finishing asks when something is not logged. A workout finished with nothing logged, or without any exercise, stays in the log as "Not logged" and is not a completed workout. Decision D-031.
- Fixed, also on the live version: moving from reps to weight within 30 ms could put the weight into the reps field. The delayed "select all" of the first field took the focus back.
- Unchanged: stored history, sync, backup and restore, exercise names. No SQL. Decisions D-030, D-031 (D-031 is the one approved calculation change).

## Personal profile and sync safety (2026-12-22, PR 34, waiting for review, not released)

- Fixes data loss: an out-of-date local copy or a second tab no longer deletes workouts in the cloud; a workout saved just before the app closes is kept; the client app no longer joins personal profiles and deletes one of them.
- Several personal profiles stay as they are. History shows a notice, and the review has "Show this one". New profiles use one fixed id per account.
- Late answers for one account are never applied to another. Deletions reach the cloud only when they were made on purpose. The other version of a conflict is stored before anything is replaced.
- Release blocker for 1.4.0. No SQL. Details: docs/data-safety/INCIDENT_REMEDIATION.md.

## Merge backup on a large account (2026-12-22, owner report, waiting for approval)

- Merging an exercise could stop with "The backup could not be saved and checked, so nothing was changed." An iPhone gives the app 5 MB and counts every character twice once the data holds one curly quote or emoji, so data plus a full copy no longer fitted. No data was changed or lost.
- Large recovery copies are now stored packed (about a quarter of the size). The same step protects history tagging, library updates, rollbacks and client workout conflicts, so those work again too, and a large account keeps up to 8 recovery copies where often only one fitted.
- The check before a merge is stricter: the saved copy is read back and all of it must match, not only the number of clients. Without a verified copy nothing is changed, as before.
- Exported backup files, restore, cloud data and workout data keep their format. No SQL. Decision D-032.


## Start a program in any week (2026-12-22, owner request)

- Assigning a program with more than one week asks "Start in week" next to the start date. The chosen week begins on that date; the weeks before it are skipped, not marked as done.
- Program card > Change week: pick the week the client is in now. Logged workouts, the plan and the start date stay; only the existing week offset (`blk.wo`) changes. Before, this was only at the bottom of Timeline > Week details.
- With a start date in the future, both apps stay on the chosen week until that date.
- A client with the app sees the new week after the coach shares the program again; the app says so. No SQL.

## Exercise merge as a variation, muscle model, shorter catalog (2026-12-22, released with PR 29)

- Merge screens rebuilt: pick source and destination, same exercise or a variation, review what moves, undo from Merge history. 241 catalog entries leave the pickers; their history, programs and records stay. Muscle pictures use the approved body-v2 character everywhere.
- Review corrections: a client workout logged under the old name is compared with its own plan again after a merge (it was compared with the standard exercise); a late workout under a name from the library update keeps its variation after a merge; "Undo last merge" is now "Undo last rename" with the names; the review step opens at the top; 44 px buttons; variation names in any script.
- No SQL.

## Standard exercise names, week grid, Day 1/2/3 (2026-12-22, released with PR 27)

- 292 of the 924 catalog exercises show a clearer standard name in both apps. Only the display changes: stored names, ids, aliases, variations, history, records and pictures stay. The coach's own names stay as written. Search finds the new and the old name.
- A chest-supported row in a spreadsheet is never matched by itself. The coach picks cable, machine, dumbbell or barbell, a library exercise, a custom one, or leaves it out.
- The coloured timeline is replaced by a week grid in both apps: Week X of Y, phase, finished workouts counted from real logs, tap a week, Previous / Next at the thumb. More than 16 weeks are shown in pages.
- Imported workouts are called Day 1, Day 2, Day 3 with the training focus below. The name from the file, its weekday and the planned date stay stored.
- Importer, exact weeks, recalculation and their protections are unchanged. No database change. Decision D-028.

## Program spreadsheet import (2026-12-22, released with PR 27)

- Programs > Import reads an .xlsx or .csv plan on the device, matches exercises, shows every week for checking and editing, and saves it as a library program. Saving is blocked until every open item is settled.
- Imported programs keep the exact sets, reps and weights of every week through assigning, copying, resizing and sharing. The program editor gets a week selector for them, and assigning asks for a start date.
- Update reference weights: the coach enters a new squat, bench or other reference and recalculates chosen future workouts. Started, finished and past workouts (also earlier days of this week) and hand-set weights never change; the cloud is checked first, and without an answer nothing is recalculated or shared.
- Programs made in the app work as before. No database change. Decision D-027.

## Library 1.2.9 update — new 3D heat-map character, model202 (2026-12-21, approved by the owner, released with PR 25)

- The heat map shows the owner's `model202.blend`: full-body grey anatomical figure with front and rear muscle fibres, neutral standing pose, no animation. Viewer, one-finger 360 degree rotation, tap, zoom, colours, recovery and volume calculations are unchanged.
- Muscle colours now come from a per-pixel muscle mask instead of one muscle per mesh corner, so the borders follow the drawn muscles; the fibre shading stays visible under the colour.
- One file, media/heatmap/body-v2.glb (778 KB with textures; before 723 KB in two files). After the first download it is kept on the device and not downloaded again.
- The still front picture (flat fallback map, Home recovery card) shows the same new figure: media/heatmap/front-v2.webp.
- Decision D-025.

## Library 1.2.9 owner feedback — dashboards and client Home (2026-12-21, released with PR 23)

- Personal records moved from Progress to History (coach: the client's Log tab), below the workout history. Same records, calculations, Timeline / By exercise views and date range.
- Card order: long-press a card header (or tap "Reorder cards" at the end of the page) to drag cards, or use the arrow buttons; Reset to default. Works on trainer Home, client Overview / Progress / Targets / Log, and Home / Progress Summary / Progress Targets / History in the client app and My Training. Saved on the device per account and per dashboard.
- The global search bars are gone from both apps, and the header is one row. Client search stays in Clients; exercise search stays in the Exercise Library, which now also finds exercises by their other names (only the global search did).
- New client Home: today's workout (assigned, next, late, rest day, week done, nothing planned, resume, complete), a light muscle recovery preview from the shared engine, weekly activity from completed workouts, quick actions. Recent workout, program link and the options menu left Home; they are in Training / History / Profile.
- Client app: new Profile tab (details, weekly goal, settings), replacing the menu button on Home.
- No change to calculations, stored workouts, sync, backup or the database. Decision D-024.

## Library 1.2.9 owner feedback — gestures rebuilt (2026-12-21, ready for review, not released)

- All touches now go through one recogniser: a touch gets one owner (swipe, pull down, scroll, 3D body, long-press drag, pinch) and keeps it until the finger lifts. Replaces three independent sets of listeners.
- Active workout: swiping works from everywhere (set numbers, reps and weight fields, Add set, Warm-up, Log set, Log all, rest timer, empty space). Left = next exercise, right = previous, down = close. The tap that would follow a swipe is swallowed, so a swipe cannot press a button or open a field.
- Main tabs: swiping works from everywhere, including header, tab bar, exercise rows, calendar and charts. The screen follows the finger, names the next tab, and springs back if released early or pulled back. Short quick flicks and curved thumb swipes count.
- Swipe down also closes dialogs (as Cancel) and the hold menu. Swipe right goes Back on inner screens.
- Changed on purpose: the iPhone home-screen app no longer treats the left/right screen edges as Back on main screens and in the workout. A right-thumb swipe that began at the edge used to close the workout instead of going to the next exercise.
- Charts: a quick swipe changes tab; press, then slide, reads values. Strips that scroll sideways keep scrolling. No tab swipes while the page is zoomed in.
- An exercise drag that the phone interrupts (call, notification) is now discarded; before, the half-finished move was saved.
- On by default for everyone (owner decision, 2026-12-21); Settings > Workout switches them off, and that choice is kept. No change to workout data, calculations, storage, sync or database.
- Tests: new gestures129_test (67, real touch input), 29 of its first 64 checks fail on the previous version (a few as knock-on failures); phase22_test expectations updated to the behaviour above (108, count unchanged). Not tested on a real iPhone.


## Library 1.2.9 update — true 3D heat-map character (2026-12-21)

- Muscles card: the character is now a real 3D model (the owner's `Trainer-Log-Running-Rig.glb`, neutral rest pose, textures, shorts and shoes kept). One-finger horizontal drag turns it a full 360 degrees and it stays at the angle where it stops; it stays centred and upright; the label reads Front, Right side, Rear or Left side. Recovery and Training volume colours are painted on the muscles of the mesh itself, so they stay attached at every angle; tap a muscle on the body to select it; Front / Rear buttons and pinch zoom unchanged.
- Phones: the 3D files download only when the map is first shown (model 601 KB, texture 122 KB, decoder 27 KB, all served from the app's own folder), rendering happens only when something changes, pixel ratio capped at 2, and GPU memory is released when the map leaves the screen.
- If WebGL or a file is unavailable the previous flat map is shown (no error). No change to recovery or volume calculations, stored data, sync or the database. Decision D-022.
- Files: index.html (patch `tools/lib129_hm3d_patch.py` + `tools/lib129_hm3d.js`), client/app.html (regenerated), new media/heatmap/body-v1.bin, body-v1.webp, meshopt_decoder.js; model build `tools/hm3d_build.mjs` + `tools/hm3d_rules.json`; tests `testkit/tests/hm3d129_test.py` (30) and heatmap129_test now runs on the 2D fallback.

## Library 1.2.9 hotfix — heat map character (2026-12-21)

- Muscles card front view: the flat vector body is replaced by a static front-facing render of the owner's anatomical character (rest pose of `Trainer-Log-Running-Rig.glb`, silver muscles, dark shorts and shoes), `media/heatmap/front-v1.webp` (600x960, 47 KB, transparent). Muscle regions refitted to the character and drawn over it (multiply, clipped to the silhouette); colours, tapping, selection, recovery/volume modes, rotation, zoom and Rear view unchanged (Rear is still the vector map). No 3D, animation, calculation, data or DB changes.
- Owner approved pushing straight to production without staging or regression. Targeted check run: heatmap129_test 35/0. Rollback: main 55371f8.

## Library 1.2.9 candidate — gestures (draft, not released)

- Muscles card (Progress): Recovery / Training volume switch. Recovery colours the body by estimated fatigue (grey no data, green low, yellow mild, orange recovering, red high) and tapping a muscle shows status, last trained, direct and indirect sets, trend, contributing exercises and recent workouts. Volume uses a blue scale with Workout, 7, 14 and 30 day periods (Month, 3 months, All, Custom kept) and names muscles with little or no work.
- Character viewer: swipe to rotate (simulated turntable of the built-in front/rear map; the character art is swappable), pinch to zoom, Front / Rear buttons. Rotating never changes tabs.
- Collapsed Muscle recovery card on the coach Workout tab and the client Training tab when no workout is in progress.
- Back from either screen edge in the iPhone home-screen app.

- Swipes (still off by default, Settings > Workout) are now decided while the finger moves, so they are no longer lost when Android cancels the touch to scroll; icons no longer block a swipe; no 0.8 s time limit; the whole client page counts except exercise rows, calendars and charts; in the logging sheet everything above the set rows swipes exercises; an open keyboard is closed first.
- Swipe down closes any sheet or pop-up (Workout summary, More, the logging sheet from its header), only when its content is scrolled to the top, never from set rows, fields, wheels or the rest timer.
- Swipe between Home, Clients and Calendar.
- One-thumb Back: swipe right on a client's first tab goes back to the client list. In the iPhone home-screen app (which has no system Back gesture) a swipe right from the left screen edge acts as Back (closes the top sheet first). Browsers and Android keep their own Back gestures.
- Tests: Phase 22 suite 106 checks, 0 failed; 9 of the new checks fail on 1.2.8 (the causes). Patch: `tools/lib129_swipe_patch.py`.

## Library 1.2.8 — released 2026-12-18

D1 exercise-name fixes and custom-exercise muscles; Phase 22A/B/C (docked rest timer, finish check, RIR wording, keep screen on, compact header, zoom, contrast, accessible tabs and dialogs, swipes off by default, phone Back); Phase 23 player, approved-only allowlist and optional offline cache with no clip enabled (animations held). No database change. Evidence: docs/1.2.8-integration/. Live smoke test not run before release (owner override).

## Library 1.2.8 — in development (not released)

### Phase 22C swipe gestures and phone Back (2026-12-18, PR from `claude/phase22-c` into `release/1.2.8`, stacked on 22B, ready for review)

- Swipe between client tabs and between exercises; **off by default** with a switch in Settings > Workout (device-only `pref.swipeOn`). Every swipe also has a button. Guards and zones: DECISIONS D-018.
- The phone's Back button acts as the app's Back (closes the top sheet or dialog, then goes back a screen), always on.
- Tests (release/1.2.8 + 22B + 22C, combined test kit): `python testkit/tests/run_all.py` 47 runs, 1,647 passed, 0 failed, all counts matched, 0 unmocked requests. Phase 22 suite default now `TL_P22=A,B,C`: 83 passed, 0 failed, 0 pending. Earlier runs found and fixed two problems: phone Back calling `history.back()` could leave the page (8 suites), and the Settings text said "client" in personal mode (pers2_test). Hashes index.html 9b92dad4…8871, client/app.html 4d2f337b…e561.

### Phase 22B layout and accessibility (2026-12-18, PR from `claude/phase22-b` into `release/1.2.8`, ready for review; on top of 22A, merged)

- Compact one-line client header (name, last session, options) on every client tab except Overview, which keeps the full profile card. Tapping it opens Overview.
- Pinch zoom allowed (no `maximum-scale`).
- Contrast: white-text buttons use the deeper red #d0404e→#c43846 (D-014.4); the RIR "2" button has dark text.
- No text under 12 px (33 CSS/inline sizes raised; chart axis labels unchanged).
- Bottom tabs are real buttons with `aria-current="page"`; set fields are named ("Set 2 reps", "Set 2 weight").
- Sheets are modal dialogs (role, name, focus moves in and returns to what opened them); close buttons are named.
- Error messages stay until dismissed with their ✕, and never block taps on the screen under them.
- Not in this PR: B2 extra short-screen header rules and B7 reorder (see D-017).
- Tests (on release/1.2.8 0cb6db2 + 22B, combined test kit): `python testkit/tests/run_all.py` 47 runs, 1,629 passed, 0 failed, every count matched, 0 unmocked requests; Phase 22 suite (TL_P22=A,B) 65 passed, 0 failed, Track C pending. Hashes index.html 3d9b1c7f…9d60, client/app.html 7f364f52…7b83.

### Phase 22A workout screen (2026-12-18, PR 11, merged into `release/1.2.8`)

Built from the approved prototype (ChatGPT-approved rev 2) on the released 1.2.7 files. Not published; ships only with the combined 1.2.8 release (D-013).
- Rest timer docked in the logging sheet under the sets, so the next set, the time, Skip and Log Set are visible together (checked at 390×844, 375×667, 320×568 and 844×390; landscape uses a right-hand column). A mini timer in the sheet's top bar shows the time and jumps to the controls. Outside the logging sheet the 1.2.7 floating bar is unchanged.
- Finish workout asks first when sets are left, including when only warm-up sets are done: Keep logging (default), Remove empty exercises (only exercises with no logged set, warm-ups included, or no sets at all), Finish anyway.
- The per-set question says RIR ("reps in reserve") and no longer carries its own off button; the switch stays in More and is also in a new Settings "Workout" group. Same `pref.rpeOff` key.
- Workout tab shows "x of y exercises · a of b sets".
- Keep screen on while the live workout is on screen (Screen Wake Lock, Settings switch, device-only `pref.wakeOff`; silently does nothing where unsupported).
- A background redraw no longer takes the field or keyboard away while a set value is being typed; it runs when the field is left, or at once if the open workout itself changed.
- Unchanged: sync code (84 `clg*`/`im*`/`sb*` definitions byte-identical to 1.2.7), stored data shapes, localStorage keys, backup/restore, calculations, the 1.2.7 rest wheels. Client app regenerated with `tests/build_client_app.py`.
- Tests: Phase 22 suite 58 checks, 0 failed (8 pending = Tracks B/C); full regression 41 runs, all pass except the 1.2.6 "Turn off RPE" prompt button check (changed by design; adapted copy `tests/phase22/lib126_test_p22.py` 37/0); `lib127_test` 51/0. Details in HANDOFF.md.

## Library 1.2.7 — released 2026-12-18

Status: released 2026-12-18. ChatGPT approved round 3 (commit 0cf2fb5); the owner authorized production without staging (D-012). App: PR #8 merged (8a3acf9), main serves the approved hashes. Database: migration run by the owner in the live project (owner's confirmation); postflight all checks true. Not deployed; no Supabase project changed. Evidence and details: `docs/1.2.7-review/LIBRARY_127_CHANGES.md`.
- Database (`sql/migrations/lib127_revision_guard.sql`, additive): integer revisions `rev`/`imported_rev` on `workout_logs`; strictly increasing `updated_at` (fixes the transaction-start race); coach-side direct updates of acknowledgement columns refused; new `mark_log_imported_rev`; legacy two-argument acknowledgement retired at release; every pre-1.2.7 acknowledgement marked unverified (`imported_rev 0`) for re-check. Rollback: `lib127_rollback.sql` (exact previous definitions and permission).
- Coach app: exact microsecond revision comparisons; acknowledgement by revision number with automatic fallback to the 1.2.6 function; re-check of pre-1.2.7 acknowledgements (unverifiable revisions go to "Updates needing review", never auto-applied); 1.2.5 "check again" entries processed again without silent discards; rest wheels save only during a real gesture on that wheel. Client app regenerated, no client-side behaviour change beyond the shared rest-wheel code.
- Round 3: the re-check saves and verifies each confirmed revision on the device before acknowledging it; the rollback restores every affected function's exact permissions.
- Compatibility: 1.2.5 and 1.2.6 app copies keep working; 1.2.4-or-older copies can no longer mark workouts received (they still save them locally).
- Round 1: PR #4 (merged as documentation only; no app file changed). Round 2: PR #7 (see HANDOFF.md), including an automated end-to-end run (`sql/e2e127/`, 44/44) of the real apps against real PostgREST: migration, old app copies, reconciliation, race, API security, rollback and re-apply.
- Not included: the custom-exercise muscle mapping fix (`mus()`) mentioned in the exercise audit; it is not part of this candidate.

## Unreleased — Library 1.2.8 exercise media (Phase 23A-C technical side)

- Exercise demonstrations from ChatGPT's original clip set can show on the exercise screen and library detail (tap "Play demonstration"), with posters in the How-To panel, picker, library and workout rows. Only clips approved by a coach and the owner (D-007) can ever show; none are approved yet, so the app looks exactly like 1.2.7.
- One clip at a time, muted, no autoplay by default; falls back to the poster, then the old picture, on any error. Optional offline copy of played clips (off by default). No stored data changes.
- Tested 2026-12-18 on Linux/Chromium with the real clips. Details: docs/PHASE_23BC_PLAYER_CACHE.md.

## Unreleased — Library 1.2.8 data (exercise D1)

- 17 logged exercise names point at the right library definition (for example split squat now shows the rear-foot-elevated (Bulgarian) split squat instead of a hamstring stretch; lateral cable raise shows a standing cable lateral raise). Only the name → definition table changes; no stored data, names, history or PRs change.
- 2026-12-17: owner confirmed split squat, cable bench press, assisted pull up (bands), clap push up; lateral cable raise corrected. Tested on the 1.2.7 candidate round 2: 1,530 passed, 0 failed. Ships after 1.2.7. Details: docs/LIBRARY_128_D1.md.

## Unreleased — Library 1.2.8 custom-exercise muscles

- Muscle chips, charts and the muscle map now count all muscles picked for a custom exercise (before, 8 of 13 choices were dropped, for example quads and hamstrings). Built-in exercises unchanged.
- Built 2026-12-17; tested on 1.2.7 candidate r2 + D1: 1,538 passed, 0 failed. Not published. Details: docs/LIBRARY_128_MUS.md.

## Library 1.2.6 — reviewed release candidate

From the supplied review package, `docs/LIBRARY_126_CHANGES.md`:
- Required revision-checked acknowledgement path; coach app does not call the old two-argument fallback.
- Safe pending state when the acknowledgement function is unavailable; idempotent import and retry handling.
- Rest timer off/on control and RPE preference controls.
- Exercise catalog (924 definitions), variation tracking and media reported unchanged from 1.2.5.
- Reported regression result: 1,473 checks across 41 runs, no failures; isolated PostgreSQL: 23 checks, no failures.
- Reported release limitations: real Supabase, Windows, real-device and GitHub deployment verification outstanding in the package.
- Subsequent review raised an additional synchronization finding; see PROJECT_STATUS.md.

Deployment: `main` serves the 1.2.6 files (hash-checked 2026-12-17). Release date not recorded.

## Changelog practice

For each accepted change, record date, version/phase, commit or PR, user-visible change, migration/compatibility effects, test evidence and release status. Keep unreleased changes distinct from deployed releases.
