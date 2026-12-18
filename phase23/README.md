# Trainer Log Phase 23 — original animation production • batch 5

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
- [Batch 5 refinement report](docs/BATCH_5_REPORT.md); decoded contact sheets [1](docs/batch5-contact-1.jpg), [2](docs/batch5-contact-2.jpg), [rig geometry evidence](docs/batch5-rig-checks.json).
- [Batch 5 generator](render_batch5.py), [cumulative validation](verify_batch5.py).
- [Batch 4 report](docs/BATCH_4_REPORT.md); decoded contact sheets [1](docs/batch4-contact-1.jpg), [2](docs/batch4-contact-2.jpg), [3](docs/batch4-contact-3.jpg).
- [Batch 4 generator](render_batch4.py), [cumulative validation](verify_batch4.py).
- [Batch 3 report](docs/BATCH_3_REPORT.md); decoded contact sheets [1](docs/batch3-contact-1.jpg), [2](docs/batch3-contact-2.jpg), [3](docs/batch3-contact-3.jpg).
- [Batch 3 generator](render_batch3.py), [cumulative validation](verify_batch3.py).
- [Batch 2 report](docs/BATCH_2_REPORT.md); contact sheets [1](docs/batch2-contact-1.jpg), [2](docs/batch2-contact-2.jpg), [3](docs/batch2-contact-3.jpg).

97 unique exercise definitions have rendered original continuous clips + posters; 95 QC-pass candidates, 2 held, 827 definitions without new media. 126 total versioned video files including 29 superseded clips. This is not a full-catalog or owner-approved release. Source is original procedural illustrated art, not real footage/3D mocap. No legacy imagery used. No application or data changes. D-007 and combined release approval remain required.

Reproduce only in a clean scratch copy with media outputs absent. Do not overwrite committed versioned media.
```sh
python -m pip install Pillow
# ffmpeg/ffprobe on PATH
python phase23/render.py
python phase23/render_batch2.py
python phase23/render_batch3.py
python phase23/render_batch4.py
python phase23/render_batch5.py
python phase23/verify_batch5.py
python -m http.server 8000
# review at http://localhost:8000/phase23/review.html
# optional browser test (install Playwright Chromium first):
python phase23/browser_check.py
```
The cumulative verify script re-creates manifest, tracker, contact sheet and evidence using the pinned catalog snapshot. Decode time/hash can depend on renderer/library versions; never silently overwrite released asset version bytes.
