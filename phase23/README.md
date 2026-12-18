# Trainer Log Phase 23 — original animation production • batch 9

## Start here
- [Standards](docs/STANDARDS.md)
- [QC and coverage](docs/QUALITY_AND_COVERAGE.md)
- [Mobile performance](docs/MOBILE_PERFORMANCE.md)
- [Integration handoff for Claude Thread 3](docs/INTEGRATION.md)
- [Candidate manifest](media-manifest.json)
- [Full production tracker](production-tracker.json)
- [Per-clip QC](docs/qc-results.json)
- [Playback gallery](review.html) — serve locally via HTTP from repository root; do not integrate into the app.
- [Batch 1 generator](render.py), [batch 2 generator](render_batch2.py), [cumulative validation](verify_batch2.py).
- [Batch 9 report](docs/BATCH_9_REPORT.md); decoded contact sheets [1](docs/batch9-contact-1.jpg), [2](docs/batch9-contact-2.jpg), [3](docs/batch9-contact-3.jpg), [rig geometry evidence](docs/batch9-rig-checks.json).
- [Batch 9 generator](render_batch9.py), [cumulative validation](verify_batch9.py).
- [Review-only exercise label reconciliation](docs/ALIAS_REVIEW_QUEUE.md) and [structured suggestions](docs/alias-review-candidates.json).
- [Batch 8 report](docs/BATCH_8_REPORT.md); decoded contact sheets [1](docs/batch8-contact-1.jpg), [2](docs/batch8-contact-2.jpg), [3](docs/batch8-contact-3.jpg), [rig geometry evidence](docs/batch8-rig-checks.json).
- [Batch 8 generator](render_batch8.py), [cumulative validation](verify_batch8.py).
- [Batch 7 report](docs/BATCH_7_REPORT.md); decoded contact sheets [1](docs/batch7-contact-1.jpg), [2](docs/batch7-contact-2.jpg), [3](docs/batch7-contact-3.jpg), [rig geometry evidence](docs/batch7-rig-checks.json).
- [Batch 7 generator](render_batch7.py), [cumulative validation](verify_batch7.py).
- [Batch 6 report](docs/BATCH_6_REPORT.md); decoded contact sheets [1](docs/batch6-contact-1.jpg), [2](docs/batch6-contact-2.jpg), [3](docs/batch6-contact-3.jpg), [rig geometry evidence](docs/batch6-rig-checks.json).
- [Batch 6 generator](render_batch6.py), [cumulative validation](verify_batch6.py).
- [Batch 5 refinement report](docs/BATCH_5_REPORT.md); decoded contact sheets [1](docs/batch5-contact-1.jpg), [2](docs/batch5-contact-2.jpg), [rig geometry evidence](docs/batch5-rig-checks.json).
- [Batch 5 generator](render_batch5.py), [cumulative validation](verify_batch5.py).
- [Batch 4 report](docs/BATCH_4_REPORT.md); decoded contact sheets [1](docs/batch4-contact-1.jpg), [2](docs/batch4-contact-2.jpg), [3](docs/batch4-contact-3.jpg).
- [Batch 4 generator](render_batch4.py), [cumulative validation](verify_batch4.py).
- [Batch 3 report](docs/BATCH_3_REPORT.md); decoded contact sheets [1](docs/batch3-contact-1.jpg), [2](docs/batch3-contact-2.jpg), [3](docs/batch3-contact-3.jpg).
- [Batch 3 generator](render_batch3.py), [cumulative validation](verify_batch3.py).
- [Batch 2 report](docs/BATCH_2_REPORT.md); contact sheets [1](docs/batch2-contact-1.jpg), [2](docs/batch2-contact-2.jpg), [3](docs/batch2-contact-3.jpg).

195 unique exercise definitions have rendered original continuous clips + posters; 193 QC-pass candidates, 2 held, 729 definitions without new media. 231 total versioned video files including 36 superseded clips. Batches 7–9 prioritize actual aggregate use rather than catalog order. This is not a full-catalog or owner-approved release. Source is original procedural illustrated art, not real footage/3D mocap. No legacy imagery used. No application or data changes. D-007 and combined release approval remain required.

Reproduce only in a clean scratch copy with media outputs absent. Do not overwrite committed versioned media.
```sh
python -m pip install Pillow
# ffmpeg/ffprobe on PATH
python phase23/render.py
python phase23/render_batch2.py
python phase23/render_batch3.py
python phase23/render_batch4.py
python phase23/render_batch5.py
python phase23/render_batch6.py
python phase23/render_batch7.py
python phase23/render_batch8.py
python phase23/render_batch9.py
python phase23/verify_batch9.py
python -m http.server 8000
# review at http://localhost:8000/phase23/review.html
# optional browser test (install Playwright Chromium first):
python phase23/browser_check.py
```
The cumulative verify script re-creates manifest, tracker, contact sheet and evidence using the pinned catalog snapshot. Decode time/hash can depend on renderer/library versions; never silently overwrite released asset version bytes.
