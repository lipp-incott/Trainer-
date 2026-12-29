# 1.5.0 smart exercise search: how it works

Specification: SMART_SEARCH_SPEC.md (ChatGPT). Code: the block "1.5.0 exercise search" in index.html. Words and ranking numbers: tools/search/vocabulary.json, written into the app by `python tools/search/embed.py`, then `python testkit/tests/build_client_app.py`.

## Where it is used

| Search | Function | What it may offer (unchanged unless noted) | Spelling help |
|---|---|---|---|
| Add exercises, coach and client | `pkL` / `pkl` | logged names, catalog additions, standard names; client app also the built-in library | yes |
| Replace exercise | same picker, one tap | same | yes |
| Program builder | same picker (`pgPick`) | same | yes |
| Exercise Library, both apps | `libF` | same; the exercises that other names lead to can now also be found by their own name | yes |
| Strength progression | `strL` | only the chart series of the open client | yes |
| Program import, "Choose from library" | `piFindL` | `piLib`, as before | yes |
| Merge: destination | `emTargets` | as before | no, only real names |
| Merge: exercise to merge | `emSourceList` | recorded names, as before | no |

Not changed: automatic import matching (`piMatch`), duplicate suggestions (`rvBuild`), the approved clean-up list (`xcList`), picture matching (`lxSug`, `lxPick`, a list of suggestions for one name rather than a search), client search. `exKey` and all identity rules are untouched.

## Matching

1. Each exercise has a few searchable names: shown name, stored name, catalog and merge aliases, renames, the other names in the `XC` table, and name + each real variation.
2. Every word of the search has to be found in **one** of those names. Words may come in any order; an unfinished word matches the start of a word. "exercise", "with", "the" and similar are ignored.
3. Equipment is a word like any other. If a name does not mention equipment, the exercise's own equipment counts. A name that says "cable" is never a dumbbell match, and a variation that contradicts the active equipment filter does not match. With a text, the filter also keeps an exercise of other equipment when a **variation** of it names the filter's equipment: Cable + "reverse fly" lists Reverse Fly with its Cable variation, Cable + "machine reverse fly" does not. Without a text the filter lists exercises by their own equipment, as in 1.4.9.
4. Short words such as db, rdl, ham or cg match as whole words only, so "ham curl" does not find Hammer Curl.
5. Spelling: only a word the app does not know is corrected, to the nearest word. One letter for words of 4 or more letters, two from 8 letters if the search has another word. "rwo" is the one listed exception.

## Ranking

Tier first: 5 exact name, 4 same name written differently or approved other name, 3 every word found, 2 a word only begun, 1 spelling corrected. Inside a tier: how well the words match and how much of the name they cover. Only then favorites, times logged, name. In the Library and in Strength progression, A–Z orders each tier by name.

## Variations

If the words name exactly one variation of an exercise ("cg bench"), the row says "Variation: Close Grip". Selecting the row takes it over, Review shows it and it can be changed. Replace takes it with its single tap. Nothing is chosen for broad, unfinished or misspelled text.

Separate entries that the owner decided are variations (`vr` in the `XC` table, for example High Cable Row = Cable Row, High): in the picker and the Library the approved exercise leads. The separate entry is left out of the results while nobody logged it; a logged, own or favorite one stays, right after the exercise. If the approved exercise is not in the results (filter, archive), the separate entry stays too. This is only the order of results (`xsPar`): no record, name, ID, alias or merge changes, and Strength progression, import and merge lists show both as before. In the client app this concerns nine built-in entries: Low Row, High Cable Row, Low Bar Squat, Hb Squat, Squat Band, Single-Leg Leg Extension, and Seated and Standing Dumbbell Press, Standing Dumbbell Shoulder Press. The coach app offers none of them unlogged.

## Any name is safe

Tables that are read with an exercise name or a typed word have no inherited properties (`bare`), and account settings are read with `ownV` (own properties only). So names such as "Constructor Curl", "toString" or "__proto__" are plain words in every search. The same fault existed before 1.5.0 for exercises named exactly "constructor", "toString" or "valueOf", in the muscle, equipment and Library look-ups; it is corrected with it. Not changed: the merge writer and the training-volume totals, which still use ordinary tables; they were not part of this review.

## Visible changes in the picker

- With a text the results are one list under "Best matches". Favorites and category headings return when the field is empty.
- The two "Add as a new exercise" rows are left out when the text already is a name, another name or a variation.
- Built-in exercises that read the same ("Pull Up", "Pullup", "Pullups") show once in search results while nobody logged them. Logged, own and favorite names always stay.

## Differences from the specification

- "reverse grip" is not treated as "underhand", because it means the opposite for curls.
- An unknown word may be corrected to an equipment word ("cabel" to cable). A known equipment word is never changed.
- `db row` in the coach app never lists unlogged exercises of the built-in library, because the coach's picker never offered those. Dumbbell Incline Row is offered.

## Known limits

- Letters inside a word no longer match: "ring" does not list Hamstring Stretch and "chin" does not list machines, but "head" does not list Overhead Press either. Compared with 1.4.9 over every single word of the exercise names (101 words coach, 471 client), these mid-word matches are the only results that went away.
- Muscle names are not searched ("back" does not list rows); the muscle filter does that.
- The Library list does not show which variation was found.
- The import search does not preselect a variation; the choice below the match does.
- A deleted custom exercise was still offered in the client app until restart. That is corrected here (`lxLive`), because the specification asks for it.
- Not tested: a real iPhone, the owner's account, live Supabase, Windows.

## Rollback

Revert the merge commit, or publish main caa374e (1.4.9). No SQL and no stored data to undo.
