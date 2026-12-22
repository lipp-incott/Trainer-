# Import engine 0.1.0 — verification

15/15 automated tests passed, including actual XLSX ZIP extraction and formula cache reading using Node 24 native decompression with a test-only Python XML DOM adapter.

Private owner-provided workbook (not included; not copied to public fixtures):
- 16 weeks / 48 scheduled workouts / 243 scheduled prescriptions
- 98 of 98 percentage loads equal workbook cached values
- 1 optional workout, 5 included exercise prescriptions; explicit omit skipped
- 3 logged performance cells ignored, 1 explicitly omitted exercise ignored
- 0 interpreter errors; 3 incomplete date warnings, calendar dates not inferred

Synthetic fixtures cover multiple weeks, flat CSV, week-named sheets, quoted/multiline CSV, malformed/unsupported files, range and per-side prescriptions, RIR, grouping, invalid sets/loads, missing references, unsupported formula, discrepancy warning, kg rejection, duplicate week, missing exercise and nonmutating recalculation preview.

Limitations: browser executable unavailable in development environment. This is not a claim of successful iOS Safari testing. Browser smoke page included; Claude must perform native browser and app integration tests. No exercise matching, database changes, publication or completed-workout guard integration tested here. The recalculation helper is a preview only; app owns eligibility and application.
