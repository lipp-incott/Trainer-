# 1.6.0: the owner's review

A page of its own, private to the owner. It is not part of the app and does not change it. Source: `tools/demo3d/review/`.

- **Movement:** the figure, the thumbnail, Correct form and Incorrect form. Approve, Correct it (with a note) or Reject. Correct form and every mistake are decided separately. Incorrect form plays all mistakes once by itself; a mistake can only be judged after it was watched for one whole repetition.
- **List:** all movements with search and filters (to review, watched, reviewed, corrections, rejected, doubtful). Batch approval takes only movements whose correct form was watched, and only their mistakes that were watched. Doubtful movements and open questions are never in a batch.
- **Short list:** the movements that need the owner's eye come first, with the reason (`look` in `flags.json`). Claude looked at all movements in three poses, ran TalktoFit's geometry checks (body in equipment, floor, feet) and measured the knees; the others are not on the list. 18 mistakes are marked as hard to tell from the correct form and are never in a batch. Not a coach's judgment, and nothing is approved by it.
- **Pictures:** the new thumbnails, 12 on a page. Tap the wrong ones, approve the others.
- **Other names:** where a name of the merge table was never confirmed (for example Back Squat for Squat), the page asks. Not tapped means no 3D for that name.
- Decisions are saved online for the owner only, and on the device until they have arrived. Opened again, the page continues at the first open movement.
- **Doubtful** (form check by Claude, who is not a coach): texts in `flags.json`. They are hints, not decisions. The six doubtful movements of 2026-12-31 were corrected or taken out (D-053).

## The short page
`build.py OUTDIR --small FILE` makes a page with only what is still open: `{"title", "movements", "questions": {motion: {k, question, why, answers}}}`. No tabs, a count of what is left. `k` = `name|My Press` asks about a single other name; "Yes" confirms it.

## Approved without watching (D-053)
On 2026-12-31 the owner approved 190 movements on Claude's check. `review/checked.json` holds them with the state they were in and the owner's words; At 19:03 UTC the owner approved the Squat, and with it, as the page said, the other 11 squats (`more`). `apply.py --checked` takes them over: correct form only, no mistake, nothing that changed since or is doubtful.

## From the decisions to the app
1. Save the documents of the collection `reviews` as a file.
2. `python3 tools/demo3d/review/apply.py decisions.json --dry`, read the list, then without `--dry`. It takes only what was watched and approved, on exactly the state of files, words, ids and names that was shown; everything else is listed with its reason.
3. `tools/demo3d/embed.py`, `testkit/tests/build_client_app.py`, `tools/demo3d/review_doc.py`, tests. The checks compare the app with `approvals.json`; the number in demo3d160 F2 changes.
4. Rebuild the page: `python3 tools/demo3d/review/build.py OUTDIR [--order PRIVATE_LIST]`. Decided movements stay decided; a movement that changed is open again.
