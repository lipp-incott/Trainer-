# Trainer Log Program Import Engine — 0.1.0
Contract: `tl-program-import/1` (Claude handoff with agreed additive fields).
This package is standalone. No app files or production database were changed.

## Integration
Copy this directory into `tools/program-import/`. Modules are native ES modules. Node 24+ and Python 3 are used for offline tests only; the app runtime has no dependencies, does not upload files, and performs no network requests. The browser uses native DOMParser, File, Blob and DecompressionStream('deflate-raw'); feature-test on target Safari/iOS. If unsupported, show a clear error and offer CSV or select a vetted local XLSX reader. Do not silently fall back to uploading workbook data.

```js
const {readProgramFile} = await import('./tools/program-import/reader.js');
const {interpretProgram, previewReferenceChange} = await import('./tools/program-import/engine.js');
try {
  const grid = await readProgramFile(file);
  const draft = interpretProgram(grid);
  // Validate independently, match exercises, show preview. No persistence here.
} catch (error) {
  // Display safe error text (textContent); do not store partial results.
}
```

### Contract details
- `source` identifies original workbook and sheets; retain privately, not in logs or public fixtures.
- `program.notes` includes workbook-wide guidance. Display in the review and preserve with the program.
- `weeks[].days[].rows` are **exact** week prescriptions, not a repeating template with phase multipliers. Do not scale those numbers again.
- `optionalDays` is a separate list. Default excluded; require coach selection and review eligible weeks. Recovery-week restrictions can be written in program notes; do not assume the optional session belongs to all weeks.
- `dateRaw` is original date text; `date` intentionally null. Do not auto-schedule from incomplete dates; prompt for start date and schedule, preserving day labels.
- `prescriptionRaw` preserves original prescription, including “Build to”. `reps.text` plus `perSide` and `unit` must be mapped without losing intent.
- `name.raw` is original text; `name.base` removes recognized set-role suffixes only. Preserve variation words. App resolves matching and records canonical name plus supported variation; do not collapse meaningful unrepresented variations into incorrect records.
- `load`: kind percent, fixed, range, bodyweight, select, none. Percent additionally stores `pct` (fraction), `ref` (key), `refValue`, `round`, `value`, `unit`, `cached`. Preserve all structured metadata through assignment, publication, resizing and duplication. Other load kinds must not become zero or default weights.
- `effort` holds RPE/RIR semantics, with bounds; rest bounds are seconds. Map full ranges and optional/top/back-off status into app fields or explicit visible instructions where no structured support exists.
- `raw` preserves original target value/formula, effort and rest; `src` identifies the originating row. Dates, actual results and omitted exercises are not prescribed targets.
- All `issues.level=error` block saving; warnings require review. If no recognized workouts, do not create an empty program. Treat all spreadsheet contents as untrusted and render safely. The application must independently validate IDs, refs, units, workout limits, all field types/values, exercise resolution and optional selections before transactional save.

### Reference changes — owner preference
Do not treat the imported weight as permanently fixed. At import, store the initial calculated weight AND the formula metadata. Use explicit coach-driven recalculation for future, unstarted workouts only:
```js
const preview = previewReferenceChange(importDraft, referenceKey, newReferenceValue);
// preview.changes = [{week, day, rowId, previous, value, refValue}, ...]
```
This pure preview returns every affected row, including past and optional rows. The app MUST filter to the coach-selected future, unstarted workouts using actual assignment state and stable remapped IDs; never mutate completed/logged/in-progress workouts. Exclude optional rows not selected. Show old/new values and affected dates, confirm, snapshot, update only eligible rows and their reference metadata, then publish explicitly. Do not automatically recalculate on changing a tested max or client profile. Reconcile historical per-row reference snapshots with the new reference value; don't reinterpret historical targets. For new templates without logs, coach may choose all rows. No persistence is implemented here.

## Supported patterns and limits
- Sectioned workbook with Week headers, weekday/day headers, repeated column headers; reference guidance tab; optional fourth-day section.
- Flat CSV/table with Week, Day, Exercise, Sets, Reps and optional target, RPE/RIR, rest, notes, group fields.
- Named Week N worksheets; explicit columns for combined sets × reps or separate sets/reps. Other formats may need mapping/adapter. No AI model or universal layout inference.
- Explicit lb targets, percentage reference cells and narrowly recognized ROUND(ref * same-row percent / increment,0) * increment formulas. No formula execution, external links, macros, Excel calculation engine or support for arbitrary formulas; unresolved formula errors require a manual mapping. Cached load discrepancies warn.
- XLSX normal ZIP stored/deflate entries; limits 20 MB compressed, 24 MB per expanded entry, 64 MB aggregate declared bytes, 200k cells, 128 worksheets. No encrypted or multi-disk ZIP. CSV UTF-8 comma-delimited, quoted fields supported; no legacy XLS or other delimiters.
- Percentage numbers are fractions (0.75) or explicit “75%”. Bare 75 is rejected, not guessed. Only lb accepted by current app; kg detection blocks, not silently converts.
- No actual workout history migration. No autonomous exercise matching. No generalized variable-week dates or all phase taxonomies. UI must provide manual review and unsupported-layout handling.
- File reader tested with ZIP/DecompressionStream in Node and a test-only XML DOM adapter. Real browser compatibility still needs testing.

## Tests
```sh
node --test test/*.test.js
```
Test fixtures are invented, not anonymized copies of a client's plan. They contain no client name, actual reference lifts, or performance data. `test/make_fixture.py` regenerates the synthetic OOXML fixture.
For browser smoke test, serve this folder locally and open `test/browser-smoke.html`, select synthetic.xlsx. Expected 2 weeks, 2 days, 3 scheduled rows, 1 percentage-based load, no errors. Then privately test the real owner-provided workbook; never commit it, its grid, full parsed JSON or client numbers.

## Claude release gates
1. Run module and existing tests; load modules correctly in coach deployment; do not edit generated client app by hand.
2. On current iOS Safari and desktop, test real workbook locally, including cancelled/corrupt uploads.
3. Validate preview and ensure no save before explicit confirmation; safe escape text; preserve notes, ranges, optional and role semantics.
4. Implement exact week storage (`blk.wd`) with correct identity preservation/remapping and no default fallback to repeating rows for explicitly empty weeks/days. Verify save/duplicate/assign/resize/publish, clients and logs.
5. Demonstrate percentage metadata survives same paths. Demonstrate explicit future-only reference change with completed and in-progress sessions unchanged.
6. If app cannot represent variation/optional/range/role exactly, expose an explicit coach decision, not silent conversion.
7. No deployment until owner review.
