# First Phase 23 batch — release handoff

Date: 2026-12-17 PT. Branch phase23/original-exercise-media from release/1.2.8 @ 434b58aa310c6f90e75f11a9af54cd0fbfb353d9. Status: review-ready initial collection, NOT Phase 23 complete. D-007 still pending owner approval. No main, application, data or sync change.

All 52 binary blob SHAs matched their locally computed Git object SHA-1 at upload. 26 MP4s and 26 posters; exact file SHA-256s and validation results in qc-results.json and manifest. 20 producer QC-pass candidates, 6 held, 898 pending. Actual source and client/app.html baseline catalogs identical (LX + EXCAT; client blob a67df87b55e0e0aaf8106b4b0fea1520460c1aa4).

Additional legacy audit: all nine ex/p0.json through ex/p8.json packs read and parsed, 1,746 nonempty pose entries out of 1,752 expected (873 complete pairs). Six missing frames belong to Kettlebell Halo, Kettlebell Halo with Overhead Extension, and Kettlebell Overhead Triceps Extension. Prioritize these for original production and ensure fallback immediately; do not use a lookalike. GM contains 141 mapped names and 111 unique icon references; icon bytes and license provenance not separately validated. No legacy imagery used in new assets. Audit evidence is in legacy-media-audit.json.

Claude Thread 3: see INTEGRATION.md. Keep candidate playback disabled unless D-007 owner approval and final exact exercise mapping checks passed; do not expose review-only clips. All production gaps are tracked. Next batch should begin with higher-frequency missing movements and those missing legacy frames, then complex weightlifting and mobility. Physical mobile-device or automated mobile browser playback and app regression not yet verified. Browser attempt failed due unavailable executable; ffmpeg local decode passed.
