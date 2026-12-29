# Trainer Log 1.5.0 — Smart Search: vocabulary and owner acceptance specification

Prepared by ChatGPT for Claude, 2026-12-28. Source audit: main caa374ef9b89b645f340c19d7c1a88d87e3194db (1.4.9). This is a search-only design/test contract, not a naming migration or a new UI design. The implementation and runtime testing belong to the 1.5.0 development PR. No user account data was accessed.

## 1. Baseline findings

- `index.html` lines 2193–2199: `pkL` primarily matches contiguous text, existing aliases, or variation matches. `pkl` sorts by usage and groups favorites/workout intent before other rows; this can hide better matches. `pkL` is also used for filters. The picker offers an add-new row even for some shorthand queries.
- Lines 2589–2593: `libAl/libF` use substring/alias/variation matching with favorites and existing sort modes; unlogged alias targets need special care.
- Lines 2070–2074 and 4245–4249: strength selector and manual program-import selector have their own token matching. Strength must remain limited to the selected client's existing chart series.
- Lines 2775, 2916–2922, 2928–2992, 3047–3054: `exKey` is also used in identity resolution; existing EXCAT, EXAL, XC, catalog display names, custom variations, account aliases/merges and retirement rules are authoritative. Do not broaden `exKey` identity rules just to implement discovery.
- Source catalog ID `fedb:dumbbell-incline-row` has definition name **Dumbbell Incline Row**, display name **Incline Dumbbell Row**, dumbbell equipment, and existing aliases **Chest-Supported Dumbbell Row / Chest Supported Dumbbell Row**. Match all of these without renaming it. XC maps **Dumbbell Row** to **Single Arm Dumbbell Row**, a different exercise. An exact existing alias must not suppress other relevant items for a broad discovery query.
- The 1.4.7 source explicitly keeps Lat Pulldown Machine distinct from Lat Pulldown. Keep Standing Cable Row, Vertical Leg Press, Kneeling Dumbbell Shoulder Press and SSB Front Squat distinct too. Some older catalog aliases have later owner decisions or account-specific names: defer to live resolution, not the old media snapshot.
- `testkit/tests/search149_test.py` checks the 1.4.9 picker UI on both apps; preserve it. Existing report is `docs/1.4.9-search/gate.txt`. Use `testkit/tests/build_client_app.py` to regenerate client/app.html. Update expected test counts honestly, not to mask failures.

## 2. Search input vocabulary (discovery only)

Match whole tokens or explicit multi-word phrases, case-insensitively. Normalize punctuation (including hyphen/dash, curly apostrophe, slash), Unicode accents, whitespace and simple plurals. Never mutate stored names or IDs. The following expansions are proposed v1 defaults; they are search terms, not database aliases.

| Query token or phrase | Search interpretation | Scope / guardrail |
|---|---|---|
| db, dbs | dumbbell | equipment constraint |
| bb | barbell | equipment constraint |
| kb, kbs | kettlebell | equipment constraint |
| bw, body weight | bodyweight | equipment constraint; don't infer from unrelated names |
| rdl, rdls | romanian deadlift | compound; do not make generic deadlift a full hit |
| dl | deadlift | broad movement, not a particular variant |
| ohp | overhead press | broad; shoulder press candidates may rank as related, do not force barbell |
| ssb, safety squat bar, safety bar | ssb / safety squat bar | equipment; SSB squat and SSB front squat distinct when eligible |
| cg, close-grip | close grip | modifier; only within movement context |
| wg, wide-grip | wide grip | modifier |
| ng, neutral-grip | neutral grip | modifier |
| sa, single-arm, one-arm, 1-arm | single arm | contextual: require other meaningful exercise tokens for SA |
| sl, single-leg, one-leg, 1-leg | single leg | contextual: require other meaningful exercise tokens for SL |
| rfess, rear-foot elevated split squat | rear foot elevated split squat / Bulgarian split squat | resolve available canonical/account representation; never force migration |
| ghr | glute ham raise | preserve GHD vs natural/nordic movement distinction |
| ghd | glute ham developer | equipment, not synonym for GHR or every back extension |
| trx, suspension trainer | TRX / suspension | contextual; existing TRX Row alias authoritative |
| ez bar, ez-bar | EZ bar | equipment; do not expand EZ to easy |
| hex bar, trap bar | trap bar | equipment; not a straight-bar deadlift |
| med ball, mb (with exercise context) | medicine ball | equipment; not a generic ball automatically |
| tbar, t-bar | t bar | movement/equipment phrase |
| lat pull down, lat pull-down, lat pulldown | lat pulldown | phrase equivalence, not lat pullover |
| pullup, pull-ups, pushup, chinup, situp | pull up, push up, chin up, sit up | distinct movements |
| delt, delts | deltoid | name/alias context, not blanket muscle matching |
| tri, tricep, triceps | triceps | movement context; not all compound presses |
| bi, bicep, biceps | biceps | movement context; not all rows |
| ham, hams, hamstring | hamstring | use on curl/other specific movement queries, not all leg exercises |
| rear delt fly, reverse flye, reverse fly | reverse fly | current aliases and equipment-specific variations |
| pec deck | machine chest fly / butterfly | resolve actual active catalog name; avoid rear delt fly |
| ab roller, ab wheel rollout | ab wheel | existing XC alias |
| lawn mower, lawnmower | single arm dumbbell row | existing XC alias |
| chest-supported db row | dumbbell incline row | existing EXCAT alias; without DB, chest-supported row is broad and ambiguous |
| underhand, supinated / overhand, pronated | corresponding grip | only when catalog/variation supports it; no inferred grip |
| pause, paused / tempo | existing matching variation | not interchangeable |
| incline, decline, flat, seated, standing, kneeling, high, low, front, rear | literal modifiers | don't drop or equate them |

Do not add speculative exact synonyms for distinct exercises, e.g. RDL vs conventional deadlift; lat pulldown vs straight-arm pulldown; push press vs shoulder press; machine vs cable row; adductor vs abductor; single-leg leg press vs single-arm anything. Generic terms (press, curl, raise, row, extension) are movement words, not permission to ignore explicit constraints.

## 3. Matching and ranking contract

1. Build eligible candidate identities per surface first; index canonical/stored name, display name, valid aliases targeting that identity, equipment metadata, and **each** real parent+variation phrase. Include user-created exercises and variations, unlogged discoverable catalog/alias targets, and valid account names. Do not expand the eligible pool to all retired or hidden names. Keep historical/merge-source eligibility separate.
2. Tokenize and expand recognized query vocabulary; retain raw query for literal preference. Within a qualifying candidate, all substantive query words must match in a compatible name/alias/variation representation. Prefer exact token coverage to prefixes. Support order independence, partial last token, hyphen/spacing alternatives and controlled plural normalization. Do not stitch contradictory modifiers across different variants or indiscriminately match against a muscle/description blob.
3. Relevance tiers (higher wins): literal exact name/display; exact normalized name/approved alias/real variation; complete term coverage (including legitimate abbreviation, equipment and word order matching); token-prefix matches; tightly bounded typo matches. Within a tier prefer specific query coverage, fewer extraneous terms and stronger field evidence. Usage/favorite, explicit selected sort and stable display-name/identity tie-breaks must not bury stronger result tiers. Empty query preserves the old browsing order; when a text query is active, ensure high-ranked matches actually appear first in the rendered picker, rather than behind favorite/category groups. Keep 1.4.9 controls; a compact relevance-ordered search list or a relevant-results section is acceptable.
4. Equipment is a constraint if explicitly queried. Explicit movement terms (row, press, curl, etc.) are constraints too. Infer equipment only from reliable definition/name/real variation metadata. A match against an actual dumbbell variation of a generic parent may qualify; machine-only/cable-only parents do not qualify for DB unless they truly have that variation. Likewise equipment filter and matched variation must agree; no unrelated variant results due to parent-level union.
5. Fuzzy suggestions: apply per term, not whole-query similarity. No fuzziness for recognized short abbreviations, equipment tokens, or tokens <=3 characters. Use Damerau-Levenshtein or equivalent conservative bound: one edit for length 4–7, at most two for >=8 if corroborated by other terms. Never fuzzy-substitute one valid distinct movement/equipment/modifier for another (not abduct/adduct, row/rot, etc.). No unrelated filler on no match. Cap work and cache indexed terms; cap input length safely, not by throwing or dropping meaningful terms in typical queries.
6. When explicit variation terms uniquely identify a valid variation, expose that match on the parent and carry the real variation ID into the existing picker/review path (with ability to change/confirm). No new parent rows, no synthetic variants, no defaulting a broad query to an arbitrary variation. If multiple variations match, leave choice to user. Searching must not mutate selection, stored data, preferences or exercise IDs; selecting/confirming a variation can use the existing legitimate write path. Clearing search should not clear the selection or leave stale defaults.
7. Suppress redundant create-new suggestions when a query is an exact normalized existing name, known synonym, or clearly identified existing variation. For broad or ambiguous queries, existing results come first; retain intentional custom-exercise creation and confirmation. Do not use a fuzzy query to auto-create, auto-merge, auto-import or silently replace an exercise.
8. Search offline, no API calls. Validate caches after custom create/edit/delete, alias changes, archive/unarchive, consolidation/undo or workout changes; no stale cross-account index. Do not use stored exercise-ID as sole dedupe if two independently logged records legitimately exist before a confirmed merge. Reuse the existing account identity resolution and dedup only equivalent discovery entries.

## 4. Acceptance suite (must be implemented in both apps)

Assertions are on resolved exercise/variation identities, not just display strings. Seed named eligible candidates with realistic different log counts, including zero logs and high-usage unrelated favorites. Where several active names exist, assert existing resolver identity rather than forcing a migration. Fixtures with specific named custom candidates must not insert them into real catalog data.

| ID | Query | Required result / behavior |
|---|---|---|
| Q01 | db row | fedb:dumbbell-incline-row in first 5 visible eligible results; Single Arm Dumbbell Row also present; no machine-only, cable-only or barbell-only row |
| Q02 | DB ROW with trailing spaces | same ranks/identities as Q01 |
| Q03 | dumbbell row | same result set as Q01; don't suppress incline because of exact single-arm alias |
| Q04 | row dumbbell | same relevant set as Q01 |
| Q05 | incl db row | incline dumbbell row first among seeded row candidates |
| Q06 | db incline row | incline dumbbell row first |
| Q07 | incline row dumbbell | incline dumbbell row first |
| Q08 | Dumbbell Incline Row | target first |
| Q09 | Incline Dumbbell Row | target first |
| Q10 | chest-supported db row | target first, without machine row |
| Q11 | dumbell incline row | target first, misspelling accommodated |
| Q12 | db inclne row | target first |
| Q13 | db rwo | target and other eligible DB rows returned; implement precise common transposition alias/correction for rwo if general short-token fuzzy is disabled; never fuzzy all 3-letter words |
| Q14 | single arm db row | single-arm dumbbell row first; don't assume generic incline row is single arm |
| Q15 | cable row | relevant cable rows, not dumbbell-only rows |
| Q16 | bb row | barbell rows; no dumbbell incline row |
| Q17 | rdl | Romanian Deadlift and relevant RDL variants, not generic conventional deadlift |
| Q18 | db rdl | dumbbell Romanian Deadlift; no barbell-only RDL |
| Q19 | trap bar dl | Trap Bar Deadlift |
| Q20 | hex bar deadlift | same trap bar identity where eligible |
| Q21 | cg bench | Bench Press, existing Close Grip variation ID (close-grip) |
| Q22 | paused bench | Bench Press, Paused variation ID (paused) |
| Q23 | wide grip bench | Bench Press, existing Wide Grip variation |
| Q24 | ssb squat | SSB Squat before front squat |
| Q25 | ssb front squat | SSB Front Squat, not collapsed into SSB Squat |
| Q26 | lat pull | eligible lat pulldown movement(s); don't treat pull as pullover |
| Q27 | underhand lat pulldown | Lat Pulldown with actual underhand variation; if machine also eligible, preserve separate identity |
| Q28 | lat pulldown machine | Lat Pulldown Machine above normal Lat Pulldown; distinct IDs |
| Q29 | high cable row | Cable Row, existing high variation |
| Q30 | sl leg press | Leg Press with single-leg variation where configured; no fabricated ID |
| Q31 | rfess | existing Bulgarian/split-squat identity or actual alias target; do not merge/rename |
| Q32 | ab roller | existing Ab Wheel identity |
| Q33 | lawn mower | Single Arm Dumbbell Row |
| Q34 | ham curl | eligible hamstring curl forms; seated and lying where available; no biceps curls |
| Q35 | pec deck | active chest fly/Butterfly target; no rear delt fly unless explicitly queried |
| Q36 | db lat raise | eligible dumbbell lateral raise (including real DB variation); not machine-only/cable-only |
| Q37 | adductor hold | Adductor Machine, isometric-hold variation; no abductor machine |
| Q38 | abductor hold | Abductor Machine, isometric-hold variation; no adductor machine |
| Q39 | captains chair knee raise | existing Captain's Chair Leg Raise and bent-knees variation |
| Q40 | captains chair | eligible parent; no automatic variation selection |
| Q41 | overhead press | overhead press candidate(s); push press not treated as an exact synonym |
| Q42 | ohp | overhead press candidate(s); don't force equipment |
| Q43 | standing cable row | distinct standing cable row where eligible; no forced merge into Cable Row |
| Q44 | kneeling db shoulder press | exact distinct target, not inferred seated/standing |
| Q45 | zzqvx nonsense | no fabricated existing matches; explicit create-new may remain |
| Q46 | db machine row | no equipment-incompatible false positives; reconcile only actual eligible representation, otherwise no results |
| Q47 | blank / whitespace | existing browse behavior, no arbitrary new ranking |
| Q48 | 1-arm DB row | same contextual intent as Q14 |
| Q49 | custom name with accented character and en dash | matches normalized spelling without changing stored custom name |
| Q50 | foo bar (created custom exercise) | exact custom name found; archive/delete invalidates discovery cache appropriately |

Q13 is a deliberate finite shorthand exception; it must not become universal fuzzy matching for three-letter words. For Q26, Q34, Q36, Q41, Q42 and Q46, assert compatible movement/equipment qualifiers against seeded fixtures plus real catalog, not blanket text-only negative tests. Where an exercise is not eligible on a given surface, assert exclusion, not fabrication. For Q21–30 and Q37–39, test selected actual variation ID and stored workout payload after explicit confirmation; do not change old logs.

### Integration / safety gate

- Q01–Q12 on a clean account with zero target logs (library and add/replace/program pickers) **and** historical account fixture; target is a known discoverable EXCAT alias target. Exercise row actually visible, not just internal search result.
- Verify query ranking before favorite/log usage with high-usage irrelevant and lower-relevance candidates; keep empty-query browse and explicit filter behavior. Verify no result duplication; archive/hidden/retired items remain absent where disallowed.
- Category, muscle and equipment filters combine with search; selection and active filter chips stay stable; keyboard dismissal, replacement one-tap and multi-select Add/Review remain functional. Search/clear/filter changes must not drop selected items or rewrite their variations.
- Variations: real custom variations, ambiguous query with multiple matches, repeated search/clear, variant incompatible with active equipment filter, parent + variant labels, user changes suggested variation, existing saved variations untouched.
- Strength progression must only return existing chart series for selected client; wrong-client and unlogged exercises excluded. Chart series keys unchanged.
- Manual program import search may use smart suggestions, but existing automatic matching, ambiguity handling (including unqualified chest-supported row), and import payload untouched. Test program import contract and manual selection review.
- Merge-source historical eligibility and merge-target identity restrictions unchanged; smart discovery suggestions never write merge or catalog mappings. No ambiguous matches silently accepted.
- Read-only search proof: compare stable serialized data/preferences, exercise identities, logs, historical PRs, program references, and network/write counters before/after a search sequence. Only explicit real user actions may write. Avoid adding persisted search indexes.
- Cache invalidation: custom edit/create/delete, custom variant changes, alias/merge/undo, archive/unarchive, active account changes and newly logged exercise. No hidden/retired resurrection or stale target.
- Performance target (proposed, not measured): warm local matching/ranking p95 <=50 ms on realistic eligible dataset; measure p50/p95, cold index build, and visible results after keystrokes. Test rapid typing, long strings, punctuation and backspacing; no UI freeze. Report browser/device/dataset count; real iPhone keyboard/gesture verification remains owner smoke test.
- Run all existing regression suites including search149_test, libvar143, data safety, program import and catalog consolidation, plus new focused tests. Report baseline and new test counts, failures, and exact commit SHA. No unrelated UI redesign, storage changes or SQL. No main merge or deployment before owner review.

## 5. Handoff and review

Claude: implement from current main and incorporate this specification; use existing canonical identity resolution for conflicts, report any vocabulary deviations with evidence, and submit PR with actual test and performance results. ChatGPT: independently compare diff to this contract, verify Q01–Q12 and variation/safety findings, and provide release recommendation. Owner: approve final release and real-phone usability. This document records proposed search thresholds and QA requirements; it is not evidence that implementation or testing has already occurred.
