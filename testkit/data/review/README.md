# Trainer Log catalog review — working handoff

This package is for review and integration planning. It is not a migration, production catalog or release. No app files, GitHub data, Supabase rows or historical records were changed.

## Contents
- catalog-review.json: 906 source entries (876 from the Phase 21.2 LX array and 30 from the supplied proposal), preserved in snapshot order. Includes tentative movement family and tracking classification, proposed display names, cross-reference groups, original coaching drafts for priority entries, retained original source instructions, and selected suggested metadata corrections. IDs beginning tl-review are staging IDs only. The original source metadata is retained even when questionable.
- catalog-review.csv: filterable flat inventory. This is a CSV, not a production spreadsheet.
- legacy-name-review.json: 181 mapped app keys; previous decisions retained, no rewrites; these are the union of app mapping keys and not a verified live log count.
- duplicate-review.json: 26 manually screened clusters. Alias recommended means strong candidate for a shared exercise definition, not authorization to rewrite workouts. Conditional overlap needs specific geometry review. Keep separate means retain meaningful variants.
- gap-candidates.json: 32 candidate additions/clarifications; not approved unique exercises. Several already exist as legacy app labels but lack accurate demonstrations; verify before adding.
- media-spec.md: art/animation standards, pipeline, asset contract and quality gates.
- source-notes.md: provenance, source boundaries and verification limitations.
- audit_stage2.py and original input JSON: reproducibility.
- review-diagnostics.json: validation counts.

## Integration notes for Claude
Review against the latest Trainer- repo. Use staging_id only as an export key until actual permanent ID assignment. Preserve the legacy string records and all user preferences. Keep aliases distinct from variations. Use a compatibility resolver across trainer/client entry points. A legacy string mapping must not be inferred solely from a shared photo or instruction. Coach and generated client share one catalog. Separate optional media serving from workout logging. Do not replace any correctly working source media until original replacements are validated. Test history, stats, templates, client publishing, offline import, sync, build regeneration, and rollback. Preserve explicit owner-approved legacy decisions, even where marked for coaching re-review.

## Editorial status
- original_draft_review: original coaching drafts are working copy. Some use common instruction templates across close exercise variants. Their animation notes explicitly require variant-specific equipment/pose and final review. No instructional content in this package is marked release-ready.
- source_reference_only: existing text is retained as reference; no claim of rewritten or verified instruction.
- original_draft_needs_variant_revision: requires a closer exercise-specific review.

The movement family and tracking classification of each row are initial suggestions derived from source names/metadata with manual corrections, not exhaustive biomechanical verification. All 906 entries are still kept; no deletion or automatic merge occurred.
