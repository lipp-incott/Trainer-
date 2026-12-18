# Trainer Log Phase 23 — first original animation production batch

## Start here
- [Standards](docs/STANDARDS.md)
- [QC and coverage](docs/QUALITY_AND_COVERAGE.md)
- [Mobile performance](docs/MOBILE_PERFORMANCE.md)
- [Integration handoff for Claude Thread 3](docs/INTEGRATION.md)
- [Candidate manifest](media-manifest.json)
- [Full production tracker](production-tracker.json)
- [Per-clip QC](docs/qc-results.json)
- [Playback gallery](review.html) — serve locally via HTTP from repository root; do not integrate into the app.
- [Generator](render.py) and [verification](verify.py).

26 original continuous clips + posters; 20 QC-pass candidates, 6 held for refinement, 898 definitions without new media. This is not a full-catalog or owner-approved release. Source is original procedural illustrated art, not real footage/3D mocap. No legacy imagery used. No application or data changes. D-007 and combined release approval remain required.

Reproduce:
```sh
python -m pip install Pillow
# ffmpeg/ffprobe on PATH
python phase23/render.py
python phase23/verify.py
python -m http.server 8000
# review at http://localhost:8000/phase23/review.html
# optional browser test (install Playwright Chromium first):
python phase23/browser_check.py
```
The verify script re-creates manifest, tracker, contact sheet and evidence using the pinned catalog snapshot. Decode time/hash can depend on renderer/library versions; never silently overwrite released asset version bytes.
