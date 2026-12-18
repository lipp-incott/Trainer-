# Prototype QA — 2026-12-17

All three Blender frame sequences rendered 80 rendered frames and encoded to
4 seconds of H.264, YUV420p, 512×512 at 20 fps with no sound and fast-start metadata.
FFprobe verified each stream and FFmpeg decoded all three without errors.
Inspect first, quarter, peak and three-quarter frames in each scene. No real-device testing.

| Lift | Video bytes | Max reach residual | Evaluated palm-target error | Evaluated ankle drift | Bar-root loop closure |
|---|---:|---:|---:|---:|---:|
| Bench | 40,767 | 0 mm | 0 mm | <0.001 mm | 0 mm |
| Squat | 57,998 | 0 mm | 0.173 mm | 0 mm | 0 mm |
| Deadlift | 67,831 | 0.825 mm | <0.001 mm | 0 mm | 0 mm |

Total video payload 166,596 bytes. File sizes are measured, not phone performance.
The clip format is mobile-friendly in principle, but concurrency, decoding, memory,
battery, background pause and caching still require device testing.
Rig checks are mathematical target/pose checks, NOT mesh interference tests. The feet are
anchored at ankle markers, not verified shoe soles. The palm marker is not finger contact.
The squat's depth and bar balance require coach review, deadlift hip/shoulder sequencing
requires coach review, and bench contact and scapula positioning require coach review.
The sculpt looks like a segmented mannequin under some poses (especially shoulder,
upper thigh and hands); highlights are broad, not anatomically isolated atlas surfaces.
Visible surface contact and the character must be refined before production. No asset is
approved. These are not substitutes for the 1.2.8 static exercise pictures.
