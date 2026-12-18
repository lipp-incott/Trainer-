# Trainer Log Phase 23 — original animation production • batch 2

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
- [Batch 2 report](docs/BATCH_2_REPORT.md); contact sheets [1](docs/batch2-contact-1.jpg), [2](docs/batch2-contact-2.jpg), [3](docs/batch2-contact-3.jpg).

51 unique exercise definitions have rendered original continuous clips + posters; 45 QC-pass candidates, 6 held, 873 definitions without new media. 57 total versioned video files including six superseded v1 clips. This is not a full-catalog or owner-approved release. Source is original procedural illustrated art, not real footage/3D mocap. No legacy imagery used. No application or data changes. D-007 and combined release approval remain required.

Reproduce:
```sh
python -m pip install Pillow
# ffmpeg/ffprobe on PATH
python phase23/render.py
python phase23/render_batch2.py
python phase23/verify_batch2.py
python -m http.server 8000
# review at http://localhost:8000/phase23/review.html
# optional browser test (install Playwright Chromium first):
python phase23/browser_check.py
```
The cumulative verify script re-creates manifest, tracker, contact sheet and evidence using the pinned catalog snapshot. Decode time/hash can depend on renderer/library versions; never silently overwrite released asset version bytes.
